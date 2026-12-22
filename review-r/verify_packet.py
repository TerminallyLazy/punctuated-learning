"""Offline verification of the accepted R01/R02 design. Only the disposable copy receives the patch."""
from collections import Counter
from hashlib import sha256
from pathlib import Path
import csv
import json
import re
import subprocess
import sys
import tempfile
from zipfile import ZipFile

if not __debug__:
    raise RuntimeError("Keep assertions enabled. Run python3 -B review-r/verify_packet.py")

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
NAME = "2026-12-21-tree-ring-repository-lessons-design.md"
TARGET = Path("docs/designs") / NAME
BEFORE = "2367ae3de252d7ad7ed27515083126ebd982d4ce93ef46009f3c4c2a63e9424a"
AFTER = "f9dfe244e2272cae3a4f53f6b7fc495178241b397922bc9052b26894f06087f1"
PATCH = HERE / "tree-ring-r01-r02.patch"
PREVIOUS = ROOT / "review-evidence/after-minor" / NAME
APPROVED = ROOT / "review-evidence/after-r02" / NAME
ARCHIVE = ROOT / "tree-ring-r01-r02-review.zip"
ACCEPTED = HERE / "design" / NAME
CHECKS = HERE / "checks"


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def run(script):
    return subprocess.run([sys.executable, "-B", str(script)], cwd=ROOT,
                          capture_output=True, text=True, check=True).stdout


def verify_manifest():
    members = set()
    for row in (HERE / "packet.sha256").read_text().splitlines():
        expected, file = row.split("  ", 1)
        path = (ROOT / file).resolve(strict=True)
        assert path.is_relative_to(ROOT) and path not in members and path.is_file(), file
        assert digest(path) == expected, file
        members.add(path)
    assert {PREVIOUS, APPROVED, ACCEPTED, PATCH, ARCHIVE, HERE / "verify_packet.py", ROOT / "review-fresh/packet.sha256"} <= members
    assert digest(PREVIOUS) == BEFORE and digest(ACCEPTED) == digest(APPROVED) == AFTER
    assert digest(ARCHIVE) == "f0fe533c1d269e7eca4985059db76849b5b48af4661d2e4723cb2c1e3b2fe794"
    with ZipFile(ARCHIVE) as original:
        assert original.testzip() is None
        assert original.read(TARGET.as_posix()) == PREVIOUS.read_bytes()
        assert original.read("review-r/design/"+NAME) == APPROVED.read_bytes()
        assert original.read("review-r/"+PATCH.name) == PATCH.read_bytes()
        for entry in original.namelist():
            if entry.startswith("review-r/checks/") and entry.endswith((".py",".json")):
                assert original.read(entry) == (ROOT/entry).read_bytes()
    assert (HERE/"goldfish_review_report.md").read_text().startswith("Status: resolved\n")
    assert (ROOT / "review-fresh/design" / NAME).read_bytes() == PREVIOUS.read_bytes()
    assert (ROOT / "review-minor/goldfish_review_report.md").read_text().startswith("Status: resolved\n")
    print(f"Verified {len(members)} files against the packet manifest.")
    print(run(ROOT / "review-fresh/verify_packet.py").rstrip())


def verify_edits():
    report = (HERE / "goldfish_review_report.md").read_text()
    source = PREVIOUS.read_text()
    applied = APPROVED.read_text()
    for path in (PREVIOUS, APPROVED, PATCH):
        assert digest(path) in report
    assert len(source.splitlines()) == 362 and len(applied.splitlines()) == 383
    assert re.findall("^#+ .+",source,re.M) == re.findall("^#+ .+",applied,re.M)
    assert source.endswith("\n") and applied.endswith("\n")
    listing = (HERE / "index.html").read_text()
    assert "R01 and R02 resolved" in listing and "Author decision pending" not in listing
    assert "Before · 362 lines" in listing and "Applied · 383 lines" in listing
    data = json.loads(listing.split('<script id="records" type="application/json">')[1].split('</script>')[0])
    assert data["name"] == NAME and set(data["actions"]) == {"R01","R02"}
    changes = data["edits"]
    rows = list(csv.DictReader((HERE / "changes.csv").read_text().splitlines()))
    assert [i["code"] for i in changes] == ["E"+str(k) for k in range(73,88)]
    assert Counter(r["Action"] for r in rows) == {"R01":9, "R02":6}
    exact = re.findall(r"^~~~markdown\n(.*?)\n~~~$", report, re.M | re.S)
    assert len(exact) == len(rows) == len(changes) == 15
    ref = list(csv.DictReader((ROOT / "review-fresh/traceability.csv").open()))
    subset = {r["Finding"]:r for r in ref if r["Action"] in data["actions"]}
    assert len(ref) == 41 and len(subset) == 10 and len(data["issues"]) == 10
    assert Counter(r["Action"] for r in subset.values()) == {"R01":5,"R02":5}
    assert len(re.findall(r"^\* \*\*\*AI Suggestion:\*\*\* PROPOSE FIX$",report,re.M))==10
    assert re.findall(r" - Severity: (\w+)$",report,re.M)==["Blocker"]*3+["Major"]*4+["Nit"]*3
    assert set(subset) == {i["id"] for i in data["issues"]}
    for issue in data["issues"]:
        fid = issue["id"]
        item = subset[fid]
        assert issue["observation"] == item["Observation"] and issue["action"] == item["Action"]
        assert issue["reviewer"] == item["Reviewer"] and issue["severity"] == item["Reviewer severity"]
        excerpt = report.split("### "+fid+" · "+item["Action"]+" · ",1)[1].split("\n##",1)[0]
        assert item["Observation"] in excerpt and "PROPOSE FIX" in excerpt
        stage = (ROOT / "review-fresh" / item["Stage report"]).read_text()
        raw = stage.split("### "+fid+" · ",1)[1].split("\n### ",1)[0].split("\n## ",1)[0]
        heading, text = raw.split("\n",1)
        assert heading.split(" · ",1)[0] == item["Reviewer severity"]
        assert heading.split(" · ",1)[1] in excerpt
        quoted = "\n".join(v[3:].lstrip(" ") for v in excerpt.splitlines() if v.startswith("  >"))
        assert quoted == text.strip().replace("](design/","](../review-fresh/design/"), fid
        expected = [e["code"] for e in changes if fid in e["ids"]]
        assert issue["edits"] == expected == re.findall(r"\[(E\d+)\]\(#e\d+\)",excerpt)
        assert expected and all(e["action"]==item["Action"] for e in changes if fid in e["ids"])
    with ZipFile(ARCHIVE) as archive:
        original = archive.read("review-r/goldfish_review_report.md").decode()
        assert exact == re.findall(r"^~~~markdown\n(.*?)\n~~~$",original,re.M|re.S)
        oldrows = list(csv.reader(archive.read("review-r/changes.csv").decode().splitlines()))
        newrows = list(csv.reader((HERE / "changes.csv").read_text().splitlines()))
        assert oldrows[1:] == newrows[1:]
    for v,r,text in zip(changes,rows,exact,strict=True):
        assert (v["code"],v["action"],v["title"],v["ids"]) == (
            r["Edit"],r["Action"],r["Change"],r["Findings"].split())
        assert v["ids"] and set(v["ids"]) <= set(subset)
        for low,high,kind,label,content in [
            ("start","end","old","Before",source),("new_start","new_end","change","Applied",applied)
        ]:
            assert v[low] == int(r[label+" first"]) and v[high] == int(r[label+" last"])
            assert "\n".join(content.splitlines()[v[low]-1:v[high]]) == v[kind]
        assert v["change"]==text and v["change"]!=v["old"]
        assert report.count("\n### "+v["code"]+"\n") == 1
    constructed=[]
    position=0
    for v in sorted(changes,key=lambda x:x["start"]):
        assert v["start"] > position
        constructed.extend(source.splitlines()[position:v["start"]-1])
        assert len(constructed)+1 == v["new_start"]
        constructed.extend(v["change"].splitlines())
        position=v["end"]
    constructed.extend(source.splitlines()[position:])
    assert "\n".join(constructed)+"\n" == applied
    assert sum(v["end"]-v["start"]+1 for v in changes)==19
    print("Matched ten findings, original rationales, 15 replacement blocks, the CSV and offline viewer.")
    print("Rebuilt all 383 approved lines from the 362-line input and the 15 accepted replacements.")


def verify_patch():
    assert [line for line in PATCH.read_text().splitlines() if line.startswith(("--- ","+++ "))] == [
        "--- a/"+TARGET.as_posix(), "+++ b/"+TARGET.as_posix()]
    with tempfile.TemporaryDirectory() as d:
        copy = Path(d)/TARGET
        copy.parent.mkdir(parents=True)
        copy.write_bytes(PREVIOUS.read_bytes())
        for args, expected in [(["--check"], BEFORE),([], AFTER),(["--reverse"], BEFORE)]:
            subprocess.run(["git","apply","--no-index","--whitespace=error-all",*args,str(PATCH)],
                           check=True,cwd=d)
            assert digest(copy)==expected
    assert digest(PREVIOUS)==BEFORE and digest(APPROVED)==AFTER
    print("Checked, applied and reversed the patch in a temporary directory. Approved bytes unchanged.")


def verify_evidence():
    def result(name):
        return json.loads((CHECKS/(name+".json")).read_text())
    order = result("order")
    assert order == json.loads(run(CHECKS/"check_order.py"))
    assert order["valid_paths"] == ["teaching","candidate"] and order["callbacks_for_rejected_inputs"]==0
    assert len(set(order["rejected_before_callback"]))==22
    warm,cold = result("teaching"),result("teaching-cold")
    assert warm["edit"][0]!=cold["edit"][0]
    for sample in [warm,cold]:
        b,child = sample["base"],sample["edit"]
        assert b==sample["final"] and child[1]!=b[1]
        assert [v["stage"] for v in sample["observations"]]==["baseline","teaching_edit","restoration","approval"]
        assert sample["menu"]==["implicit","explicit","decoy"]
        for i,(m,identity) in enumerate(zip(sample["observations"],[b,child,b,b],strict=True)):
            assert [m["subject"],m["tree"]]==identity
            assert m["outcomes"]==[[True,i!=1,True]]*2
        assert sample["predictions"]==4 and sample["model_calls"]==sample["scored_proposals"]==0
        assert not sample["candidate_supplied"] and sample["registry_restored"]
        assert sample["child_manifest_after_restoration"]=="rejected" and sample["controls_bound_to_both_reports"]
        assert [d["condition"] for d in sample["drafts"]]==["team","solo"]
        assert all(d["ready"] and d["preceding_status"]=="pending_review" and d["receipt_verified"]
                   and d["basis"]=="unknown" and d["actual_probe_matches"] for d in sample["drafts"])
        sample["edit"][0]=sample["observations"][1]["subject"]="<new fixture commit>"
    assert cold==warm
    finder=result("finder")
    assert finder["distinct_homes"]==6 and finder["archive_probe"]!=finder["probe"]
    assert finder["verified_drafts"]==["team","solo"] and finder["temporary_definition_removed_on_success_and_error"]
    assert finder["signals"]==[dict(status="active_metadata_unchanged",startup="active_metadata_unchanged",
                                    link="exit_2_storage_refusal")]*2
    capture=result("capture")
    run_data, injected=capture["real"],capture["simulated"]
    assert run_data["scan"]=={"accepted":256,"rejected":257}
    assert run_data["history"]=={"accepted":512,"rejected":513}
    assert len(set(run_data["ordinary_checks"]))==8 and run_data["lookups_in_eight_checks"]==16
    assert run_data["total_context_bytes"]==0 and run_data["ready_zero_budget"]=="over_budget"
    assert run_data["stale_first_write"]=="rejected" and run_data["same_id_stop"]=="discarded before draft"
    assert run_data["withdrawal"]==run_data["missing_to_present"]=="discarded before draft"
    assert run_data["measured_after_confirmed_stop"] and run_data["suspended_predecessor_used"]
    assert run_data["successor_after_stop"]==["pending_review","ready"]
    assert injected["malformed_inputs"]==17 and injected["positions_per_input"]==injected["read_errors"]==2
    print("Re-ran both order paths and 22 refusals. Checked the saved writer, Finder and capture results.")
    print("Full executable rehearsals require the separate trusted environment described in checks/README.md.")


if __name__=="__main__":
    verify_manifest()
    verify_edits()
    verify_patch()
    verify_evidence()
