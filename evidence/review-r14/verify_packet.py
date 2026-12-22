"""Verify the R14 approval, archived input and evidence in disposable storage."""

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
OLD, NEW = ROOT / "review-evidence/after-r13" / NAME, HERE / "design" / NAME
APPLIED = ROOT / "review-evidence/after-r14" / NAME
ORIGINAL = "b9e1bc501a10157ec2a260e18a953d8d5c777746655ee33897ba384beb3fb15b"
CHECKS = HERE / "checks"
BASE = "81aa1d41b55df74f3da71525172157e3c0896f2d186af6b94474610ccceffa7d"
DRAFT = "ec50cdea2bb1615e08702ae487b88278b40f6280f24e659fc75d7cd1f829fc70"
PREVIOUS = "766c8b8a3eb0074eda9c869af67058eb2ac0e55e237a7afd21902aa9ecec824d"


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def manifest():
    file = HERE / "packet.sha256"
    prior = ROOT / "review-r13/packet.sha256"
    required = {ROOT / line.split("  ", 1)[1] for line in prior.read_text().splitlines()} | {prior}
    assert len(required) == 496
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
    assert (required | {APPLIED}) == seen and len(seen) == 508
    assert digest(APPLIED) == DRAFT
    with ZipFile(HERE / "before-approval.zip") as original:
        assert original.testzip() is None
        index = "review-r14/packet.sha256"
        raw = original.read(index)
        assert sha256(raw).hexdigest() == ORIGINAL
        keys = set(original.namelist())
        assert len(keys) == len(original.namelist())
        frozen = {}
        for row in raw.decode().splitlines():
            expected, item = row.split("  ", 1)
            path = APPLIED if item == str(REL) else (ROOT / item).resolve(strict=True)
            assert path in seen and item not in frozen
            body = original.read(item) if item in keys else path.read_bytes()
            assert sha256(body).hexdigest() == expected, item
            frozen[item] = expected
        assert len(frozen) == 506 and frozen["review-r13/packet.sha256"] == PREVIOUS
        assert keys == {index} | {k for k, h in frozen.items() if digest(APPLIED if k == str(REL) else ROOT / k) != h}
        assert original.read(str(REL)) == OLD.read_bytes()
        assert frozen["review-r14/design/" + NAME] == DRAFT
        report = original.read("review-r14/goldfish_review_report.md").decode()
        assert "Awaiting author decision" in report
        edits = r"^~~~markdown\n(.*?)\n~~~$"
        flags = re.MULTILINE | re.DOTALL
        assert re.findall(edits, report, flags) == re.findall(
            edits, (HERE / "goldfish_review_report.md").read_text(), flags
        )
        assert (
            original.read("review-r14/changes.csv").splitlines()[1:]
            == (HERE / "changes.csv").read_bytes().splitlines()[1:]
        )
    assert digest(OLD) == BASE == digest(ROOT / "review-r13/design" / NAME) and digest(NEW) == DRAFT
    subprocess.run(
        [sys.executable, "-B", "review-r13/verify_packet.py"],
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
    assert 'target("../review-evidence/after-r13/"+name,e.start,e.end)' in html
    assert 'target("../review-evidence/after-r14/"+name,e.new_start,e.new_end)' in html
    for path in (
        HERE / "r14.patch",
        CHECKS / "README.md",
        CHECKS / "results.json",
        CHECKS / "verify.py",
    ):
        assert digest(path) in report
    assert BASE in report and DRAFT in report
    action = data["actions"]["R14"]
    assert set(data["actions"]) == {"R14"} and action["data"] == "checks/results.json"
    assert data["results"] == json.loads((CHECKS / "results.json").read_text())
    assert len(data["cases"]) == len(action["stages"]) == 5
    paths = [
        "../lessons/results/interventions.json#L280-L311",
        "../lessons/results/interventions.json#L472-L503",
        "../review-r12/checks/observed/handoff.json",
        "../review-r12/checks/observed/handoff.json",
        "../review-r13/checks/observed/operator.json",
    ]
    for i, case in enumerate(data["cases"]):
        assert case["yes"] is (i in (2, 3)) and case["path"] == paths[i]
        assert case["caption"] and case["reason"] and case["question"].endswith("?")
        assert action["stages"][i][2:] == [i, i % 2 == 0]
        assert (HERE / paths[i].split("#")[0]).is_file()
    assert data["name"] == NAME and "The author approved R14." in action["limit"]
    assert report.count("### E") == 2
    assert html.count("<script") == 2 and "<script src" not in html
    assert "Both edits applied. All 41 findings in this review are resolved." in html
    first, second = data["edits"]
    assert first["change"].startswith(first["old"] + "\n\n")
    assert [s.split("**")[1] for s in first["change"].splitlines() if s.startswith("- **")] == [
        "Project notes.",
        "Plugin activation.",
        "Team lessons.",
    ]
    assert [e["ids"] for e in data["edits"]] == [["C04"], ["S01"]]
    assert (first["start"], first["end"], first["new_start"], first["new_end"]) == (14, 14, 14, 20)
    assert (second["start"], second["end"], second["new_start"], second["new_end"]) == (
        92,
        92,
        98,
        98,
    )
    for ref in ("sqlite/src/lessons.rs#L403-L409", "core/src/lessons.rs#L345-L358"):
        path = "Tree-Ring-Memory/crates/tree-ring-memory-" + ref
        assert second["change"].count("(../../" + path + ")") == 1
        assert 'href="../' + path + '"' in html
    for e in data["edits"]:
        for path in re.findall(r"\]\((\.\./\.\./[^)]+)\)", e["change"]):
            target = (NEW.parent / path.split("#")[0]).resolve(strict=True)
            assert target.is_relative_to(ROOT) and target.is_file()
            if "#L" in path:
                a, b = map(int, path.split("#L")[1].split("-L"))
                assert 1 <= a <= b <= len(target.read_text().splitlines())
    assert (
        second["change"].split("requires the same lesson,")[1]
        == second["old"].split("require the same lesson,")[1]
    )
    for doc, n in [(CHECKS / "README.md", 2), (HERE / "README.md", 1)]:
        guide = re.findall(r"^```bash\n(.*?)\n```$", doc.read_text(), re.MULTILINE | re.DOTALL)
        assert len(guide) == n
        for command in guide:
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
    assert len(rows) == len(data["edits"]) == len(blocks) == 2
    before, after = OLD.read_text().splitlines(), NEW.read_text().splitlines()
    assert (len(before), len(after)) == (615, 621)
    trace = {
        r["Finding"]: r
        for r in read_csv(ROOT / "review-fresh/traceability.csv")
        if r["Action"] == "R14"
    }
    issues = {i["id"]: i for i in data["issues"]}
    assert set(issues) == set(trace) == {"C04", "S01"}
    assert len(data["issues"]) == 2 and report.count("***AI Suggestion:*** PROPOSE FIX") == 2
    assert Counter(i["severity"] for i in issues.values()) == {"Nit": 2}
    for key, issue in issues.items():
        r = trace[key]
        assert (
            r["Action severity"] == "Nit"
            and issue["persona"]
            == {
                "S01": "egm-structural",
                "C04": "egm-comprehension",
            }[key]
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
            issue["action"] == "R14"
            and issue["summary"] in report
            and issue["reviewer"] == r["Reviewer"]
        )
        assert issue["edits"] == [e["code"] for e in data["edits"] if key in e["ids"]]
        assert report.count("### " + key + " · R14 · ") == 1
    rebuilt = before[:]
    items = list(zip(rows, data["edits"], blocks, strict=True))
    last = 0
    for n, (row, edit, text) in enumerate(items, 234):
        assert edit["code"] == row["Edit"] == f"E{n}"
        assert edit["action"] == row["Action"] == "R14"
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
    with TemporaryDirectory(prefix="r14-review-") as tmp:
        test = Path(tmp) / REL
        test.parent.mkdir(parents=True)
        test.write_bytes(OLD.read_bytes())
        for options, expected in (([], NEW), (["--reverse"], OLD)):
            cmd = ["git", "apply", "--no-index", "--whitespace=error-all", *options]
            for args in (["--check"], []):
                subprocess.run([*cmd, *args, str(HERE / "r14.patch")], cwd=tmp, check=True)
            assert test.read_bytes() == expected.read_bytes()
    assert digest(OLD) == BASE


def verify_evidence(logs):
    args = [sys.executable, "-I", "-B", str(CHECKS / "verify.py")]
    if logs:
        args.extend(["--logs", str(logs.resolve(strict=True))])
    subprocess.run(args, cwd=ROOT, check=True)


def main():
    cmd = argparse.ArgumentParser(description=__doc__)
    cmd.add_argument(
        "--logs",
        type=Path,
        help="Optional directory with unit.log and cli.log from a fresh Rust test run",
    )
    opts = cmd.parse_args()
    size = manifest()
    verify_text()
    test_patch()
    verify_evidence(opts.logs)
    print(f"Verified {size} manifest entries, two findings, two edits and both patch directions.")
    print(
        "The 621-line R14 design matches the approval. All 41 findings in the 362-line review are closed. Transfer remains unmeasured."
    )


if __name__ == "__main__":
    main()
