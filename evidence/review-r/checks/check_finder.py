"""Check the proposed Finder draft adapter against real, ordinary passing fixtures only."""
import argparse
from datetime import UTC, datetime
import json
from pathlib import Path
import subprocess
import tempfile

from check_teaching import (BASE, FAMILIES, Reader, boundary, clean, digest, git,
                            make_draft, sha256, tool_digest, validate)
from checks import Fixture, error_matches

KEY = boundary.FINDER


def probe_id():
    return digest({"harness":tool_digest(),"finder_adapter":sha256(Path(__file__))})


def one(binary, test):
    with tempfile.TemporaryDirectory() as td:
        f=Fixture(td,binary)
        f.init(".a0lite")
        f.ok("integrations","enable-plugin","--harness","a0lite")
        def start():
            return f.call("integrations","hook","--harness","a0lite","--input-json-stdin",
                          body={"chat":"0"*32,"event":{"type":"SessionStart"}})
        prior=start()
        assert prior.returncode==0 and json.loads(prior.stdout)["state"]=="active"
        path=f.root/"activation/receipts/a0lite/.DS_Store"
        if test=="link":
            path.symlink_to(f.tmp)
            assert path.is_symlink() and path.resolve()==f.tmp
            result=start()
            error_matches(result,"activation preflight storage unavailable")
            return "exit_2_storage_refusal"
        path.write_bytes(b"metadata")
        if test=="status":
            info=f.ok("integrations","status")["integrations"]
            (entry,)=[i for i in info if i["id"]=="a0lite"]
            assert entry["state"]=="active"
        elif test=="startup":
            active=start()
            assert active.returncode==0 and json.loads(active.stdout)["state"]=="active"
        else:
            raise ValueError(test)
        assert path.is_file() and not path.is_symlink() and path.read_bytes()==b"metadata"
        return "active_metadata_unchanged"


def check(source,cli,ledger,tmp):
    assert clean(source)==BASE
    assert sha256(cli)=="3235e96585f7fa94ddb6faef9d4212c3bb2da4000a866a30eeeb8739cb937a4f"
    assert sha256(ledger)=="59cfe3d28e6617b29f430b1313b3630339c75d629d8a666a1defe47812fbb454"
    repo=tmp/"source"
    subprocess.run(["git","clone","-q","--no-local","--no-checkout",source,repo],check=True)
    git(repo,"switch","--detach","-q",BASE)
    probe=probe_id()
    assert probe != boundary.fingerprint(KEY)
    menu=("status","startup","link")
    tests=[]
    for _ in range(2):
        signals={k:one(cli,k) for k in menu}
        tests.append({"passed":{k:True for k in menu},"signals":signals})
    assert tests[0]==tests[1] and probe==probe_id()
    report=dict(case=KEY, revision=BASE, host_revision=None, probe=probe,
                observed="all_passed",observed_at=datetime.now(UTC).isoformat(timespec="microseconds"),
                ok=True,binary=sha256(cli),tests=tests)
    results=[]
    for condition in FAMILIES:
        r=Reader(ledger,repo,tmp/("store-"+condition))
        assert r.run("init")["format"]==2
        path=tmp/condition
        assert KEY not in boundary.REGISTRY
        try:
            boundary.draft(r,report,path,"fixture",None)
        except RuntimeError as error:
            assert str(error)=="wrong observation"
        else:
            raise AssertionError("Archive must reject a different instrument")
        assert not path.exists()
        trial=make_draft(r,path,KEY,report,probe_id())
        assert KEY not in boundary.REGISTRY
        try:
            make_draft(r,path,KEY,report,probe_id())
        except FileExistsError:
            pass
        else:
            raise AssertionError("Draft writers may not overwrite an earlier run")
        assert KEY not in boundary.REGISTRY
        body=dict(trial, source="review-run/"+condition+"/report.json")
        ident=r.run("record","--proof",path/"proof.json",body=body)["id"]
        assert r.read(KEY)["status"]=="pending_review"
        r.approve(path,KEY,ident,"fixture")
        pkt=validate(r.read(KEY),KEY,repo,None)
        assert pkt["current"]["id"]==ident
        assert pkt["current"]["receipt"]==trial["receipt"]
        results.append(condition)
    assert clean(source)==clean(repo)==BASE
    return dict(scope="passing base and draft registration only",base=BASE,
                probe=probe,archive_probe=boundary.fingerprint(KEY),
                signals=[t["signals"] for t in tests],distinct_homes=6,
                archived_writer_guard="rejected new probe",verified_drafts=results,
                temporary_definition_removed_on_success_and_error=True)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    for name in ("repo","cli","binary"):
        p.add_argument("--"+name,required=True,type=Path)
    a=p.parse_args()
    with tempfile.TemporaryDirectory() as td:
        print(json.dumps(check(a.repo.resolve(),a.cli.resolve(),a.binary.resolve(),Path(td)),indent=2))
