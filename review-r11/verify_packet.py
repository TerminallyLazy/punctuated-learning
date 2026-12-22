"""Verify the R11 approval, archived input and interruption diagnostics in disposable storage."""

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
OLD, NEW = ROOT / "review-evidence/after-r10" / NAME, HERE / "design" / NAME
APPLIED = ROOT / "review-evidence/after-r11" / NAME
ORIGINAL = "b9acb224b3dfe4027cbdcd86a8bffb3ed96ff261e0b23f6cb99b53aa2e2655f8"
CHECKS = HERE / "checks"
BASE = "768e2df8515a74dd05d325e7ffa5b36c0f538ea13861d8cd28aae2af1304578e"
DRAFT = "fad51036c4ff3347f80305fc339130c1fa065016a932682eab48c15e1544bdb7"
PREVIOUS = "2faf044e85daf32784ee53b111d8ab39a58a02af5dbdf39ec8b1aa3235f5c798"


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def manifest():
    file = HERE / "packet.sha256"
    prior = ROOT / "review-r10/packet.sha256"
    required = {ROOT / line.split("  ", 1)[1] for line in prior.read_text().splitlines()} | {prior}
    assert len(required) == 425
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
    assert (required | {APPLIED}) == seen and len(seen) == 450
    assert digest(APPLIED) == DRAFT
    with ZipFile(HERE / "before-approval.zip") as original:
        assert original.testzip() is None
        index = "review-r11/packet.sha256"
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
        assert len(frozen) == 448 and frozen["review-r10/packet.sha256"] == PREVIOUS
        assert keys == {index} | {
            k
            for k, h in frozen.items()
            if digest(APPLIED if k == REL.as_posix() else ROOT / k) != h
        }
        assert original.read(str(REL)) == OLD.read_bytes()
        assert frozen["review-r11/design/" + NAME] == DRAFT
        report = original.read("review-r11/goldfish_review_report.md").decode()
        assert "Awaiting author decision" in report
        edits = r"^~~~markdown\n(.*?)\n~~~$"
        flags = re.MULTILINE | re.DOTALL
        assert re.findall(edits, report, flags) == re.findall(
            edits, (HERE / "goldfish_review_report.md").read_text(), flags
        )
        assert (
            original.read("review-r11/changes.csv").splitlines()[1:]
            == (HERE / "changes.csv").read_bytes().splitlines()[1:]
        )
    assert digest(OLD) == BASE == digest(ROOT / "review-r10/design" / NAME) and digest(NEW) == DRAFT
    subprocess.run(
        [sys.executable, "-B", "review-r10/verify_packet.py"],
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
    assert 'target("../review-evidence/after-r10/"+name,e.start,e.end)' in html
    assert 'target("../review-evidence/after-r11/"+name,e.new_start,e.new_end)' in html
    for path in (
        HERE / "r11.patch",
        CHECKS / "observed/live.json",
        CHECKS / "results.json",
        CHECKS / "contract.md",
        CHECKS / "observed/measured.json",
        CHECKS / "example-interruptions.jsonl",
        CHECKS / "interruption.schema.json",
    ):
        assert digest(path) in report
    assert BASE in report and DRAFT in report
    action = data["actions"]["R11"]
    assert set(data["actions"]) == {"R11"} and action["data"] == "checks/results.json"
    matrix = json.loads((CHECKS / "results.json").read_text())
    assert len(data["details"]) == len(data["cases"]) == 5
    assert data["results"] == matrix and data["cases"] == matrix["cases"]
    assert [item[2] for item in action["stages"]] == list(range(5))
    assert [item[3] for item in action["stages"]] == [True, True, True, True, False]
    assert [c["run"] for c in data["cases"]] == [
        "r11-early",
        "r11-before_ninth",
        "r11-after_usage",
        "r11-split_log",
        "r11-complete",
    ]
    assert data["name"] == NAME and "The author approved R11." in action["limit"]
    assert report.count("### E") == 16
    assert html.count("<script") == 2 and "<script src" not in html
    assert (
        "16 edits applied across one Major finding and one Nit. The transfer study remains open."
        in html
    )
    a, b = data["cases"][1:3]
    assert (a["decisions"], a["paired_rows"]) == (b["decisions"], b["paired_rows"]) == (8, 8)
    assert b["decision_tokens"] - a["decision_tokens"] == 408 and b["bytes"] - a["bytes"] == 828
    sums = [
        sum(c[k] for c in data["cases"])
        for k in ("decision_calls", "decision_tokens", "bytes", "builds", "checks")
    ]
    assert sums == [31, 9672, 17356, 2, 12]
    assert matrix["study"]["physical"]["calls"]["actual"] == 48
    assert matrix["only_interrupted"]["catches"] is None
    assert matrix["only_interrupted"]["known_evidence_bytes"] == 12810
    assert matrix["study"]["interruptions"] == matrix["only_interrupted"]["interruptions"]
    assert matrix["study"]["unpaired_receipts"] == 2
    assert 'data-study="only_interrupted"' in html and 'data-study="study"' in html
    tracker = (ROOT / "review-fresh/consolidated_review_report.md").read_text()
    state = re.findall(r"^\| \[(R\d\d)\]\(#r.*? \| (Resolved|Open) \|$", tracker, re.MULTILINE)
    assert state == [(f"R{i:02}", "Resolved" if i <= 12 else "Open") for i in range(1, 15)]
    matrix = read_csv(ROOT / "review-fresh/traceability.csv")
    assert Counter(dict(state)[r["Action"]] for r in matrix) == {"Resolved": 33, "Open": 8}
    rows = read_csv(HERE / "changes.csv")
    blocks = re.findall(r"^~~~markdown\n(.*?)\n~~~$", report, re.MULTILINE | re.DOTALL)
    assert len(rows) == len(data["edits"]) == len(blocks) == 16
    before, after = OLD.read_text().splitlines(), NEW.read_text().splitlines()
    assert (len(before), len(after)) == (522, 540)
    trace = {
        r["Finding"]: r
        for r in read_csv(ROOT / "review-fresh/traceability.csv")
        if r["Action"] == "R11"
    }
    issues = {i["id"]: i for i in data["issues"]}
    assert set(issues) == set(trace) == {"M02", "T04"}
    assert len(data["issues"]) == 2 and report.count("***AI Suggestion:*** PROPOSE FIX") == 2
    assert Counter(i["severity"] for i in issues.values()) == {"Major": 1, "Nit": 1}
    for key, issue in issues.items():
        r = trace[key]
        assert (
            r["Action severity"] == "Major"
            and issue["persona"] == {"M02": "egm-zoom-out", "T04": "egm-style"}[key]
        )
        assert r["Reviewer severity"] == issue["severity"] and r["Stage"] == str(issue["stage"])
        path, line = issue["source"].split("#L")
        assert path == "../review-fresh/" + r["Stage report"]
        original = (HERE / path).read_text()
        assert issue["title"] in original.splitlines()[int(line) - 1]
        assert r["Observation"] == issue["observation"] and issue["observation"] in report
        assert issue["rationale"] == "\n".join(
            original.splitlines()[int(line) + 1 : int(line) + (4 if key == "M02" else 2)]
        )
        assert (
            "\n".join("  > " + part if part else "  >" for part in issue["rationale"].splitlines())
            in report
        )
        assert issue["scope"] in report and issue["original"] in report and issue["why"] in report
        assert (
            issue["action"] == "R11"
            and issue["summary"] in report
            and issue["reviewer"] == r["Reviewer"]
        )
        assert issue["edits"] == [e["code"] for e in data["edits"] if key in e["ids"]]
        assert report.count("### " + key + " · R11 · ") == 1
    rebuilt = before[:]
    items = list(zip(rows, data["edits"], blocks, strict=True))
    last = 0
    for n, (row, edit, text) in enumerate(items, 190):
        assert edit["code"] == row["Edit"] == f"E{n}"
        assert edit["action"] == row["Action"] == "R11"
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
    with TemporaryDirectory(prefix="r11-review-") as tmp:
        test = Path(tmp) / REL
        test.parent.mkdir(parents=True)
        test.write_bytes(OLD.read_bytes())
        for options, expected in (([], NEW), (["--reverse"], OLD)):
            cmd = ["git", "apply", "--no-index", "--whitespace=error-all", *options]
            for args in (["--check"], []):
                subprocess.run([*cmd, *args, str(HERE / "r11.patch")], cwd=tmp, check=True)
            assert test.read_bytes() == expected.read_bytes()
    assert digest(OLD) == BASE


def verify_evidence(fresh):
    args = [sys.executable, "-B", str(CHECKS / "verify.py"), "--node"]
    if fresh:
        args.extend(["--fresh", str(fresh.resolve(strict=True))])
    subprocess.run(args, cwd=ROOT, check=True)


def main():
    cmd = argparse.ArgumentParser(description=__doc__)
    cmd.add_argument(
        "--fresh",
        type=Path,
        help="Optional directory containing live.json and measured.json",
    )
    opts = cmd.parse_args()
    size = manifest()
    verify_text()
    test_patch()
    verify_evidence(opts.fresh)
    print(f"Verified {size} manifest entries, two findings, 16 edits and both patch directions.")
    print("Verified the preserved 540-line R11 approval.")


if __name__ == "__main__":
    main()
