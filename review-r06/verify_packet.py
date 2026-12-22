"""Verify the accepted R06 patch, original files and public measurements in scratch space."""
import argparse
from collections import Counter
import csv
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
import re
import subprocess
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile

if not __debug__:
    raise RuntimeError("Use Python without -O to run the assertions.")

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
NAME = "2026-12-21-tree-ring-repository-lessons-design.md"
REL = Path("docs/designs") / NAME
OLD, NEW = ROOT / "review-evidence/after-r05" / NAME, HERE / "design" / NAME
APPLIED = ROOT / "review-evidence/after-r06" / NAME
ORIGINAL = "a83a255e7dad2885428f21ec9a787961b72f9bd1cd01c72c7565b3b1744b5d89"
BASE = "33f8587c3102cb25fa0b6cfe1b7ef4ab6e307cb7f5eb4009cdb5a59d78bf9bdf"
DRAFT = "7e211a86d807df813b1c26383ed589aae6a83a88282c4b59f9b600e86b9494e6"
CHECKS = HERE / "checks"


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def manifest():
    seen = set()
    for row in (HERE / "packet.sha256").read_text().splitlines():
        expected, rel = row.split("  ", 1)
        file = (ROOT / rel).resolve(strict=True)
        assert file.is_relative_to(ROOT) and file.is_file() and file not in seen, rel
        assert digest(file) == expected, rel
        seen.add(file)
    assert {OLD, NEW, HERE / "index.html", CHECKS / "writer.json",
            ROOT / "review-r345/packet.sha256", HERE / "r06.patch"} <= seen
    assert len(seen) == 310 and {APPLIED, HERE / "before-approval.zip"} <= seen
    assert digest(OLD) == BASE and digest(NEW) == digest(APPLIED) == DRAFT
    assert OLD.read_bytes() == (ROOT / "review-r345/design" / NAME).read_bytes()
    with ZipFile(HERE / "before-approval.zip") as original:
        assert original.testzip() is None
        keys = set(original.namelist())
        assert len(keys) == len(original.namelist())
        index = "review-r06/packet.sha256"
        manifest = original.read(index)
        assert sha256(manifest).hexdigest() == ORIGINAL
        previous = dict()
        for row in manifest.decode().splitlines():
            expected, item = row.split("  ", 1)
            path = APPLIED if item == REL.as_posix() else (ROOT / item).resolve(strict=True)
            assert path in seen and item not in previous
            source = original.read(item) if item in keys else path.read_bytes()
            assert sha256(source).hexdigest() == expected, item
            previous[item] = expected
        assert len(previous) == 308 and (keys - {index}) <= set(previous)
        assert original.read(REL.as_posix()) == OLD.read_bytes()
        assert previous["review-r06/design/" + NAME] == DRAFT
        prior = original.read("review-r06/goldfish_review_report.md").decode()
        assert "Awaiting author decision" in prior
        blocks = lambda s: re.findall(r"^~~~markdown\n(.*?)\n~~~$", s, re.M | re.S)
        assert blocks(prior) == blocks((HERE / "goldfish_review_report.md").read_text())
        assert original.read("review-r06/changes.csv").splitlines()[1:] == \
            (HERE / "changes.csv").read_bytes().splitlines()[1:]
        assert keys == {index} | {k for k, h in previous.items() if digest(APPLIED if k == REL.as_posix() else ROOT / k) != h}
    subprocess.run([sys.executable, "-B", "review-r345/verify_packet.py"],
                   cwd=ROOT, check=True, stdout=subprocess.PIPE)
    return len(seen)


def read_csv(path):
    with path.open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def verify_text():
    html = (HERE / "index.html").read_text()
    body = html.split('<script id="records" type="application/json">', 1)[1]
    data = json.loads(body.split("</script>", 1)[0])
    report = (HERE / "goldfish_review_report.md").read_text()
    assert report.startswith("Status: resolved\n") and "Awaiting author decision" not in report
    assert "R06 resolved" in html and "Applied · 438 lines" in html
    assert 'target("../review-evidence/after-r05/"+name,e.start,e.end)' in html
    assert 'target("../review-evidence/after-r06/"+name,e.new_start,e.new_end)' in html
    assert BASE in report and DRAFT in report and digest(HERE / "r06.patch") in report
    tracker = (ROOT / "review-fresh/consolidated_review_report.md").read_text()
    state = re.findall(r"^\| \[(R\d\d)\]\(#r.*? \| (Resolved|Open) \|$", tracker, re.M)
    assert state == [(f"R{i:02}", "Resolved" if i <= 10 else "Open") for i in range(1, 15)]
    matrix = read_csv(ROOT / "review-fresh/traceability.csv")
    assert Counter(dict(state)[r["Action"]] for r in matrix) == {"Resolved": 29, "Open": 12}
    rows = read_csv(HERE / "changes.csv")
    blocks = re.findall(r"^~~~markdown\n(.*?)\n~~~$", report, re.M | re.S)
    assert len(rows) == len(data["edits"]) == len(blocks) == 18
    before, after = OLD.read_text().splitlines(), NEW.read_text().splitlines()
    assert (len(before), len(after)) == (419, 438)
    trace = {r["Finding"]: r for r in read_csv(ROOT / "review-fresh/traceability.csv")
             if r["Action"] == "R06"}
    issues = {i["id"]: i for i in data["issues"]}
    assert set(issues) == set(trace) == {"C02", "P02", "K03", "D03", "F04"}
    assert len(data["issues"]) == 5 and report.count("***AI Suggestion:*** PROPOSE FIX") == 5
    assert Counter(i["severity"] for i in issues.values()) == {"Major": 3, "Nit": 2}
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
        assert report.count("### " + key + " · R06 · ") == 1
    rebuilt = before[:]
    items = list(zip(rows, data["edits"], blocks, strict=True))
    last = 0
    for n, (row, edit, text) in enumerate(items, 118):
        assert edit["code"] == row["Edit"] == f"E{n}"
        assert edit["action"] == row["Action"] == "R06"
        assert edit["ids"] == row["Findings"].split() and set(edit["ids"]) <= set(issues)
        assert edit["title"] == row["Change"]
        a, b, c, d = [int(row[key]) for key in
                      ("Before first", "Before last", "Applied first", "Applied last")]
        assert (a, b, c, d) == tuple(edit[k] for k in ("start", "end", "new_start", "new_end"))
        assert last < a <= b and c <= d
        last = b
        assert "\n".join(before[a-1:b]) == edit["old"]
        assert "\n".join(after[c-1:d]) == text == edit["change"]
    for _, e, text in reversed(items):
        rebuilt[e["start"]-1:e["end"]] = text.split("\n")
    assert rebuilt == after


def test_patch():
    with TemporaryDirectory(prefix="r06-review-") as tmp:
        test = Path(tmp) / REL
        test.parent.mkdir(parents=True)
        test.write_bytes(OLD.read_bytes())
        for options, expected in (([], NEW), (["--reverse"], OLD)):
            cmd = ["git", "apply", "--no-index", "--whitespace=error-all", *options]
            for args in (["--check"], []):
                subprocess.run([*cmd, *args, str(HERE / "r06.patch")], cwd=tmp, check=True)
            assert test.read_bytes() == expected.read_bytes()
    assert digest(OLD) == BASE


def saved_evidence():
    replay = subprocess.check_output([sys.executable, "-B", str(CHECKS / "check_archive.py")],
                                     cwd=ROOT, text=True)
    archive = json.loads(replay)
    assert archive == json.loads((CHECKS / "archive.json").read_text())
    assert archive["proof_digests_matching"] == archive["report_digests_matching"] == 64
    assert archive["changed_digests_after_compact_serialization"] == 64
    assert (archive["catalog_citations"], archive["catalog_pull_requests"]) == (56, 8)
    result = json.loads((CHECKS / "writer.json").read_text())
    assert result["real_provider_calls"] == result["scored_proposals"] == 0
    assert result["same_base_id"] and result["same_edit_id"]
    assert result["git_base"][1] != result["git_edit"][1]
    assert result["control_repeats"] == [[[True, n != 1, True]] * 2 for n in range(4)]
    conditions = ["team", "solo"]
    assert result["intact"] == result["restored"]
    assert [r["condition"] for r in result["intact"]] == conditions
    for r in result["intact"]:
        assert (r["gates"], r["status"], r["simulated_calls"], r["simulated_bytes"]) == (3, "passed", 1, 860)
    assert set(result["assignment_rejections"]) == {
        "absolute", "parent", "assigned_store", "changed_controls", "changed_stage"}
    cases = {
        "proof_missing": "unavailable_proof", "wrong_proof": "changed_proof",
        "changed_probe": "changed_proof", "activation_instead": "changed_proof",
        "provider_instead": "changed_proof", "report_missing": "unavailable_report",
        "extra_byte": "changed_report", "wrong_report": "changed_report",
        "link_same_bytes": "unavailable_report", "changed_draft": "changed_trial",
        "changed_filing": "changed_filing", "other_condition": "mapping", "other_path": "location"}
    expected = set(product(conditions, ("current", "historical_contrast_only"),
                           ("retrieval", "before_dispatch", "after_response"), cases))
    changes = result["changes"]
    assert len(changes) == len(expected) == 156
    for r in changes:
        expected.remove(tuple(r[k] for k in ("condition", "source", "at", "change")))
        assert r["packet_identical"] and not r["released"] and r["reason"] == cases[r["change"]]
        observed = tuple(r[k] for k in ("status", "simulated_dispatch", "simulated_receipt",
                                        "simulated_calls", "simulated_bytes"))
        if r["at"] == "after_response":
            assert observed == ("suppressed", True, "confirmed", 1, 860)
        else:
            assert observed == ("withheld", False, "none", 0, 0)
    assert not expected
    r = result["unknown_delivery"]
    assert r["simulated_receipt"] == "unknown" and not r["released"]
    assert r["simulated_calls"] is None and r["simulated_bytes"] is None
    extra = result["different_trial_controls"]
    assert len(extra) == 5 and {r["challenge"] for r in extra} == {
        "instrument", "result_code", "raw_signal", "subject", "measured_host"}
    for r in extra:
        assert r["hashes_match"] and r["new_id"] and r["ledger"] == "ready"
        assert r["operator_check"] == "rejected" and r["challenge"] == r["reason"]
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fresh", type=Path, help="New writer diagnostic JSON from check_writer.py")
    args = parser.parse_args()
    count = manifest()
    verify_text()
    test_patch()
    saved = saved_evidence()
    if args.fresh:
        fresh = json.loads(args.fresh.read_text())
        # A new commit may have a different timestamp. Compare the exact Git tree.
        assert re.fullmatch("[0-9a-f]{40}", fresh["git_edit"][0])
        assert fresh["git_edit"][1] == saved["git_edit"][1]
        fresh["git_edit"][0] = saved["git_edit"][0]
        assert fresh == saved
        print("New writer run matches every saved condition, tree, gate and outcome.")
    print(f"Verified {count} files, 5 findings, 18 edits, both patch directions and 64 archived attempts.")
    print("Checked 156 saved changes and 5 additional trials. The 438-line design matches the approval.")
    print("Verified the preserved 438-line R06 approval.")


if __name__ == "__main__":
    main()
