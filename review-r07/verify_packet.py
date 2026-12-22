"""Verify the R07 approval, its archived inputs and the record readers in disposable storage."""

import argparse
import csv
import json
import re
import subprocess
import sys
from collections import Counter
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

if not __debug__:
    raise RuntimeError("Use Python without -O.")

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
NAME = "2026-12-21-tree-ring-repository-lessons-design.md"
REL = Path("docs/designs") / NAME
OLD, NEW = ROOT / "review-evidence/after-r06" / NAME, HERE / "design" / NAME
APPLIED = ROOT / "review-evidence/after-r07" / NAME
ORIGINAL = "58885ce27be3261f71b67ad961c92262b3a03c1fd985ff7656e523dfab474635"
CHECKS = HERE / "checks"
BASE = "7e211a86d807df813b1c26383ed589aae6a83a88282c4b59f9b600e86b9494e6"
DRAFT = "95e5d5570a3d949316ede38691c4d9b3bd89c8eb1c9b4fea4149ac88f9b380d8"
PREVIOUS = "8c789747ebf103e869286eaef67182f1c327758415cb8db640b73e19e43a3ba3"


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def manifest():
    file = HERE / "packet.sha256"
    prior = ROOT / "review-r06/packet.sha256"
    required = {ROOT / line.split("  ", 1)[1] for line in prior.read_text().splitlines()} | {prior}
    assert len(required) == 311
    required |= {
        p for p in HERE.rglob("*") if p.is_file() and "__pycache__" not in p.parts and p != file
    }
    seen = set()
    for line in file.read_text().splitlines():
        hash_value, relative = line.split("  ", 1)
        candidate = ROOT / relative
        assert candidate == candidate.resolve(strict=True) and candidate.is_relative_to(ROOT)
        assert candidate not in seen and digest(candidate) == hash_value, relative
        seen.add(candidate)
    assert (required | {APPLIED}) == seen and len(seen) == 355
    assert digest(APPLIED) == DRAFT
    with ZipFile(HERE / "before-approval.zip") as original:
        assert original.testzip() is None
        index = "review-r07/packet.sha256"
        raw = original.read(index)
        assert sha256(raw).hexdigest() == ORIGINAL
        keys = set(original.namelist())
        assert len(keys) == len(original.namelist())
        frozen = {}
        for row in raw.decode().splitlines():
            expected, item = row.split("  ", 1)
            path = APPLIED if item == REL.as_posix() else (ROOT / item).resolve(strict=True)
            assert path in seen and item not in frozen
            body = original.read(item) if item in keys else path.read_bytes()
            assert sha256(body).hexdigest() == expected, item
            frozen[item] = expected
        assert len(frozen) == 353 and frozen["review-r06/packet.sha256"] == PREVIOUS
        assert keys == {index} | {k for k, h in frozen.items() if digest(APPLIED if k == REL.as_posix() else ROOT / k) != h}
        assert original.read(str(REL)) == OLD.read_bytes()
        assert frozen["review-r07/design/" + NAME] == DRAFT
        report = original.read("review-r07/goldfish_review_report.md").decode()
        assert "Awaiting author decision" in report
        edits = r"^~~~markdown\n(.*?)\n~~~$"
        flags = re.MULTILINE | re.DOTALL
        assert re.findall(edits, report, flags) == re.findall(
            edits, (HERE / "goldfish_review_report.md").read_text(), flags
        )
        assert (
            original.read("review-r07/changes.csv").splitlines()[1:]
            == (HERE / "changes.csv").read_bytes().splitlines()[1:]
        )
    assert digest(OLD) == BASE == digest(ROOT / "review-r06/design" / NAME) and digest(NEW) == DRAFT
    subprocess.run(
        [sys.executable, "-B", "review-r06/verify_packet.py"],
        cwd=ROOT,
        check=True,
        stdout=subprocess.PIPE,
    )
    return len(seen)


def read_csv(path):
    with path.open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def verify_text():
    html = (HERE / "index.html").read_text()
    body = html.split('<script id="records" type="application/json">', 1)[1]
    data = json.loads(body.split("</script>", 1)[0])
    report = (HERE / "goldfish_review_report.md").read_text()
    assert "Awaiting author decision" not in report and "Design changes approved" in html
    assert report.startswith("Status: resolved\n\n# Goldfish Annotated Review Report")
    assert 'target("../review-evidence/after-r06/"+name,e.start,e.end)' in html
    assert 'target("../review-evidence/after-r07/"+name,e.new_start,e.new_end)' in html
    for path in (HERE / "r07.patch", CHECKS / "records.schema.json", CHECKS / "contract.md"):
        assert digest(path) in report
    assert BASE in report and DRAFT in report
    action = data["actions"]["R07"]
    assert set(data["actions"]) == {"R07"} and (action["known"], action["upper"]) == (70, 105)
    tracker = (ROOT / "review-fresh/consolidated_review_report.md").read_text()
    state = re.findall(r"^\| \[(R\d\d)\]\(#r.*? \| (Resolved|Open) \|$", tracker, re.MULTILINE)
    assert state == [(f"R{i:02}", "Resolved" if i <= 11 else "Open") for i in range(1, 15)]
    matrix = read_csv(ROOT / "review-fresh/traceability.csv")
    assert Counter(dict(state)[r["Action"]] for r in matrix) == {"Resolved": 31, "Open": 10}
    rows = read_csv(HERE / "changes.csv")
    blocks = re.findall(r"^~~~markdown\n(.*?)\n~~~$", report, re.MULTILINE | re.DOTALL)
    assert len(rows) == len(data["edits"]) == len(blocks) == 17
    before, after = OLD.read_text().splitlines(), NEW.read_text().splitlines()
    assert (len(before), len(after)) == (438, 464)
    trace = {
        r["Finding"]: r
        for r in read_csv(ROOT / "review-fresh/traceability.csv")
        if r["Action"] == "R07"
    }
    issues = {i["id"]: i for i in data["issues"]}
    assert set(issues) == set(trace) == {"P03", "K06"}
    assert len(data["issues"]) == 2 and report.count("***AI Suggestion:*** PROPOSE FIX") == 2
    assert Counter(i["severity"] for i in issues.values()) == {"Major": 2}
    for key, issue in issues.items():
        r = trace[key]
        assert r["Reviewer severity"] == issue["severity"] and r["Stage"] == str(issue["stage"])
        path, line = issue["source"].split("#L")
        assert path == "../review-fresh/" + r["Stage report"]
        original = (HERE / path).read_text()
        assert issue["title"] in original.splitlines()[int(line) - 1]
        assert r["Observation"] == issue["observation"] and issue["observation"] in report
        assert issue["rationale"] in original and issue["rationale"] in report
        assert issue["edits"] == [e["code"] for e in data["edits"] if key in e["ids"]]
        assert report.count("### " + key + " · R07 · ") == 1
    rebuilt = before[:]
    items = list(zip(rows, data["edits"], blocks, strict=True))
    last = 0
    for n, (row, edit, text) in enumerate(items, 136):
        assert edit["code"] == row["Edit"] == f"E{n}"
        assert edit["action"] == row["Action"] == "R07"
        assert edit["ids"] == row["Findings"].split() and set(edit["ids"]) <= set(issues)
        assert edit["title"] == row["Change"]
        a, b, c, d = [
            int(row[key]) for key in ("Before first", "Before last", "Applied first", "Applied last")
        ]
        assert (a, b, c, d) == tuple(edit[k] for k in ("start", "end", "new_start", "new_end"))
        assert last < a <= b and c <= d
        last = b
        assert "\n".join(before[a - 1 : b]) == edit["old"]
        assert "\n".join(after[c - 1 : d]) == text == edit["change"]
    for _, e, text in reversed(items):
        rebuilt[e["start"] - 1 : e["end"]] = text.split("\n")
    assert rebuilt == after


def test_patch():
    with TemporaryDirectory(prefix="r07-review-") as tmp:
        test = Path(tmp) / REL
        test.parent.mkdir(parents=True)
        test.write_bytes(OLD.read_bytes())
        for options, expected in (([], NEW), (["--reverse"], OLD)):
            cmd = ["git", "apply", "--no-index", "--whitespace=error-all", *options]
            for args in (["--check"], []):
                subprocess.run([*cmd, *args, str(HERE / "r07.patch")], cwd=tmp, check=True)
            assert test.read_bytes() == expected.read_bytes()
    assert digest(OLD) == BASE


def verify_evidence(fresh):
    rows = [
        json.loads(x) for x in (ROOT / "lessons/results/selection.jsonl").read_bytes().splitlines()
    ]
    assert len(rows) == 54 and sum(r["prompt"] for r in rows) == 14538
    assert max(r["prompt"] for r in rows) == 381 and all(r["generated"] == 1 for r in rows)
    turns = json.loads((ROOT / "lessons/results/quote_inflight.json").read_bytes())["turns"]
    delayed = [x for x in turns if x["stage"] == "Stop after receipt"]
    assert len(delayed) == 1 and delayed[0]["evidence_bytes"] == 386 and not delayed[0]["shown"]
    provider = json.loads((CHECKS / "provider.json").read_bytes())
    assert provider["adapter"] == digest(ROOT / "lessons/experiments/isolated.py")
    assert provider["new_proposals"] == provider["actual_teaching"] == 0
    assert provider["host"] == "aa2de23cd864334f21992e3c3800eb288ee7d34a"
    assert provider["model"] == "6a1a2eb6d15622bf3c96857206351ba97e1af16c30d7a74ee38970e434e9407e"
    probes = provider["trials"]
    assert [p["mode"] for p in probes] == ["success", "lose_meter", "after_usage", "success"]
    for i, t in enumerate(probes):
        assert t["confirmed"] and t["enforced_entries"] == t["calls"] == 1
        assert t["failed"] == (i in (1, 2))
        assert (t["input_tokens"], t["output_tokens"]) == ((None, None) if i == 1 else (34, 1))
        assert t["enforced_input"] == 34 and t["enforced_output"] == 1 and t["token_upper"] == 35
    if fresh:
        assert json.loads(fresh.read_bytes()) == provider
        print("Fresh local diagnostic matches the four saved calls.")
    matrix = json.loads((CHECKS / "results.json").read_bytes())
    assert matrix["schema"] == digest(CHECKS / "records.schema.json")
    assert len(matrix["tests"]) == matrix["total"] == 130
    assert (
        matrix["counts"]
        == Counter(t["result"] for t in matrix["tests"])
        == {"accept": 12, "reject": 96, "exclude": 22}
    )
    team = matrix["example"]["costs"]["use"]["team"]
    for field, a, b in (("input_tokens", 68, 102), ("output_tokens", 2, 3)):
        assert team[field] == {"known": a, "actual": None, "upper": b}
    assert len(list((CHECKS / "example").glob("*/*"))) == 25
    assert sum(len(p.read_bytes().splitlines()) for p in (CHECKS / "example").glob("*/*")) == 36
    subprocess.run([sys.executable, "-B", str(CHECKS / "verify.py")], cwd=ROOT, check=True)


def main():
    cmd = argparse.ArgumentParser(description=__doc__)
    cmd.add_argument("--fresh", type=Path, help="Optional output of check_provider.py")
    opts = cmd.parse_args()
    size = manifest()
    verify_text()
    test_patch()
    verify_evidence(opts.fresh)
    print(
        f"Verified {size} manifest entries, two original Major findings, 17 edits and both patch directions."
    )
    print("Verified the preserved 464-line R07 approval.")


if __name__ == "__main__":
    main()
