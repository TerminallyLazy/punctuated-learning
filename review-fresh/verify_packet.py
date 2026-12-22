"""Verify this review snapshot offline. Write only to a new temporary directory."""
import csv
import hashlib
import json
import re
import shutil
import subprocess
import sys
import tempfile
from collections import Counter
from pathlib import Path
from urllib.parse import unquote, urlsplit

if not __debug__:
    raise RuntimeError("Run without -O so all assertions are active.")

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
NAME = "2026-12-21-tree-ring-repository-lessons-design.md"
SOURCE = Path("review-evidence/after-major") / NAME
APPLIED = Path("docs/designs") / NAME  # Historical patch target in the temporary directory.
PRESERVED = ROOT / "review-evidence/after-minor" / NAME
PROPOSAL = HERE / "design" / NAME
PATCH = ROOT / "review-minor/tree-ring-minor.patch"


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def verify_manifest(path):
    covered = set()
    for record in path.read_text(encoding="utf-8").splitlines():
        expected, name = record.split("  ", 1)
        member = (ROOT / name).resolve(strict=True)
        assert member.is_relative_to(ROOT) and member not in covered, name
        assert member.is_file() and digest(member) == expected, name
        covered.add(member)
    return covered


def check_sources():
    covered = verify_manifest(HERE / "packet.sha256")
    baseline = verify_manifest(ROOT / "review-major/resolved-inputs.sha256")
    assigned = verify_manifest(HERE / "inputs.sha256")
    assert baseline <= covered and assigned <= covered
    context = (HERE / "context.txt").read_text().splitlines()
    assert len(set(context)) == len(context) == 75
    assert assigned == {ROOT / Path(p).relative_to("/workspace") for p in context} | {PROPOSAL}
    assert PRESERVED in covered and PRESERVED.read_bytes() == PROPOSAL.read_bytes()
    assert digest(PROPOSAL) == "2367ae3de252d7ad7ed27515083126ebd982d4ce93ef46009f3c4c2a63e9424a"
    assert digest(ROOT / SOURCE) == "90a97767c784eee02a22a21fc98074d7a01d5e574f591b697fed64e8c4bf9dfe"
    assert digest(PATCH) == "ce27dafd9eb5e80efb46125f862db71a178f13cc7d3f111e40e85402add52aa8"
    print(f"Verified {len(covered)} packet files, the A14 snapshot and all assigned inputs.")
    return covered


def check_matrix(covered):
    doc = PROPOSAL.read_text(encoding="utf-8").splitlines()
    assert len(doc) == 362 and doc[161] == "## Detailed Implementation Plan"
    page = (HERE / "index.html").read_text(encoding="utf-8")
    data = json.loads(re.search(r'<script type="application/json" id="records">(.*?)</script>', page, re.S)[1])
    assert data["lines"] == doc
    edits = data["edits"]
    assert len(edits) == 4 and Counter(e["a"] for e in edits) == {"A13": 2, "A14": 2}
    original = (ROOT / SOURCE).read_text(encoding="utf-8").splitlines()
    assert len(original) == 360
    for e in edits:
        assert "\n".join(original[e["l"]-1:e["r"]]) == e["old"]
        assert "\n".join(doc[e["first"]-1:e["last"]]) == e["change"]
    with (HERE / "traceability.csv").open(encoding="utf-8",newline="") as stream:
        entries = list(csv.DictReader(stream))
    assert len(entries) == len({r["Finding"] for r in entries}) == 41
    assert Counter(r["Reviewer severity"] for r in entries) == {"Blocker":3, "Major":23, "Nit":15}
    assert Counter(int(r["Stage"]) for r in entries) == {5:5, 6:5, 7:11, 8:3, 9:17}
    actions = {a["id"]: a for a in data["actions"]}
    assert len(actions) == len(data["actions"]) == 14
    assert Counter(a["level"] for a in actions.values()) == {"Blocker":2, "Major":11, "Nit":1}
    report = (HERE / "consolidated_review_report.md").read_text(encoding="utf-8")
    for row,f in zip(entries,data["findings"],strict=True):
        fid = row["Finding"]
        assert fid == f["fid"] and f["level"] == row["Reviewer severity"]
        assert int(row["Stage"]) == f["stage"] and row["Reviewer"] == f["reviewer"]
        assert f["obs"] == row["Observation"] and f["lines"] == row["Design lines"]
        assert row["Stage report"] == f["report"] and row["Action"] == f["aid"]
        action = actions[f["aid"]]
        assert fid in action["refs"] and action["level"] == row["Action severity"]
        assert row["Recommended action"] == action["title"] and row["Scope"] == action["area"]
        source = (HERE / f["report"]).read_text(encoding="utf-8").splitlines()[f["reportLine"]-1]
        if fid[0] == "C":
            assert source.startswith("**"+f["level"]+" — Lines "+f["lines"]+".")
        else:
            assert source.startswith("### "+fid+" · "+f["level"]+" ·")
        assert all(1 <= lo <= hi <= 362 for lo,hi in f["ranges"])
        item = next(line for line in report.splitlines() if line.startswith("| ["+fid+"]("))
        assert f["obs"] in item and "["+f["aid"]+"](#"+action["anchor"]+")" in item
    refs = re.findall(r'href="([^"]+)"',page)
    refs += [a["href"] for a in actions.values()]
    refs += [f["report"] for f in data["findings"]]
    for ref in refs:
        u = urlsplit(ref)
        assert not u.scheme and not u.netloc
        if u.path:
            assert (HERE / unquote(u.path)).resolve() in covered, ref
    print("Matched all 41 findings, 14 actions, 362 source lines and four edits to the offline viewer.")


def check_patch():
    with tempfile.TemporaryDirectory() as temp:
        path = Path(temp) / APPLIED
        path.parent.mkdir(parents=True)
        shutil.copyfile(ROOT / SOURCE,path)
        cmd = ["git","apply","--no-index","--whitespace=error-all"]
        subprocess.run([*cmd, str(PATCH)], cwd=temp, check=True)
        assert path.read_bytes() == PROPOSAL.read_bytes()
        subprocess.run([*cmd, "--reverse", str(PATCH)], cwd=temp, check=True)
        assert path.read_bytes() == (ROOT / SOURCE).read_bytes()
    print("Reproduced the candidate exactly and reversed the patch in a temporary directory.")


if __name__ == "__main__":
    check_matrix(check_sources())
    check_patch()
    for script,result in [
        ("review-fresh/checks/check_protocol.py", "review-fresh/checks/protocol.json"),
        ("review-major/checks/check_scoring.py", "review-major/checks/scoring.json"),
    ]:
        run = subprocess.run([sys.executable,"-B",script],cwd=ROOT,capture_output=True,check=True)
        assert json.loads(run.stdout) == json.loads((ROOT / result).read_bytes())
    print("Reproduced the offline protocol checks and archived scoring results.")
