"""Exercise a proposed ID-only capture loop around the pinned, unmodified checks."""
import argparse
from datetime import UTC, datetime, timedelta
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile

if not __debug__:
    raise RuntimeError("Run without -O")
os.umask(0o077)
root = Path.cwd()
sys.path.insert(0,str(root/"Tree-Ring-Memory/scripts/repository_lessons"))
from capture import Reader, REGISTRY, clean, dump, git, observe, sha256, write_trial

BASE = "3ad0746213952b8d98fb5f0e093b47f9cb843025"
HOST = "aa2de23cd864334f21992e3c3800eb288ee7d34a"
WITH_ID = {"withdrawn", "expired", "review_due", "pending_review", "suspended",
           "contrast_unavailable", "changed_inputs", "different_history","recheck_revision",
           "missing_host","changed_host","over_budget"}


def identity(row, key):
    if (type(row) is not dict or row.get("lesson") != key or
            type(row.get("used_bytes")) is not int or row["used_bytes"] != 0 or
            row.get("context") != "" or type(row.get("status")) is not str):
        raise ValueError("invalid lookup")
    status = row["status"]
    if status == "missing" and "id" not in row:
        return None, status
    if (status not in WITH_ID or type(row.get("id")) is not str or
            re.fullmatch("[a-f0-9]{64}",row["id"]) is None):
        raise ValueError("unusable head")
    return row["id"], status


def guarded(key, lookup, measure, draft):
    if lookup is None:
        return draft(measure(),None)
    before = identity(lookup(key), key)
    values = measure()
    after = identity(lookup(key), key)
    if after != before:
        raise ValueError("head or status changed")
    return draft(values,before[0])


def rejected(call, marker):
    try:
        call()
    except (RuntimeError, ValueError) as exc:
        assert marker in str(exc), str(exc)
    else:
        raise AssertionError("Expected rejection: "+marker)


def simulated():
    head = dict(lesson="finder",id="a"*64,status="over_budget",used_bytes=0,context="")
    invalid=[
        dict(head,lesson="wrong"), dict(head,used_bytes=False), dict(head,used_bytes="0"),
        dict(head,used_bytes=1),dict(head,context="unexpected"),dict(head,id="xyz"),
        dict(head,id="A"*64),dict(head,id=None),dict(head,status="unrecognized"),
        dict(head,status="missing"),dict(head,status="ready"),dict(head,status="unchanged_inputs"),
        dict(head,status="clock_conflict"),dict(head,status="dirty_checkout"),
        {k:v for k,v in head.items() if k!="id"},None,{}
    ]
    for bad in invalid:
        for second in (False,True):
            events=[]
            replies=iter([head,bad] if second else [bad])
            try:
                guarded("finder",lambda k:next(replies),lambda:events.append("measure"),
                        lambda *_:events.append("draft"))
            except ValueError:
                pass
            else:
                raise AssertionError("unrecognized malformed reply")
            assert events==(["measure"] if second else [])
    for second in (False,True):
        events=[]
        def unavailable(key):
            if second and not events:
                return head
            raise RuntimeError("read failed")
        rejected(lambda:guarded("finder",unavailable,lambda:events.append("measure"),
                                lambda *_:events.append("draft")), "read failed")
        assert events==(["measure"] if second else [])
    # A successful earlier draft does not make a later lookup optional.
    def by_key(k):
        if k=="finder":
            return head
        raise RuntimeError("later lookup failed")
    called=[]
    def many():
        for k in ("finder","continuity"):
            guarded(k,by_key,lambda:called.append("test "+k),lambda *_:called.append("draft "+k))
    rejected(many,"later lookup failed")
    assert called==["test finder","draft finder"]
    assert guarded("finder",None,lambda:"offline",lambda v,i:(v,i))==("offline",None)
    return dict(malformed_inputs=len(invalid),positions_per_input=2,read_errors=2,
                later_failure=called,offline_previous=None)


def main(repo, cli, ledger, host, lab):
    assert clean(repo)==BASE and clean(host)==HOST
    assert sha256(cli)=="3235e96585f7fa94ddb6faef9d4212c3bb2da4000a866a30eeeb8739cb937a4f"
    assert sha256(ledger)=="59cfe3d28e6617b29f430b1313b3630339c75d629d8a666a1defe47812fbb454"
    clone=lab/"source"
    subprocess.run(["git","clone","-q","--no-local","--no-checkout",repo,clone],check=True)
    git(clone,"switch","--detach","-q",BASE)
    assert clean(clone)==BASE
    r=Reader(ledger,clone,lab/"store",host)
    assert r.run("init")["format"]==2
    manifest=r.manifest(BASE,["README.md"])
    def expired(key, prior=None):
        common=dict(lesson=key,check="trm."+key,revision=BASE,host_revision=None,
                    observed_at=(datetime.now(UTC)-timedelta(days=4)).isoformat(timespec="microseconds"),
                    outcome="worked")
        # The isolated fixture reuses temporary input file paths only for expired padding.
        report = lab/"padding.json"
        proof = lab/"padding-proof.json"
        report.write_text(json.dumps(dict(**common,fixture="expired")))
        proof.write_text(json.dumps(dict(**common,inputs=manifest,probe=sha256(Path(__file__)),
                                         measurement="fixture",report=sha256(report))))
        draft = dict(**common,watch=["README.md"],previous=prior,receipt=sha256(proof),by="fixture",
                     tried="Read fixture.",source="padding.json",observed="Synthetic row.",
                     why=None,basis="unknown",guidance=None,review_days=1,retain_days=2)
        return r.run("record","--proof",proof,body=draft)["id"]

    def read(key):
        return r.run("recall","--lesson",key,"--bytes","0")

    for n in range(255):
        expired("pad"+str(n))
    key="continuity"
    prior=expired(key)
    assert r.run("prune","--apply")["expired_payloads"]==256
    assert len(r.run("scan")["lessons"])==256
    expired("pad255")
    rejected(lambda:r.run("scan"),"too many lessons")
    for _ in range(511):
        prior=expired(key,prior)
    assert r.run("prune","--apply")["expired_payloads"]==512
    assert len(r.run("history","--lesson",key)["attempts"])==512
    prior=expired(key,prior)
    assert r.run("prune","--apply")["expired_payloads"]==1
    rejected(lambda:r.run("history","--lesson",key),"over 512")
    assert identity(read(key),key)==(prior,"expired")
    print("Verified both overflows. Running ordinary checks.",file=sys.stderr,flush=True)
    drafts={}
    seen=[]
    def lookup(k):
        row=read(k)
        seen.append((k,row["status"],row["used_bytes"]))
        return row
    for k in REGISTRY:
        def measure():
            obs=observe(k,clone,cli,host)
            assert obs["revision"]==BASE and obs["ok"] is True,(k,obs["observed"])
            if k=="host":
                assert obs["host_revision"]==HOST and obs["model_calls"]==1
            return obs
        def draft(obs, predecessor):
            return write_trial(r,obs,lab/k,"fixture",predecessor)
        drafts[k]=guarded(k,lookup,measure,draft)
        assert drafts[k]["previous"]==(prior if k==key else None)
    assert len(REGISTRY)==8 and len(seen)==16 and all(x[2]==0 for x in seen)
    def file_and_approve(k):
        d=lab/k
        body=dict(drafts[k],source="review-run/"+k+"/report.json")
        ident=r.run("record","--proof",d/"proof.json",body=body)["id"]
        r.approve(d,k,ident,"fixture")
        return ident
    current=file_and_approve(key)
    assert r.read(key)["status"]=="ready"
    assert identity(read(key),key)==(current,"over_budget")
    assert guarded(key,read,lambda:True,lambda _,previous:previous)==current
    # The same ID can be suspended during the test.
    discarded=[]
    def stop():
        r.run("suspend","--lesson",key,"--expected",current,"--by","fixture","--reason","recheck")
    rejected(lambda:guarded(key,read,stop,lambda *_:discarded.append(key)), "head or status changed")
    assert not discarded and identity(read(key),key)==(current,"suspended")
    assert r.read(key)["status"]=="suspended"
    assert guarded(key,read,lambda:True,lambda _,previous:previous)==current
    # Only the fixture operator reads suspension details, outside the capture loop.
    cutoff = datetime.fromisoformat(r.read(key)["suspended_at"])
    fresh = lab/"post-stop"
    def after_stop():
        report = observe(key,clone,cli,host)
        assert report["ok"] is True and datetime.fromisoformat(report["observed_at"])>cutoff
        return report
    again=guarded(key,read,after_stop,lambda obs,previous:write_trial(r,obs,fresh,"fixture",previous))
    assert again["previous"]==current
    recovery=r.run("record","--proof",fresh/"proof.json",
                   body=dict(again,source="review-run/post-stop/report.json"))["id"]
    assert recovery!=current and identity(read(key),key)==(recovery,"pending_review")
    r.approve(fresh,key,recovery,"fixture")
    assert r.read(key)["status"]=="ready" and identity(read(key),key)==(recovery,"over_budget")
    # An insertion between lookups must be seen before a draft is written.
    new_key="owner_edit"
    assert identity(read(new_key),new_key)==(None,"missing")
    rejected(lambda:guarded(new_key,read,lambda:file_and_approve(new_key),
                             lambda *_:discarded.append(new_key)), "head or status changed")
    assert not discarded and r.read(new_key)["status"]=="ready"
    # Missing at both reads, then a competing first write before filing.
    other="finder"
    assert identity(read(other),other)==(None,"missing")
    chosen=file_and_approve(other)
    alternate=dict(drafts[other],source="review-run/other/report.json",by="second")
    rejected(lambda:r.run("record","--proof",lab/other/"proof.json",body=alternate),"predecessor changed")
    assert r.read(other)["status"]=="ready"
    def withdraw():
        r.run("withdraw","--lesson",other,"--expected",chosen)
    rejected(lambda:guarded(other,read,withdraw,lambda *_:discarded.append(other)),"head or status changed")
    marker,status=identity(read(other),other)
    assert status=="withdrawn" and chosen!=marker and not discarded
    assert guarded(other,read,lambda:True,lambda _,previous:previous)==marker
    assert clean(repo)==clean(clone)==BASE and clean(host)==HOST
    return dict(scope="review loop with real ordinary checks, not amended capture.py",
                base=BASE,host=HOST,companion=sha256(ledger),cli=sha256(cli),
                scan={"accepted":256,"rejected":257},history={"accepted":512,"rejected":513},
                ordinary_checks=list(drafts),scripted_host_turns=1,
                lookups_in_eight_checks=len(seen),total_context_bytes=sum(x[2] for x in seen),
                marker_used=True,approved_after_overflow=True,ready_zero_budget="over_budget",
                stale_first_write="rejected",same_id_stop="discarded before draft",
                measured_after_confirmed_stop=True,suspended_predecessor_used=True,
                successor_after_stop=["pending_review","ready"],
                missing_to_present="discarded before draft",
                withdrawal="discarded before draft",stable_suspended_id_preserved=True,
                stable_withdrawal_id_preserved=True)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    for name in ("repo","cli","binary","host"):
        p.add_argument("--"+name,required=True,type=Path)
    args=p.parse_args()
    negative=simulated()
    with tempfile.TemporaryDirectory() as td:
        result=main(args.repo.resolve(),args.cli.resolve(),args.binary.resolve(),
                    args.host.resolve(),Path(td))
    print(json.dumps({"real":result,"simulated":negative},indent=2))
