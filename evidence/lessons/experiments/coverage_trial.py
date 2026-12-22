"""A targeted counterexample to dropping controls. All writes are to a disposable public fixture."""

import argparse
import json
import subprocess
import tempfile
from datetime import datetime, timezone
from itertools import combinations
from pathlib import Path

from boundary import SPECS, WRITER, draft, fingerprint, observe
from build_history import ROOT
from capture import Reader, clean, dump, sha256
from checks import check
from cutoff_probe import REPAIRED
from identity import check_inferred
from interventions import MAIN, one, repeat
from stress import build, commit, record_packet

PLAN = ROOT / "data/coverage_plan.md"
SELECTION = ROOT / "results/selection_summary.json"
OLD = """                activation::local_project_label(&cli.root)?
            } else {
                project
            };
            let scope = if scope == "auto" {"""
FAULT = OLD.replace(
    "\n                project\n",
    "\n                project.map(|label| label.replace('-', \"_\"))\n",
)
STEPS = [
    "Unchanged base",
    "Documentation only",
    "Only explicit names changed",
    "Original code restored",
]


def minimal():
    learned = json.loads(SELECTION.read_text())
    sets = {}
    for family, options in learned["options"].items():
        incidents = [
            set(x["detectors"])
            for x in learned["items"].values()
            if x["case"] == family
        ]
        if not incidents or not all(incidents):
            raise ValueError("some failures have no detector")
        for n in range(1, len(options) + 1):
            good = [
                list(s)
                for s in combinations(sorted(options), n)
                if all(set(s) & x for x in incidents)
            ]
            if good:
                sets[family] = {
                    "first": good[0],
                    "dropped": sorted(set(options) - set(good[0])),
                    "equally_small": len(good),
                    "failures": len(incidents),
                }
                break
    return sets


def run(repo, ledger, cache, tmp):
    if clean(repo) != REPAIRED:
        raise ValueError("use the published research revision")
    choices = minimal()
    subset = choices["inferred_project"]["first"]
    code = tmp / "clone"
    subprocess.run(
        ["git", "clone", "-q", "--no-local", "--no-checkout", repo, code], check=True
    )
    subprocess.run(
        ["git", "-C", code, "switch", "-q", "--detach", REPAIRED], check=True
    )
    assert clean(code) == REPAIRED
    r = Reader(ledger, code, tmp / "ledger")
    assert r.run("init")["format"] == 2
    last = None
    trail = []
    history = {}
    target = code / MAIN
    original = target.read_text()
    for n, title in enumerate(STEPS):
        if n == 1:
            p = code / "README.md"
            p.write_text(p.read_text() + "\nDisposable test, no runtime effect.\n")
        elif n == 2:
            target.write_text(one(original, OLD, FAULT))
        elif n == 3:
            target.write_text(original)
        if n:
            assert not r.read(WRITER)["context"]
            commit(code, title)
        rev = clean(code)
        gate = r.read(WRITER)
        assert gate["context"] == "" and gate["used_bytes"] == 0
        assert gate["status"] == (
            "missing" if not n else ("recheck_revision" if n == 1 else "changed_inputs")
        )
        binary = build(code, cache)
        earlier = {}
        for name, func in (
            ("inferred_project", lambda: check_inferred(binary)),
            ("continuity", lambda: check("continuity", binary)),
        ):
            try:
                earlier[name] = repeat(func)
            except (
                ValueError,
                RuntimeError,
                AssertionError,
                subprocess.SubprocessError,
            ):
                earlier[name] = None
        test = observe(WRITER, code, binary)
        assert test["revision"] == rev and test["ok"] is not None
        satisfied = test["tests"][0]["passed"]
        trimmed = all(satisfied[k] for k in subset)
        folder = tmp / str(n)
        trial = draft(r, test, folder, "codex-local", last)
        if not test["ok"]:
            # Only the measured predicate is stated. Cause remains unknown until the controlled restoration.
            failures = ", ".join(sorted(k for k in satisfied if not satisfied[k]))
            trial["guidance"] = (
                "Do not rely on this build for this workflow. Recheck the failed conditions before reuse. Failed checks include "
                + failures
                + "."
            )
            (folder / "trial.json").write_text(json.dumps(trial, indent=2) + "\n")
        ident = r.record(folder)
        pending = r.read(WRITER)
        assert pending["status"] == "pending_review" and not pending["context"]
        contrast = history.get(not test["ok"])
        assert trial["basis"] == "unknown" and trial["receipt"] == sha256(
            folder / "proof.json"
        )
        assert json.loads((folder / "proof.json").read_text())["report"] == sha256(
            folder / "report.json"
        )
        assert trial["outcome"] == ("worked" if all(satisfied.values()) else "failed")
        # This is an isolated rehearsal with a known fixture. There is no general release path here.
        r.approve(folder, WRITER, ident, "codex-local-review", contrast)
        ready = r.read(WRITER)
        brief = json.loads(ready["context"])
        assert ready["status"] == "ready" and brief["current"]["id"] == ident
        old = brief["historical_contrast_only"]
        assert (contrast is None and old is None) or (
            old["id"] == contrast and "guidance" not in old
        )
        assert brief["current"]["basis"] == "unknown"
        trail.append(
            {
                "title": title,
                "report": test,
                "before": record_packet(gate),
                "pending": record_packet(pending),
                "reviewed": record_packet(ready),
                "legacy": earlier,
                "subset_passed": trimmed,
                "contrast": contrast,
                "outcome": brief["current"]["outcome"],
                "source_hash": sha256(target),
            }
        )
        last = ident
        history[test["ok"]] = ident
        print(
            title,
            gate["status"],
            test["observed"],
            "reduced accepted",
            trimmed,
            pending["comparison"],
            flush=True,
        )
    assert clean(repo) == REPAIRED
    return {
        "fixture": True,
        "base": REPAIRED,
        "path": MAIN,
        "before": OLD,
        "changed": FAULT,
        "matrix": choices,
        "stages": trail,
        "suite": fingerprint(WRITER),
        "companion": sha256(ledger),
        "script": sha256(Path(__file__)),
        "plan": sha256(PLAN),
        "input": sha256(SELECTION),
        "ended": datetime.now(timezone.utc).isoformat(),
    }


def audit(doc):
    assert (
        doc["base"] == REPAIRED
        and doc["plan"] == sha256(PLAN)
        and doc["input"] == sha256(SELECTION)
    )
    assert (
        doc["matrix"] == minimal()
        and doc["script"] == sha256(Path(__file__))
        and doc["suite"] == fingerprint(WRITER)
    )
    assert (
        doc["path"] == MAIN
        and doc["before"] == OLD
        and doc["changed"] == FAULT
        and OLD != FAULT
    )
    rows = doc["stages"]
    assert [row["title"] for row in rows] == STEPS
    assert (
        rows[0]["source_hash"]
        == rows[1]["source_hash"]
        == rows[3]["source_hash"]
        != rows[2]["source_hash"]
    )
    assert len({row["report"]["revision"] for row in rows}) == 4
    assert [r["before"]["status"] for r in rows] == [
        "missing",
        "recheck_revision",
        "changed_inputs",
        "changed_inputs",
    ]
    checks = []
    for row in rows:
        tests = row["report"]["tests"]
        assert len(tests) == 2 and tests[0] == tests[1]
        assert row["report"]["probe"] == doc["suite"]
        observed = {
            k: v["visible"] != (k == "decoy")
            for k, v in tests[0]["measurements"].items()
        }
        assert tests[0]["passed"] == observed and set(observed) == set(
            SPECS[WRITER]["conditions"]
        )
        assert all(observed.values()) == row["report"]["ok"]
        assert (
            all(observed[x] for x in doc["matrix"]["inferred_project"]["first"])
            == row["subset_passed"]
        )
        assert not row["before"]["used_bytes"] and not row["pending"]["used_bytes"]
        assert (
            row["pending"]["status"] == "pending_review"
            and row["reviewed"]["status"] == "ready"
            and row["reviewed"]["used_bytes"] > 0
        )
        assert row["pending"]["id"] == row["reviewed"]["id"]
        assert row["outcome"] == ("worked" if row["report"]["ok"] else "failed")
        controls = []
        for k in ("inferred_project", "continuity"):
            pair = row["legacy"][k]
            if pair:
                assert len(pair) == 2 and pair[0] == pair[1]
            controls.append(pair[0]["ok"] if pair else None)
        checks.append(
            [
                row["title"],
                row["subset_passed"],
                row["report"]["ok"],
                *controls,
                row["pending"]["comparison"],
            ]
        )
    return checks


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("enable assertions")
    p = argparse.ArgumentParser(description=__doc__)
    for key in ("repo", "ledger", "cache", "out"):
        p.add_argument("--" + key, type=Path, required=True)
    a = p.parse_args()
    if a.out.exists():
        raise FileExistsError(a.out)
    with tempfile.TemporaryDirectory() as folder:
        doc = run(
            a.repo.resolve(),
            a.ledger.resolve(),
            a.cache.resolve(),
            Path(folder).resolve(),
        )
        dump(a.out, doc)
        print(audit(doc))
