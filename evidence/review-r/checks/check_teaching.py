"""Disposable R01 rehearsal on the known writer edit. No future case or model calls."""
import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
from datetime import UTC, datetime
from pathlib import Path

if not __debug__:
    raise RuntimeError("Run without -O")
os.umask(0o077)
ROOT = Path.cwd().resolve()
X = ROOT / "lessons/experiments"
sys.path.insert(0, str(X))
import boundary
import check_order
from capture import Reader, clean, digest, dump, git, sha256, write_trial
from coverage_trial import OLD, FAULT, MAIN
from recipient import validate

BASE = "3ad0746213952b8d98fb5f0e093b47f9cb843025"
KEY = boundary.WRITER
MENU = ["implicit", "explicit", "decoy"]
FAMILIES = ["team", "solo"]


def tool_digest():
    sources = [Path(__file__), Path(check_order.__file__)] + [
        X / name for name in ("boundary.py", "capture.py", "catalog.py", "selection_oracle.py",
                              "checks.py", "identity.py", "coverage_trial.py", "recipient.py")
    ]
    return digest({p.name: sha256(p) for p in sources})


def identity(repo):
    return [clean(repo), git(repo, "rev-parse", "HEAD^{tree}")]


def clone_and_edit(source, repo):
    assert clean(source) == BASE
    subprocess.run(["git", "clone", "-q", "--no-local", "--no-checkout", source, repo], check=True)
    git(repo, "switch", "--detach", "-q", BASE)
    base = identity(repo)
    target = repo / MAIN
    content = target.read_text()
    assert content.count(OLD) == 1
    target.write_text(content.replace(OLD, FAULT))
    git(repo, "add", "--", MAIN)
    git(repo, "-c", "user.name=Local review fixture", "-c", "user.email=fixture@example.invalid",
        "-c", "core.hooksPath=/dev/null", "-c", "commit.gpgsign=false", "commit", "-qm",
        "Isolate the archived writer example")
    edit = identity(repo)
    assert git(repo, "rev-parse", "HEAD^") == BASE
    assert git(repo, "show", "-s", "--format=%P", "HEAD") == BASE
    assert edit[1] != base[1]
    assert git(repo, "diff", "--name-only", BASE, "HEAD") == MAIN
    assert git(repo, "show", "HEAD:"+MAIN) == content.replace(OLD, FAULT).strip()
    git(repo, "switch", "--detach", "-q", BASE)
    assert identity(repo) == base
    return base, edit


def build(repo, cache):
    env = dict(os.environ, CARGO_TARGET_DIR=str(cache), CARGO_INCREMENTAL="0",
               CARGO_PROFILE_DEV_DEBUG="0", CARGO_BUILD_JOBS="3")
    # Force a local crate rebuild after each revision switch, even with a warm cache.
    for p in (repo/"crates").rglob("*.rs"):
        p.touch()
    subprocess.run(["cargo","build","--locked","--offline","-q","-p","tree-ring-memory-cli",
                    "--bin","tree-ring"],cwd=repo,env=env,check=True)
    return cache / "debug/tree-ring"


def measure(repo, cache, lab, name, subject, probe):
    assert identity(repo) == subject and probe == tool_digest()
    print("Checking", name, subject[0][:10], file=sys.stderr, flush=True)
    built = build(repo,cache)
    binary = lab / ("observed-"+name)
    shutil.copy2(built,binary)
    signature = sha256(binary)
    tests = []
    for repeat in (1,2):
        assert identity(repo) == subject and probe == tool_digest()
        started = datetime.now(UTC).isoformat(timespec="microseconds")
        result = boundary.once(KEY,repo,binary,None)
        assert sha256(binary)==signature and identity(repo)==subject and probe==tool_digest()
        assert set(result["passed"]) == set(MENU)
        assert all(type(x) is bool for x in result["passed"].values())
        tests.append(dict(repeat=repeat,start=started,end=datetime.now(UTC).isoformat(timespec="microseconds"),
                          signal=result["measurements"],passed=result["passed"]))
    assert tests[0]["passed"]==tests[1]["passed"]
    return dict(subject=name,commit=subject[0],tree=subject[1],binary=signature,
                check="trm."+KEY,probe=probe,tests=tests)


def make_draft(reader, path, key, report, expected_probe):
    # Match the public trial writer, keeping the temporary definition out of the archive.
    assert key not in boundary.REGISTRY and report["case"]==key
    assert report["probe"] == expected_probe and report["revision"]==clean(reader.repo)
    spec = boundary.SPECS[key]
    passed = report["tests"][0]["passed"]
    assert all(t["passed"]==passed for t in report["tests"])
    assert set(passed)==set(spec["conditions"])
    summary = "Both runs agreed. " + " ".join(
        text[0 if passed[test] else 1] for test,text in spec["conditions"].items()
    )
    boundary.REGISTRY[key] = dict(spec, before=summary, after=summary, why=None)
    try:
        trial = write_trial(reader,report,path,"fixture",None)
    finally:
        boundary.REGISTRY.pop(key)
    assert trial["basis"]=="unknown" and trial["why"] is None
    assert trial["receipt"]==sha256(path/"proof.json")
    proof=json.loads((path/"proof.json").read_text())
    assert proof["probe"]==report["probe"]==expected_probe
    assert proof["report"]==sha256(path/"report.json")
    return trial


def run(source, ledger, cache, lab):
    repo = lab/"local"
    base, edit = clone_and_edit(source, repo)
    probe = tool_digest()
    request = check_order.fixture(base,edit,probe,KEY)
    # Scripted rows deliberately agree. No inference or causal claim.
    expected = [[True,True,True],[True,False,True],[True,True,True]]
    for row in request["predictions"]:
        row["forecast"] = expected
    request["seal"]["predictions"]=check_order.rows_digest(request["predictions"])
    for k in ("plan","seal"):
        (lab/(k+".json")).write_bytes(check_order.encode(request[k]))
    (lab/"predictions.jsonl").write_bytes(b"".join(map(check_order.encode,request["predictions"])))
    assert sha256(lab/"plan.json")==request["seal"]["plan"]
    assert sha256(lab/"predictions.jsonl")==request["seal"]["predictions"]
    calls=[]
    check_order.check(request, calls.append)
    assert calls==["teaching"] and "candidate" not in request
    measures=[]
    for stage,subject in [("baseline",base),("teaching_edit",edit),("restoration",base),("approval",base)]:
        if stage in ("teaching_edit","restoration"):
            git(repo,"switch","--detach","-q",subject[0])
        measures.append(measure(repo,cache,lab,stage,subject,probe))
    vectors = [[m["tests"][0]["passed"][k] for k in MENU] for m in measures]
    assert vectors[:3]==expected and all(vectors[3])
    controls=lab/"controls.json"
    dump(controls,dict(inputs=request["seal"],measurements=measures,menu=MENU))
    fresh=measures[-1]
    report = dict(case=KEY, revision=BASE, host_revision=None, probe=probe,
                  observed="all_passed", observed_at=fresh["tests"][-1]["end"],
                  ok=True,binary=fresh["binary"],tests=fresh["tests"],controls=sha256(controls))
    lessons=[]
    for name in FAMILIES:
        folder=lab/name
        reader=Reader(ledger,repo,lab/("store-"+name))
        assert reader.run("init")["format"]==2
        assert reader.read(KEY)["status"]=="missing"
        try:
            reader.manifest(edit[0],[MAIN])
        except RuntimeError as error:
            assert "revision is outside this checkout history" in str(error)
        else:
            raise AssertionError("Restored base unexpectedly accepted the teaching child")
        trial=make_draft(reader,folder,KEY,report,tool_digest())
        assert KEY not in boundary.REGISTRY
        saved = json.loads((folder/"report.json").read_text())
        assert saved["controls"] == sha256(controls)
        assert saved["tests"] == measures[-1]["tests"]
        assert saved["observed_at"] == measures[-1]["tests"][-1]["end"]
        # Simulate a separate operator only after the draft exists. No live approval.
        filing=dict(trial,source="review-run/"+name+"/report.json")
        ident=reader.run("record","--proof",folder/"proof.json",body=filing)["id"]
        held=reader.read(KEY)
        assert held["status"]=="pending_review" and held["used_bytes"]==0
        reader.approve(folder,KEY,ident,"fixture")
        packet=validate(reader.read(KEY), KEY,repo,None)
        current=packet["current"]
        assert current["id"]==ident and current["receipt"]==trial["receipt"]
        assert current["basis"]=="unknown" and current["why"] is None
        assert current["revision"]==base[0] and current["outcome"]=="worked"
        lessons.append(dict(condition=name,ready=True,receipt_verified=True,basis=current["basis"],
                            preceding_status=held["status"],actual_probe_matches=True))
    assert clean(source)==clean(repo)==BASE and probe==tool_digest()
    return dict(kind="known writer replay with scripted rows and disposable approvals",
                key=KEY, probe=probe, base=base, edit=edit, final=identity(repo), menu=MENU,
                companion=sha256(ledger),predictions=4,candidate_supplied=False,
                model_calls=0,scored_proposals=0, registry_restored=True,
                child_manifest_after_restoration="rejected", controls_bound_to_both_reports=True,
                observations=[dict(stage=m["subject"],subject=m["commit"],tree=m["tree"],binary=m["binary"],
                                   outcomes=[[t["passed"][k] for k in MENU] for t in m["tests"]])
                              for m in measures],drafts=lessons)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--repo",required=True,type=Path)
    p.add_argument("--binary",required=True,type=Path)
    p.add_argument("--cache",type=Path,help="Private dedicated Cargo target outside all checkouts")
    a=p.parse_args()
    source=a.repo.resolve(strict=True)
    ledger=a.binary.resolve(strict=True)
    assert sha256(ledger)=="59cfe3d28e6617b29f430b1313b3630339c75d629d8a666a1defe47812fbb454"
    with tempfile.TemporaryDirectory() as d:
        lab=Path(d)
        cache=a.cache.resolve() if a.cache else lab/"target"
        assert not cache.is_relative_to(source)
        print(json.dumps(run(source,ledger,cache,lab),indent=2))
