"""Verify the R08 approval, archived input and Finder checks in disposable storage."""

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
OLD, NEW = ROOT / "review-evidence/after-r07" / NAME, HERE / "design" / NAME
APPLIED = ROOT / "review-evidence/after-r08" / NAME
ORIGINAL = "06f05f875a812e647e923c592f6b64ecca17689ac8be61968f89f964f6386dcc"
CHECKS = HERE / "checks"
BASE = "95e5d5570a3d949316ede38691c4d9b3bd89c8eb1c9b4fea4149ac88f9b380d8"
DRAFT = "2928bbbaa7912bc23b31a106440f7c13448c1c089211357a26906ec315dd4126"
PREVIOUS = "5d244b0059cdfe767fd40c360adf66e11b92a43894816bed55c9d8835091a055"


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def manifest():
    file = HERE / "packet.sha256"
    prior = ROOT / "review-r07/packet.sha256"
    required = {ROOT / line.split("  ", 1)[1] for line in prior.read_text().splitlines()} | {prior}
    assert len(required) == 356
    required.update(
        ROOT / p
        for p in [
            "Tree-Ring-Memory/docs/protocol/harness-activation.md",
            "Tree-Ring-Memory/docs/integrations/a0lite.md",
            "Tree-Ring-Memory/crates/tree-ring-memory-cli/src/activation/AGENTS.md",
            "Tree-Ring-Memory/crates/tree-ring-memory-cli/src/activation/mod.rs",
            "Tree-Ring-Memory/crates/tree-ring-memory-cli/src/activation/manifest.rs",
            "Tree-Ring-Memory/crates/tree-ring-memory-cli/src/activation/preflight.rs",
        ]
    )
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
    assert (required | {APPLIED}) == seen and len(seen) == 377
    assert digest(APPLIED) == DRAFT
    with ZipFile(HERE / "before-approval.zip") as original:
        assert original.testzip() is None
        index = "review-r08/packet.sha256"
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
        assert len(frozen) == 375 and frozen["review-r07/packet.sha256"] == PREVIOUS
        assert keys == {index} | {k for k, h in frozen.items() if digest(APPLIED if k == REL.as_posix() else ROOT / k) != h}
        assert original.read(str(REL)) == OLD.read_bytes()
        assert frozen["review-r08/design/" + NAME] == DRAFT
        report = original.read("review-r08/goldfish_review_report.md").decode()
        assert "Awaiting author decision" in report
        edits = r"^~~~markdown\n(.*?)\n~~~$"
        flags = re.MULTILINE | re.DOTALL
        assert re.findall(edits, report, flags) == re.findall(
            edits, (HERE / "goldfish_review_report.md").read_text(), flags
        )
        assert (
            original.read("review-r08/changes.csv").splitlines()[1:]
            == (HERE / "changes.csv").read_bytes().splitlines()[1:]
        )
    assert digest(OLD) == BASE == digest(ROOT / "review-r07/design" / NAME) and digest(NEW) == DRAFT
    subprocess.run(
        [sys.executable, "-B", "review-r07/verify_packet.py"],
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
    assert 'target("../review-evidence/after-r07/"+name,e.start,e.end)' in html
    assert 'target("../review-evidence/after-r08/"+name,e.new_start,e.new_end)' in html
    for path in (HERE / "r08.patch", CHECKS / "live.json", CHECKS / "results.json"):
        assert digest(path) in report
    assert BASE in report and DRAFT in report
    action = data["actions"]["R08"]
    assert set(data["actions"]) == {"R08"} and action["data"] == "checks/results.json"
    matrix = json.loads((CHECKS / "results.json").read_text())
    assert (
        data["cases"] == matrix["examples"] and len(data["descriptions"]) == len(data["cases"]) == 15
    )
    assert [data["cases"][item[2]]["name"] for item in action["stages"]] == [
        "Cleanup",
        "Scanner",
        "Two link acceptances",
        "Missing link fixture",
    ]
    assert data["name"] == NAME and "The author approved R08." in action["limit"]
    assert report.count("### E") == 10
    assert html.count("<script") == 2 and "<script src" not in html
    assert len({c["name"] for c in data["cases"]}) == 15
    tracker = (ROOT / "review-fresh/consolidated_review_report.md").read_text()
    state = re.findall(r"^\| \[(R\d\d)\]\(#r.*? \| (Resolved|Open) \|$", tracker, re.MULTILINE)
    assert state == [(f"R{i:02}", "Resolved" if i <= 11 else "Open") for i in range(1, 15)]
    matrix = read_csv(ROOT / "review-fresh/traceability.csv")
    assert Counter(dict(state)[r["Action"]] for r in matrix) == {"Resolved": 31, "Open": 10}
    rows = read_csv(HERE / "changes.csv")
    blocks = re.findall(r"^~~~markdown\n(.*?)\n~~~$", report, re.MULTILINE | re.DOTALL)
    assert len(rows) == len(data["edits"]) == len(blocks) == 10
    before, after = OLD.read_text().splitlines(), NEW.read_text().splitlines()
    assert (len(before), len(after)) == (464, 487)
    trace = {
        r["Finding"]: r
        for r in read_csv(ROOT / "review-fresh/traceability.csv")
        if r["Action"] == "R08"
    }
    issues = {i["id"]: i for i in data["issues"]}
    assert set(issues) == set(trace) == {"P04", "K04"}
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
        assert (
            issue["rationale"] == original.splitlines()[int(line) + 1]
            and issue["rationale"] in report
        )
        assert issue["scope"] in report and issue["original"] in report and issue["why"] in report
        assert (
            issue["action"] == "R08"
            and issue["summary"] in report
            and issue["reviewer"] == r["Reviewer"]
        )
        assert issue["edits"] == [e["code"] for e in data["edits"] if key in e["ids"]]
        assert report.count("### " + key + " · R08 · ") == 1
    rebuilt = before[:]
    items = list(zip(rows, data["edits"], blocks, strict=True))
    last = 0
    for n, (row, edit, text) in enumerate(items, 153):
        assert edit["code"] == row["Edit"] == f"E{n}"
        assert edit["action"] == row["Action"] == "R08"
        assert edit["ids"] == row["Findings"].split() and set(edit["ids"]) <= set(issues)
        assert edit["title"] == row["Change"]
        assert report.count(f"### E{n}\n") == 1 and edit["old"] != edit["change"]
        a, b, c, d = [
            int(row[key])
            for key in ("Before first", "Before last", "Applied first", "Applied last")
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
    with TemporaryDirectory(prefix="r08-review-") as tmp:
        test = Path(tmp) / REL
        test.parent.mkdir(parents=True)
        test.write_bytes(OLD.read_bytes())
        for options, expected in (([], NEW), (["--reverse"], OLD)):
            cmd = ["git", "apply", "--no-index", "--whitespace=error-all", *options]
            for args in (["--check"], []):
                subprocess.run([*cmd, *args, str(HERE / "r08.patch")], cwd=tmp, check=True)
            assert test.read_bytes() == expected.read_bytes()
    assert digest(OLD) == BASE


def verify_evidence(fresh):
    args = [sys.executable, "-B", str(CHECKS / "verify.py")]
    if fresh:
        args.extend(["--fresh", str(fresh.resolve(strict=True))])
    subprocess.run(args, cwd=ROOT, check=True)


def main():
    cmd = argparse.ArgumentParser(description=__doc__)
    cmd.add_argument("--fresh", type=Path, help="Optional output of checks/replay.py")
    opts = cmd.parse_args()
    size = manifest()
    verify_text()
    test_patch()
    verify_evidence(opts.fresh)
    print(
        f"Verified {size} manifest entries, two original Major findings, 10 edits and both patch directions."
    )
    print(
        "Verified the preserved 487-line R08 approval."
    )


if __name__ == "__main__":
    main()
