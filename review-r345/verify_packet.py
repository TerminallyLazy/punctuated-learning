"""Check accepted R03–R05 edits, source files and diagnostic summaries offline. Patch scratch copies only."""
import csv
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import re
import subprocess
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile

if not __debug__:
    raise RuntimeError("Use Python without -O so the checks run.")

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
NAME = "2026-12-21-tree-ring-repository-lessons-design.md"
TARGET = Path("docs/designs") / NAME
LIVE = ROOT / "review-evidence/after-r05" / NAME
ARCHIVE = ROOT / "tree-ring-r03-r05-review.zip"
SOURCE = ROOT / "review-evidence/after-r02" / NAME
FIRST, FULL = HERE / "after-r04" / NAME, HERE / "design" / NAME
FILES = (SOURCE, FIRST, FULL)
HASHES = (
    "f9dfe244e2272cae3a4f53f6b7fc495178241b397922bc9052b26894f06087f1",
    "9e6dcb9fd76d888d6863a2b73fdbf696def23ad7dba7f0393dbff28b2be755ec",
    "33f8587c3102cb25fa0b6cfe1b7ef4ab6e307cb7f5eb4009cdb5a59d78bf9bdf",
)
PATCHES = [HERE / p for p in ("r03-r04.patch", "r05-after-r04.patch", "r03-r05.patch")]
CHECKS = HERE / "checks"


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def manifest():
    members = set()
    for line in (HERE / "packet.sha256").read_text().splitlines():
        expected, rel = line.split("  ", 1)
        path = (ROOT / rel).resolve(strict=True)
        assert path.is_relative_to(ROOT) and path.is_file() and path not in members, rel
        assert digest(path) == expected, rel
        members.add(path)
    prior = ROOT / "review-r/packet.sha256"
    old = {ROOT / s.split("  ", 1)[1] for s in prior.read_text().splitlines()} | {prior}
    assert len(old) == 271 and old <= members
    assert set(FILES + tuple(PATCHES)) | {HERE / "verify_packet.py", HERE / "index.html",
        HERE / "goldfish_review_report.md", HERE / "changes.csv", HERE / "README.md",
        CHECKS / "README.md"} <= members
    assert {CHECKS / f"{prefix}{item}.{ext}" for prefix, ext in (("check_", "py"), ("", "json"))
            for item in ("containment", "deadlines", "pair", "scope", "release")} <= members
    assert {LIVE, ARCHIVE} <= members and len(members - old) == 23
    assert digest(ARCHIVE) == "90a8afbdc00007c0d225f7fda9f87fec44108bf9a3d55d9c122449b4cede308e"
    assert LIVE.read_bytes() == FULL.read_bytes()
    with ZipFile(ARCHIVE) as frozen:
        assert frozen.testzip() is None and len(frozen.namelist()) == 293
        assert frozen.read(TARGET.as_posix()) == SOURCE.read_bytes()
        for path in [FIRST, FULL, *PATCHES]:
            assert frozen.read(path.relative_to(ROOT).as_posix()) == path.read_bytes()
        # Keep the full original evidence, design snapshots and reviewer inputs together.
        for member in frozen.namelist():
            if member.startswith("review-r345/checks/") and member.endswith((".py", ".json")):
                assert frozen.read(member) == (ROOT/member).read_bytes()
        for item in ("review-fresh/traceability.csv", "review-fresh/inputs.sha256", "review-r/design/"+NAME):
            assert frozen.read(item) == (ROOT/item).read_bytes()
    assert tuple(map(digest, FILES)) == HASHES and SOURCE.read_bytes() == (ROOT / "review-r/design" / NAME).read_bytes()
    assert [len(p.read_text().splitlines()) for p in FILES] == [383, 398, 419]
    subprocess.run([sys.executable, "-B", "review-r/verify_packet.py"], cwd=ROOT,
                   check=True, stdout=subprocess.PIPE)
    print(f"Checked {len(members)} file digests and the approved R01/R02 packet.")


def rebuild(edits, expected, report):
    lines = SOURCE.read_text().splitlines()
    out, pos = [], 0
    for e in sorted(edits, key=lambda v: v["start"]):
        low, high = e["start"], e["end"]
        assert pos < low <= high <= len(lines)
        assert e["old"] == "\n".join(lines[low-1:high])
        out.extend(lines[pos:low-1])
        begin = len(out)+1
        out.extend(e["change"].splitlines())
        pos = high
        if expected == FULL:
            assert (begin, len(out)) == (e["new_start"], e["new_end"])
        fragment = report.split("\n### "+e["code"]+"\n", 1)[1].split("\n~~~markdown", 1)[0]
        anchor = "#L" + str(begin) + (f"-L{len(out)}" if len(out) != begin else "")
        assert expected.relative_to(HERE).as_posix()+anchor+")" in fragment
    out.extend(lines[pos:])
    assert ("\n".join(out)+"\n").encode() == expected.read_bytes()


def review():
    screen = (HERE / "index.html").read_text()
    data = json.loads(screen.split('<script id="records" type="application/json">', 1)[1].split("</script>", 1)[0])
    edits = data["edits"]
    report = (HERE / "goldfish_review_report.md").read_text()
    blocks = re.findall(r"^~~~markdown\n(.*?)\n~~~$", report, re.M | re.S)
    assert report.startswith("Status: resolved\n") and data["name"] == NAME
    assert "Awaiting author decision" not in report and "R03–R05 resolved" in screen
    assert "Before · 383 lines" in screen and "Applied · 419 lines" in screen
    assert "target(\"../review-evidence/after-r02/\"+name,e.start,e.end)" in screen
    assert "target(\"../review-evidence/after-r05/\"+name,e.new_start,e.new_end)" in screen
    with ZipFile(ARCHIVE) as frozen:
        original = frozen.read("review-r345/goldfish_review_report.md").decode()
        assert "Awaiting author decision" in original
        assert blocks == re.findall(r"^~~~markdown\n(.*?)\n~~~$", original, re.M | re.S)
        oldscreen = frozen.read("review-r345/index.html").decode()
        olddata = json.loads(oldscreen.split('<script id="records" type="application/json">',1)[1].split("</script>",1)[0])
        assert edits == olddata["edits"] and data["issues"] == olddata["issues"]
        oldrows = list(csv.reader(frozen.read("review-r345/changes.csv").decode().splitlines()))
        newrows = list(csv.reader((HERE/"changes.csv").read_text().splitlines()))
        assert oldrows[1:] == newrows[1:]
    assert [e["code"] for e in edits] == ["E"+str(i) for i in range(88, 118)]
    assert [e["action"] for e in edits] == ["R03"]*9+["R04"]*6+["R05"]*15
    assert len(blocks) == 30 and all(digest(f) in report for f in (*FILES, *PATCHES))
    matrix = list(csv.DictReader((ROOT / "review-fresh/traceability.csv").read_text().splitlines()))
    subset = {r["Finding"]:r for r in matrix if r["Action"] in {"R03", "R04", "R05"}}
    assert len([r for r in matrix if int(r["Action"][1:]) >= 6]) == 26
    consolidated = (ROOT / "review-fresh/consolidated_review_report.md").read_text()
    status = re.findall(r"^\| \[(R\d\d)\]\(#r.*? \| (Resolved|Open) \|$", consolidated, re.M)
    assert status == [(f"R{n:02}", "Resolved" if n <= 13 else "Open") for n in range(1,15)]
    assert Counter(dict(status)[r["Action"]] for r in matrix) == {"Resolved":39,"Open":2}
    index = (ROOT / "review-fresh/index.html").read_text()
    assert 'const resolved=new Set(["R01","R02","R03","R04","R05","R06","R07","R08","R09","R10","R11","R12","R13"]);' in index
    assert "Open 1" in index and "Resolved 13" in index and "<b>39</b>resolved" in index
    assert len(subset) == len(data["issues"]) == 5
    assert set(subset) == {f["id"] for f in data["issues"]} == {"C03","D01","D02","C01","F05"}
    assert Counter(r["Action"] for r in subset.values()) == {"R03":3,"R04":1,"R05":1}
    assert re.findall(r" - Severity: (\w+)$", report, re.M) == ["Major"]*4+["Nit"]
    assert report.count("* ***AI Suggestion:*** PROPOSE FIX") == 5
    for item in data["issues"]:
        fid = item["id"]
        raw = subset[fid]
        for a, b in (("action","Action"),("reviewer","Reviewer"),("observation","Observation"),("severity","Reviewer severity")):
            assert item[a] == raw[b]
        part = report.split("### "+fid+" · "+raw["Action"]+" · ", 1)[1].split("\n##", 1)[0]
        assert raw["Observation"] in part and "PROPOSE FIX" in part
        assert item["source"].startswith("../review-fresh/"+raw["Stage report"]+"#L")
        src = (ROOT / "review-fresh" / raw["Stage report"]).read_text().splitlines()
        n = int(item["source"].split("#L")[1])-1
        if fid.startswith("C"):
            assert src[n].startswith("**Major — Lines "+raw["Design lines"]+". ")
            title, rationale = src[n].split(". ", 1)[1].rstrip("*"), src[n+2]
        else:
            assert src[n].startswith("### "+fid+" · "+item["severity"]+" · ")
            title = src[n].split(" · ", 2)[2]
            rationale = re.split(r"^##+ ", "\n".join(src[n+1:]), 1, re.M)[0].strip()
        quoted = "\n".join(v[3:].removeprefix(" ") for v in part.splitlines() if v.startswith("  >"))
        assert quoted == rationale and title in part, fid
        expected = [e["code"] for e in edits if fid in e["ids"]]
        assert expected == item["edits"] == re.findall(r"\[(E\d+)\]\(#e\d+\)", part)
        assert expected and all(e["action"] == item["action"] for e in edits if fid in e["ids"])
    with (HERE / "changes.csv").open(newline="") as stream:
        rows = list(csv.DictReader(stream))
    for e, r, text in zip(edits, rows, blocks, strict=True):
        assert (e["code"], e["action"], e["title"], e["ids"]) == (
            r["Edit"], r["Action"], r["Change"], r["Findings"].split())
        assert e["ids"] and set(e["ids"]) <= set(subset)
        assert text == e["change"] and text != e["old"]
        assert report.count("\n### "+e["code"]+"\n") == 1
        intro = report.split("\n### "+e["code"]+"\n",1)[1].split("\n~~~markdown",1)[0]
        anchor = "#L"+str(e["start"]) + ("-L"+str(e["end"]) if e["start"] != e["end"] else "")
        assert "../review-evidence/after-r02/"+NAME+anchor+")" in intro
        for prefix, label in (("", "Before"), ("new_", "Applied")):
            assert e[prefix+"start"] == int(r[label+" first"])
            assert e[prefix+"end"] == int(r[label+" last"])
    assert sum(e["end"] - e["start"] + 1 for e in edits) == 37
    assert sum(e["new_end"] - e["new_start"] + 1 for e in edits) == 73
    assert report.count("* ***Accepted Edit:***") == 5
    rebuild(edits[:15], FIRST, report)
    rebuild(edits, FULL, report)
    print("Matched five original findings and rationales, 30 edits, the CSV and the offline viewer.")
    print("Reconstructed 398 and 419 lines from the 383-line source. All 346 untouched lines match.")


def patch():
    for path in PATCHES:
        assert [s for s in path.read_text().splitlines() if s.startswith(("--- ","+++ "))] == [
            "--- a/"+TARGET.as_posix(), "+++ b/"+TARGET.as_posix()]
    with TemporaryDirectory() as d:
        sample = Path(d) / TARGET
        sample.parent.mkdir(parents=True)
        sample.write_bytes(SOURCE.read_bytes())
        for index, reverse, expected in ((0,False,FIRST),(1,False,FULL),(2,True,SOURCE),
                                         (2,False,FULL),(1,True,FIRST),(0,True,SOURCE)):
            cmd = ["git","apply","--no-index","--whitespace=error-all"]
            if reverse:
                cmd.append("--reverse")
            path = str(PATCHES[index])
            subprocess.run(cmd+["--check",path], cwd=d, check=True)
            subprocess.run(cmd+[path], cwd=d, check=True)
            assert sample.read_bytes() == expected.read_bytes()
    assert tuple(map(digest, FILES)) == HASHES and digest(LIVE) == HASHES[2]
    print("Applied and reversed both staged patches and the equivalent combined patch in a temporary directory.")


def evidence():
    def result(key):
        return json.loads((CHECKS / (key+".json")).read_text())

    stop, times, pair, follow, release = map(result, ["containment","deadlines","pair","scope","release"])
    assert {sample["companion"] for sample in (stop,times,pair,follow,release)} == {
        "59cfe3d28e6617b29f430b1313b3630339c75d629d8a666a1defe47812fbb454"}
    assert stop["clean_revision_unchanged"] and stop["wrong_id_stop"] == "rejected"
    assert stop["external_change_raw_recall"] == stop["raw_recall_after_failed_stop"] == "ready"
    assert stop["paused_dispatches"] == stop["model_calls"] == 0
    assert stop["correct_stop"] == "suspended" and stop["invalid_confirmations_refused"] == 9
    assert stop["unresolved_restart"] == "closed" and stop["unrelated_after_revalidation"]
    assert not any(stop[k] for k in ["rollback_reopened","changed_or_unavailable_released","old_ticket_released"])
    assert stop["same_stop_retry"] == "original cutoff" and stop["changed_reason_retry"] == "rejected"
    assert stop["changed_probe_comparison"] == "different_check"
    assert stop["post_confirmation_successor"] == ["pending_review","ready","explicitly re-admitted"]
    assert times["identical_retry_preserved_id_and_dates"] and times["eligible_rewording_retained_both_deadlines"]
    assert times["original_window_required"] and times["missing_first_record"] == "unverified"
    assert times["synthetic_clock"] == ["within_original_window","review_due","review_due","expired"]
    examples = [(31,[30,90],[60,90],False,"review_due"),(4,[1,2],[30,90],True,"expired")]
    for row, expected in zip(times["negative_controls"], examples, strict=True):
        assert tuple(row[k] for k in ("age_days","initial","requested","pruned","policy_refusal")) == expected
        assert row["proof_unchanged"] and row["actual_after_policy_bypass_and_approval"] == "ready"
        assert row["same_id_retry_after_stop"] == "suspended"
        assert row["old_successor_after_stop"] == "rejected" and row["fresh_measurement_after_review"] == "ready"
    print("Checked containment, retry, cutoff, pruning and both expired or overdue successor controls.")

    sample = pair["teaching"]
    assert sample["base"] == follow["base"] == ["3ad0746213952b8d98fb5f0e093b47f9cb843025",
                                              "e17ed7295ea9b7eb60be4dcf2ab58bfc8e836527"]
    assert sample["edit"][0] != follow["edit"][0]
    assert sample["edit"][1] == follow["edit"][1] == "2dc85b97212d4c833061f641ae771c80642755ce"
    assert pair["host"] == follow["host"] == "aa2de23cd864334f21992e3c3800eb288ee7d34a"
    assert pair["model"] == follow["model"] == "6a1a2eb6d15622bf3c96857206351ba97e1af16c30d7a74ee38970e434e9407e"
    probe = subprocess.run([sys.executable,"-B","-c",
        "import sys;sys.path.insert(0,'review-r345/checks');import check_pair;print(check_pair.probe())"],
        check=True, text=True, cwd=ROOT, capture_output=True).stdout.strip()
    assert sample["probe"] == follow["probe"] == probe
    assert sample["stages"] == ["baseline","edit","restoration","approval"]
    assert sample["menu"] == ["implicit","explicit","decoy"]
    assert sample["outcomes"] == [[[True,i!=1,True]]*2 for i in range(4)]
    b,e,r,a = sample["binary_sha256"]
    assert b == r == a and e != b
    assert sample["filing_E_on_B"] == "rejected" and sample["edit_filed_at_E"] == "pending_review"
    assert sample["new_base_head"] == ["pending_review","ready"] and sample["both_sources_verified"]
    assert sample["conditions"] == ["team","solo"] and sample["same_exposed_facts"] and follow["shared_facts"]
    assert sample["context_bytes"] == {"team":2194,"solo":2194} and sample["observed_failure"] == "explicit"
    assert not sample["controlled_explanation"] and not sample["case_scored"]
    assert pair["synthetic_pair_limits"] == [[6000,"ready",6000],[6001,"over_budget",0]]
    assert pair["paired_token_limit"] == [[2047,1,True],[2048,1,False]]
    assert pair["synthetic_source_deadline"] == dict(no_selected_pair="preparation rejected",
        before="ready",after="contrast_unavailable",used_bytes=0,other_key="ready",model_calls=0)
    assert pair["after_suspension"] == dict(bytes=0,model_calls=0)
    assert release["raw_replacement"] == "ready without contrast" and release["same_original_facts"]
    for key, status, reads, sent in [
            ("baseline","selected",3,1), ("wrong_earlier_id","withheld",1,0),
            ("changed_shared_facts","withheld",1,0), ("replacement_before_dispatch","withheld",2,0),
            ("replacement_between_turns","withheld",1,0), ("replacement_after_dispatch","suppressed",3,1),
            ("no_record","no_record_control",0,0)]:
        v = release[key]
        assert (v["status"],v["reads"],v["simulated_receipts"]) == (status,reads,sent)
        assert v["exposed_fact_bytes"] == 276*sent and v["release"] == (status=="selected")
        assert v["test"] == ("fixture" if v["release"] else None)
    assert release["model_calls"] == 0
    print("Checked the saved pair summaries, byte and token limits, and simulated release decisions.")

    def recalculate(item, expected):
        rows = item["rows"]
        assert [r["rotation"] for r in rows] == list(range(3))
        for row in rows:
            assert row["expected"] == expected and row["correct"] is (row["selected"] == expected)
            assert 0 < row["input_tokens"] < 2048
        value = sum(v["correct"] for v in rows)
        assert item["correct"] == value
        return value

    first = pair["reader_checks"]
    assert [(r["view"],r["question"]) for r in first] == [
        ("paired","earlier"), ("current_only_control","earlier"), ("paired","current"), ("paired","reason")]
    assert [recalculate(v,k) for v,k in zip(first, ["explicit","D","D","D"], strict=True)] == [3,0,0,3]
    assert {r["selected"] for r in first[2]["rows"]} == {"explicit"}
    assert {r["selected"] for r in first[1]["rows"]} == set(sample["menu"])
    for index, block in enumerate(first):
        assert all(r["evidence_bytes"] == (492 if index == 1 else 860) for r in block["rows"])
    rows = follow["diagnostics"]
    axes = [(layout,kind,period) for layout in ("current_then_earlier","earlier_then_current","requested_period_only")
            for kind in ("failed_check","explicit_outcome") for period in ("earlier","current")]
    assert [(v["layout"],v["kind"],v["period"]) for v in rows] == axes
    answers = ["explicit","D","failed twice","passed twice"]*3
    counts = [recalculate(v,k) for v,k in zip(rows,answers,strict=True)]
    assert counts == [3,0,2,0,3,0,1,0,3,0,2,1]
    assert pair["local_diagnostic_calls"] == sum(len(v["rows"]) for v in first) == 12
    assert follow["diagnostic_calls"] == sum(len(v["rows"]) for v in rows) == 36
    assert follow["direct_calls"] == follow["scored_proposals"] == pair["future_proposals"] == 0
    assert follow["quoted_cause"] is None
    notes = (CHECKS/"README.md").read_text()
    assert [v["period"] for v in follow["direct_quotes"]] == ["current","past"]
    for v, statement in zip(follow["direct_quotes"],["explicit passed.","explicit failed."], strict=True):
        assert v["matched_revision"] and statement in v["quote"] and "\n> "+v["quote"]+"\n" in notes
    assert [int(x) for x in re.findall(r'<td class="v\d">(\d)/3</td>',(HERE/"index.html").read_text())] == counts
    print("Recomputed all 12 initial and 36 exploratory answer scores. Two attributed quotes, no scored proposal.")
    print("Offline check complete. The recorded runs used separate binaries, worktrees and a local model.")


if __name__ == "__main__":
    manifest()
    review()
    patch()
    evidence()
    assert LIVE.read_bytes() == FULL.read_bytes()
    print("Verified the preserved 419-line design through R05.")
