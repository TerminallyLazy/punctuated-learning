"""Recompute the reading examples and compare optional fresh Rust test summaries."""

import argparse
import json
import re
from collections import Counter
from hashlib import sha256
from pathlib import Path

if not __debug__:
    raise RuntimeError("Enable assertions")

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
TRM = "Tree-Ring-Memory/crates/tree-ring-memory-"
CORE = TRM + "core/src/lessons.rs"
DB = TRM + "sqlite/src/lessons.rs"
CLI = TRM + "cli/tests/repository_lessons.rs"
PIN = "3ad0746213952b8d98fb5f0e093b47f9cb843025"


def lines(path, a, b):
    return "\n".join((ROOT / path).read_text().splitlines()[a - 1 : b])


def load(path):
    return json.loads((ROOT / path).read_bytes())


def host_cases():
    data = load("lessons/results/interventions.json")
    assert (
        data["host_probe"]
        == sha256((ROOT / "lessons/experiments/intervention_host.py").read_bytes()).hexdigest()
    )
    assert 'agent.messages[-1]["content"] == "done"' in lines(
        "lessons/experiments/intervention_host.py", 43, 45
    )
    check = lines("lessons/experiments/boundary.py", 133, 137)
    assert (
        'detail["model_calls"] == 1' in check
        and 'detail["receipt"] and detail["global_active"]' in check
    )
    outcomes = Counter()
    rows = data["host"]
    assert len(rows) == 24
    assert (
        len(
            {
                (x["revision"], x["host_revision"], x["compatibility"], x["broad_handler"])
                for x in rows
            }
        )
        == 24
    )
    for x in rows:
        a, b = x["results"]
        assert a == b and a["host"] == x["host"]
        assert type(a["model_calls"]) is int and a["model_calls"] in (0, 1)
        active = a["receipt"] and a["global_active"]
        assert a["ok"] is (bool(a["model_calls"]) and active)
        assert a["receipt"] is a["global_active"]
        result = (
            "readonly_missing"
            if not a["model_calls"]
            else "turn_and_global_receipt"
            if active
            else "turn_without_global_receipt"
        )
        assert a["observed"] == result
        outcomes[result] += 1
    assert outcomes == {
        "turn_and_global_receipt": 16,
        "turn_without_global_receipt": 4,
        "readonly_missing": 4,
    }
    x, y = rows[5], rows[11]
    assert (
        json.loads(lines("lessons/results/interventions.json", 280, 311).strip().rstrip(",")) == x
    )
    assert (
        json.loads(lines("lessons/results/interventions.json", 472, 503).strip().rstrip(",")) == y
    )
    assert all(
        x[k] == y[k] for k in ("revision", "host_revision", "binary", "host", "broad_handler")
    )
    assert (
        x["host"] == "0.19.0"
        and x["broad_handler"]
        and not x["compatibility"]
        and y["compatibility"]
    )
    assert x["results"][0]["model_calls"] == y["results"][0]["model_calls"] == 1
    assert not x["results"][0]["global_active"] and y["results"][0]["global_active"]
    return {"configurations": dict(outcomes), "examples": [z["results"][0] for z in (x, y)]}


def workflow_cases():
    handoff = load("review-r12/checks/observed/handoff.json")["result"]["stages"]
    selected = []
    for row, expected in zip(handoff[2:], (False, True), strict=True):
        a, b = row["report"]["tests"]
        assert a == b and a["passed"] == {"explicit": expected, "implicit": True, "decoy": True}
        obs = a["measurements"]
        assert obs["explicit"] == {
            "label": "Willow-A" if expected else "Willow_A",
            "visible": expected,
        }
        assert (
            obs["implicit"] == {"label": "Willow-A", "visible": True}
            and not obs["decoy"]["visible"]
        )
        selected.append({"stage": row["name"], "commit": row["report"]["revision"], "notes": obs})
    assert handoff[3]["filing"]["contrast"] == handoff[2]["filing"]["id"]
    reads = load("review-r13/checks/observed/operator.json")["cases"][0]["views"]
    ledger = []
    for stage, status in (
        ("new-result", "ready"),
        ("docs-changed", "recheck_revision"),
        ("writer-changed", "changed_inputs"),
    ):
        v = reads[stage]
        assert v["id"] == reads["new-result"]["id"] and v["result"]["status"] == status
        assert bool(v["result"].get("quotes")) == (status == "ready")
        assert v["trace"][-1]["status"] == status and bool(v["trace"][-1]["bytes"]) == (
            status == "ready"
        )
        ledger.append({"status": status, "commit": v["subject"], "bytes": v["trace"][-1]["bytes"]})
    return {"writer": selected, "ledger": ledger}


def sources():
    approval = lines(DB, 403, 409)
    assert (
        "lookup(&tx, lesson, Some(id), now)" in approval
        and "item.supports_contrast(&e, now)" in approval
    )
    rule = lines(CORE, 345, 358)
    assert "pub fn supports_contrast(" in rule
    for test in (
        "earlier.recorded_at <= self.recorded_at",
        "b.observed_at <= a.observed_at",
        "earlier.time_status(now) == Status::Ready",
        "self.id != earlier.id",
        "a.lesson == b.lesson",
        "a.check == b.check",
        "self.evidence.probe == earlier.evidence.probe",
        "a.outcome != b.outcome",
        "b.outcome != Outcome::Inconclusive",
        "a.outcome != Outcome::Inconclusive",
    ):
        assert test in rule
    return {p: sha256((ROOT / p).read_bytes()).hexdigest() for p in (CORE, DB, CLI)}


def check_names(record):
    inventory = load("lessons/results/builds.json")["tests"]["feature"]
    for key, path, n in (("core", CORE, 5), ("sqlite", DB, 7), ("cli", CLI, 10)):
        names = record[key]
        assert len(names) == len(set(names)) == n
        code = (ROOT / path).read_text()
        for name in names:
            assert name in inventory and "fn " + name.split("::")[-1] + "(" in code
        if key == "cli":
            assert set(names) == set(re.findall(r"#\[test\]\s+fn (\w+)\(", code))
    assert (
        "lessons::tests::compare_only_a_live_opposite_outcome_of_the_same_check" in record["sqlite"]
    )
    assert "fresh_review_only_and_prior_result_is_history_after_failure" in record["cli"]


def read_logs(path):
    def suites(f):
        text = (path / f).read_text()
        assert "... FAILED" not in text and "test result: FAILED" not in text
        results = re.findall(
            r"^test result: ok\. (\d+) passed; 0 failed; 0 ignored;", text, re.MULTILINE
        )
        groups = re.split(r"^running \d+ tests?$", text, flags=re.MULTILINE)[1:]
        rows = [sorted(re.findall(r"^test ([\w:]+) \.\.\. ok$", g, re.MULTILINE)) for g in groups]
        assert list(map(int, results)) == list(map(len, rows))
        return rows

    first, second = sorted(suites("unit.log"), key=len)
    (cli,) = suites("cli.log")
    result = {"core": first, "sqlite": second, "cli": cli}
    check_names(result)
    return result


def facts():
    return {"revision": PIN, "sources": sources(), "host": host_cases(), **workflow_cases()}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--logs", type=Path, help="directory containing new unit.log and cli.log files")
    a = p.parse_args()
    data = load(HERE / "results.json")
    check_names(data["passed"])
    assert data == dict(facts(), passed=data["passed"])
    if a.logs:
        assert read_logs(a.logs) == data["passed"]
        print("The fresh 22-test inventory matches the saved run.")
    print(
        "Verified both comparison links, 24 paired host configurations, the Writer regression and three reads."
    )
    print("Recorded Rust checks passed for 5 core, 7 SQLite and 10 CLI tests.")


if __name__ == "__main__":
    main()
