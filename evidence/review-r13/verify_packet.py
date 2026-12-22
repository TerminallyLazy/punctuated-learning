"""Verify the R13 approval, archived input and delivery tests in disposable storage."""

import argparse
import ast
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
OLD, NEW = ROOT / "review-evidence/after-r12" / NAME, HERE / "design" / NAME
APPLIED = ROOT / "review-evidence/after-r13" / NAME
ORIGINAL = "4472f11ea6c654c2ad5f89be9b2a381785c6747c61936ca8f2189235d4435750"
CHECKS = HERE / "checks"
BASE = "d080f72fe21cd5d6864cd6edbf3eec48b8abd9ee2f095f29ff4944ee2a488ffa"
DRAFT = "81aa1d41b55df74f3da71525172157e3c0896f2d186af6b94474610ccceffa7d"
PREVIOUS = "92f317743277a450e345366cdd7b40709a73aec78846a3234fcff28e02476f92"


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def manifest():
    file = HERE / "packet.sha256"
    prior = ROOT / "review-r12/packet.sha256"
    required = {ROOT / line.split("  ", 1)[1] for line in prior.read_text().splitlines()} | {prior}
    assert len(required) == 480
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
    assert (required | {APPLIED}) == seen and len(seen) == 495
    assert digest(APPLIED) == DRAFT
    with ZipFile(HERE / "before-approval.zip") as original:
        assert original.testzip() is None
        index = "review-r13/packet.sha256"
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
        assert len(frozen) == 493 and frozen["review-r12/packet.sha256"] == PREVIOUS
        assert keys == {index} | {
            k
            for k, h in frozen.items()
            if digest(APPLIED if k == REL.as_posix() else ROOT / k) != h
        }
        assert original.read(str(REL)) == OLD.read_bytes()
        assert frozen["review-r13/design/" + NAME] == DRAFT
        report = original.read("review-r13/goldfish_review_report.md").decode()
        assert "Awaiting author decision" in report
        edits = r"^~~~markdown\n(.*?)\n~~~$"
        flags = re.MULTILINE | re.DOTALL
        assert re.findall(edits, report, flags) == re.findall(
            edits, (HERE / "goldfish_review_report.md").read_text(), flags
        )
        assert (
            original.read("review-r13/changes.csv").splitlines()[1:]
            == (HERE / "changes.csv").read_bytes().splitlines()[1:]
        )
    assert digest(OLD) == BASE == digest(ROOT / "review-r12/design" / NAME) and digest(NEW) == DRAFT
    subprocess.run(
        [sys.executable, "-B", "review-r12/verify_packet.py"],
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
    assert 'target("../review-evidence/after-r12/"+name,e.start,e.end)' in html
    assert 'target("../review-evidence/after-r13/"+name,e.new_start,e.new_end)' in html
    for path in (
        HERE / "r13.patch",
        CHECKS / "README.md",
        CHECKS / "observed/operator.json",
        *(CHECKS / (k + ".py") for k in ("exercise", "meter", "commands", "verify")),
    ):
        assert digest(path) in report
    assert BASE in report and DRAFT in report
    action = data["actions"]["R13"]
    assert set(data["actions"]) == {"R13"} and action["data"] == "checks/observed/operator.json"
    cases = json.loads((CHECKS / "observed/operator.json").read_text())["cases"]
    source = {item["case"]: item for item in cases}
    assert len(data["details"]) == len(data["cases"]) == len(action["stages"]) == 6
    selected = [
        ("send", "display"),
        ("send", "ordinary"),
        ("before", "early-stop"),
        ("send", "late-stop"),
        ("send", "lost-check"),
        ("plugin_0101", "unverified"),
    ]
    for i, (case, title) in enumerate(selected):
        actual = source[case]["views"][title]
        version = "0.10.1" if case == "plugin_0101" else "0.19.0"
        assert data["cases"][i] == dict(actual, version=version)
        assert action["stages"][i][2:] == [i, i > 1]
    assert [row["case"] for row in data["routes"]] == ["caution", "correction", "inconclusive"]
    for row in data["routes"]:
        events = source[row["case"]]["events"]
        assert len(row["labels"]) == len(events)
        assert row["events"] == [{k: e[k] for k in ("id", "status", "used_bytes")} for e in events]
    assert data["name"] == NAME and "The author approved R13." in action["limit"]
    assert report.count("### E") == 14
    assert html.count("<script") == 2 and "<script src" not in html
    assert (
        "14 edits applied across two Major and four Nit findings. R13 left two findings open."
        in html
    )
    # Compare literal commands without executing strings from the design or evidence.
    nodes = ast.parse((CHECKS / "commands.py").read_text()).body
    defs = {a.targets[0].id: ast.literal_eval(a.value) for a in nodes if isinstance(a, ast.Assign)}
    wanted = [
        defs["SETUP"],
        defs["RECORD"],
        defs["RECALL"] + "\n" + defs["INVESTIGATE"],
        defs["APPROVE"],
        defs["RECALL"],
        defs["SHOW"],
        defs["ASK"],
    ]
    pattern = r"^```bash\n(.*?)\n```$"
    assert re.findall(pattern, report, re.MULTILINE | re.DOTALL) == wanted
    assert re.findall(pattern, NEW.read_text(), re.MULTILINE | re.DOTALL)[0:7] == wanted
    assert (
        report.index(defs["RECORD"])
        < report.index("Pause here for human review")
        < report.index(defs["APPROVE"])
    )
    guide = re.findall(pattern, (CHECKS / "README.md").read_text(), re.MULTILINE | re.DOTALL)
    assert len(guide) == 2
    for command in guide + wanted:
        subprocess.run(["bash", "-n"], input=command, text=True, check=True)
    for href in re.findall(r'href="([^"]+)"', html.split('<script id="records"')[0]):
        path = href.split("#", 1)[0]
        if path:
            target = (HERE / path).resolve(strict=True)
            assert target.is_relative_to(ROOT) and target.is_file()
    tracker = (ROOT / "review-fresh/consolidated_review_report.md").read_text()
    state = re.findall(r"^\| \[(R\d\d)\]\(#r.*? \| (Resolved|Open) \|$", tracker, re.MULTILINE)
    assert state == [(f"R{i:02}", "Resolved") for i in range(1, 15)]
    matrix = read_csv(ROOT / "review-fresh/traceability.csv")
    assert Counter(dict(state)[r["Action"]] for r in matrix) == {"Resolved": 41}
    rows = read_csv(HERE / "changes.csv")
    blocks = re.findall(r"^~~~markdown\n(.*?)\n~~~$", report, re.MULTILINE | re.DOTALL)
    assert len(rows) == len(data["edits"]) == len(blocks) == 14
    before, after = OLD.read_text().splitlines(), NEW.read_text().splitlines()
    assert (len(before), len(after)) == (559, 615)
    trace = {
        r["Finding"]: r
        for r in read_csv(ROOT / "review-fresh/traceability.csv")
        if r["Action"] == "R13"
    }
    issues = {i["id"]: i for i in data["issues"]}
    assert set(issues) == set(trace) == {"F01", "F02", "C05", "F03", "S02", "T05"}
    assert len(data["issues"]) == 6 and report.count("***AI Suggestion:*** PROPOSE FIX") == 6
    assert Counter(i["severity"] for i in issues.values()) == {"Major": 2, "Nit": 4}
    for key, issue in issues.items():
        r = trace[key]
        assert r["Action severity"] == "Major" and issue["persona"] == {
            "S02": "egm-structural",
            "C05": "egm-comprehension",
        }.get(key, "egm-style")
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
            issue["action"] == "R13"
            and issue["summary"] in report
            and issue["reviewer"] == r["Reviewer"]
        )
        assert issue["edits"] == [e["code"] for e in data["edits"] if key in e["ids"]]
        assert report.count("### " + key + " · R13 · ") == 1
    rebuilt = before[:]
    items = list(zip(rows, data["edits"], blocks, strict=True))
    last = 0
    for n, (row, edit, text) in enumerate(items, 220):
        assert edit["code"] == row["Edit"] == f"E{n}"
        assert edit["action"] == row["Action"] == "R13"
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
    with TemporaryDirectory(prefix="r13-review-") as tmp:
        test = Path(tmp) / REL
        test.parent.mkdir(parents=True)
        test.write_bytes(OLD.read_bytes())
        for options, expected in (([], NEW), (["--reverse"], OLD)):
            cmd = ["git", "apply", "--no-index", "--whitespace=error-all", *options]
            for args in (["--check"], []):
                subprocess.run([*cmd, *args, str(HERE / "r13.patch")], cwd=tmp, check=True)
            assert test.read_bytes() == expected.read_bytes()
    assert digest(OLD) == BASE


def verify_evidence(fresh):
    args = [sys.executable, "-I", "-B", str(CHECKS / "verify.py")]
    if fresh:
        args.extend(["--fresh", str(fresh.resolve(strict=True))])
    subprocess.run(args, cwd=ROOT, check=True)


def main():
    cmd = argparse.ArgumentParser(description=__doc__)
    cmd.add_argument(
        "--fresh",
        type=Path,
        help="Optional operator.json from an independent replay",
    )
    opts = cmd.parse_args()
    size = manifest()
    verify_text()
    test_patch()
    verify_evidence(opts.fresh)
    print(f"Verified {size} manifest entries, six findings, 14 edits and both patch directions.")
    print("Verified the preserved 615-line R13 approval.")


if __name__ == "__main__":
    main()
