"""Verify the R12 approval, archived input and amended runner tests in disposable storage."""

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
OLD, NEW = ROOT / "review-evidence/after-r11" / NAME, HERE / "design" / NAME
APPLIED = ROOT / "review-evidence/after-r12" / NAME
ORIGINAL = "16a761bae95932b95ef6b4d7197f52b19b840c9a1b8b61cd7a41bd24a4d455c5"
CHECKS = HERE / "checks"
BASE = "fad51036c4ff3347f80305fc339130c1fa065016a932682eab48c15e1544bdb7"
DRAFT = "d080f72fe21cd5d6864cd6edbf3eec48b8abd9ee2f095f29ff4944ee2a488ffa"
PREVIOUS = "1a089b03cfec61c30e2536fd2b6046b8ee6a2b8a632331723aa27ba128c3d49a"


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def manifest():
    file = HERE / "packet.sha256"
    prior = ROOT / "review-r11/packet.sha256"
    required = {ROOT / line.split("  ", 1)[1] for line in prior.read_text().splitlines()} | {prior}
    assert len(required) == 451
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
    assert (required | {APPLIED}) == seen and len(seen) == 479
    assert digest(APPLIED) == DRAFT
    with ZipFile(HERE / "before-approval.zip") as original:
        assert original.testzip() is None
        index = "review-r12/packet.sha256"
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
        assert len(frozen) == 476 and frozen["review-r11/packet.sha256"] == PREVIOUS
        assert keys == {index} | {k for k, h in frozen.items() if digest(APPLIED if k == REL.as_posix() else ROOT / k) != h}
        assert original.read(str(REL)) == OLD.read_bytes()
        assert frozen["review-r12/design/" + NAME] == DRAFT
        report = original.read("review-r12/goldfish_review_report.md").decode()
        assert "Awaiting author decision" in report
        edits = r"^~~~markdown\n(.*?)\n~~~$"
        flags = re.MULTILINE | re.DOTALL
        assert re.findall(edits, report, flags) == re.findall(
            edits, (HERE / "goldfish_review_report.md").read_text(), flags
        )
        assert (
            original.read("review-r12/changes.csv").splitlines()[1:]
            == (HERE / "changes.csv").read_bytes().splitlines()[1:]
        )
    assert digest(OLD) == BASE == digest(ROOT / "review-r11/design" / NAME) and digest(NEW) == DRAFT
    subprocess.run(
        [sys.executable, "-B", "review-r11/verify_packet.py"],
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
    assert 'target("../review-evidence/after-r11/"+name,e.start,e.end)' in html
    assert 'target("../review-evidence/after-r12/"+name,e.new_start,e.new_end)' in html
    for path in (
        HERE / "r12.patch",
        CHECKS / "subject.patch",
        HERE / "lesson-transfer/README.md",
        HERE / "lesson-transfer/test_amended.py",
        CHECKS / "results.json",
        *(
            CHECKS / ("observed/" + k + ".json")
            for k in ("capture", "delivery", "timing", "handoff", "compatibility")
        ),
    ):
        assert digest(path) in report
    assert BASE in report and DRAFT in report
    action = data["actions"]["R12"]
    assert set(data["actions"]) == {"R12"} and action["data"] == "checks/results.json"
    matrix = json.loads((CHECKS / "results.json").read_text())
    assert len(data["details"]) == len(data["cases"]) == 5
    assert data["results"] == matrix and data["cases"] == matrix["writer"]
    assert [item[2] for item in action["stages"]] == list(range(5))
    assert [item[3] for item in action["stages"]] == [False, False, True, False, False]
    assert [c["stage"] for c in data["cases"]] == [
        "baseline",
        "documentation",
        "edited",
        "restored",
        "final",
    ]
    assert data["name"] == NAME and "The author approved R12." in action["limit"]
    assert report.count("### E") == 14
    assert html.count("<script") == 2 and "<script src" not in html
    assert "14 edits applied across two Major findings. R12 left eight findings open." in html
    assert matrix["captures"] == 39 and matrix["rejected"] == 34 and len(matrix["traces"]) == 7
    assert [s["passed"]["explicit"] for s in matrix["writer"]] == [True, True, False, True, True]
    assert (matrix["writer_calls"], matrix["writer_quotations"], matrix["writer_abstentions"]) == (
        4,
        1,
        3,
    )
    assert matrix["finder"]["delivery"]["shown"] == 2 and matrix["finder"]["timing"]["shown"] == 1
    assert [m["calls"] for m in matrix["boundaries"]] == [0, 0, 1, 0]
    guide = (HERE / "lesson-transfer/README.md").read_text()
    commands = re.findall(r"^```bash\n(.*?)\n```$", guide, re.MULTILINE | re.DOTALL)
    assert len(commands) == 4 and commands[1] in NEW.read_text()
    assert "capture.py" in commands[3] and "--case all" in commands[3]
    for command in commands:
        subprocess.run(["bash", "-n"], input=command, text=True, check=True)
    for href in re.findall(r'href="([^"]+)"', html.split('<script id="records"')[0]):
        path = href.split("#", 1)[0]
        if path:
            target = (HERE / path).resolve(strict=True)
            assert target.is_relative_to(ROOT) and target.is_file()
    tracker = (ROOT / "review-fresh/consolidated_review_report.md").read_text()
    state = re.findall(r"^\| \[(R\d\d)\]\(#r.*? \| (Resolved|Open) \|$", tracker, re.MULTILINE)
    assert state == [(f"R{i:02}", "Resolved" if i <= 13 else "Open") for i in range(1, 15)]
    matrix = read_csv(ROOT / "review-fresh/traceability.csv")
    assert Counter(dict(state)[r["Action"]] for r in matrix) == {"Resolved": 39, "Open": 2}
    rows = read_csv(HERE / "changes.csv")
    blocks = re.findall(r"^~~~markdown\n(.*?)\n~~~$", report, re.MULTILINE | re.DOTALL)
    assert len(rows) == len(data["edits"]) == len(blocks) == 14
    before, after = OLD.read_text().splitlines(), NEW.read_text().splitlines()
    assert (len(before), len(after)) == (540, 559)
    trace = {
        r["Finding"]: r
        for r in read_csv(ROOT / "review-fresh/traceability.csv")
        if r["Action"] == "R12"
    }
    issues = {i["id"]: i for i in data["issues"]}
    assert set(issues) == set(trace) == {"P06", "K05"}
    assert len(data["issues"]) == 2 and report.count("***AI Suggestion:*** PROPOSE FIX") == 2
    assert Counter(i["severity"] for i in issues.values()) == {"Major": 2}
    for key, issue in issues.items():
        r = trace[key]
        assert (
            r["Action severity"] == "Major"
            and issue["persona"]
            == {"P06": "egm-implementation-readiness", "K05": "egm-codebase-details"}[key]
        )
        assert r["Reviewer severity"] == issue["severity"] and r["Stage"] == str(issue["stage"])
        path, line = issue["source"].split("#L")
        assert path == "../review-fresh/" + r["Stage report"]
        original = (HERE / path).read_text()
        assert issue["title"] in original.splitlines()[int(line) - 1]
        assert r["Observation"] == issue["observation"] and issue["observation"] in report
        assert issue["rationale"] == "\n".join(original.splitlines()[int(line) + 1 : int(line) + 2])
        assert (
            "\n".join("  > " + part if part else "  >" for part in issue["rationale"].splitlines())
            in report
        )
        assert issue["scope"] in report and issue["original"] in report and issue["why"] in report
        assert (
            issue["action"] == "R12"
            and issue["summary"] in report
            and issue["reviewer"] == r["Reviewer"]
        )
        assert issue["edits"] == [e["code"] for e in data["edits"] if key in e["ids"]]
        assert report.count("### " + key + " · R12 · ") == 1
    rebuilt = before[:]
    items = list(zip(rows, data["edits"], blocks, strict=True))
    last = 0
    for n, (row, edit, text) in enumerate(items, 206):
        assert edit["code"] == row["Edit"] == f"E{n}"
        assert edit["action"] == row["Action"] == "R12"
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
    with TemporaryDirectory(prefix="r12-review-") as tmp:
        test = Path(tmp) / REL
        test.parent.mkdir(parents=True)
        test.write_bytes(OLD.read_bytes())
        for options, expected in (([], NEW), (["--reverse"], OLD)):
            cmd = ["git", "apply", "--no-index", "--whitespace=error-all", *options]
            for args in (["--check"], []):
                subprocess.run([*cmd, *args, str(HERE / "r12.patch")], cwd=tmp, check=True)
            assert test.read_bytes() == expected.read_bytes()
    assert digest(OLD) == BASE


def verify_evidence(fresh):
    summary = subprocess.check_output(
        [sys.executable, "-I", "-B", str(CHECKS / "summarize.py")], cwd=ROOT
    )
    assert summary == (CHECKS / "results.json").read_bytes()
    args = [sys.executable, "-I", "-B", str(CHECKS / "verify.py")]
    if fresh:
        args.extend(["--fresh", str(fresh.resolve(strict=True))])
    subprocess.run(args, cwd=ROOT, check=True)


def main():
    cmd = argparse.ArgumentParser(description=__doc__)
    cmd.add_argument(
        "--fresh",
        type=Path,
        help="Optional directory with five fresh suite files from the example",
    )
    opts = cmd.parse_args()
    size = manifest()
    verify_text()
    test_patch()
    verify_evidence(opts.fresh)
    print(f"Verified {size} manifest entries, two findings, 14 edits and both patch directions.")
    print(
        "Verified the preserved 559-line R12 approval."
    )


if __name__ == "__main__":
    main()
