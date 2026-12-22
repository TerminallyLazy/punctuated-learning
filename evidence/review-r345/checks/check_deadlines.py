"""R04. Reuse real proof bytes in disposable stores and compare the proposed first-run rule."""
from argparse import ArgumentParser
from dataclasses import dataclass
from datetime import datetime, UTC, timedelta
import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory
from check_containment import BIN, Fixture, hold, rejects, sha256

if not __debug__:
    raise RuntimeError("Keep assertions enabled")
os.umask(0o077)
time=datetime.fromisoformat


def trial(d):
    return json.loads((d/"trial.json").read_text())


@dataclass(frozen=True)
class Window:
    proof:str
    measured:datetime
    review:datetime
    expiry:datetime

    @classmethod
    def first_run(cls,d):
        # Called only when the fixture creates new measurements, never on relabelling.
        t=trial(d)
        stamp=time(t["observed_at"])
        assert sha256(d/"proof.json")==t["receipt"]
        return cls(t["receipt"],stamp,stamp+timedelta(days=t["review_days"]),
                   stamp+timedelta(days=t["retain_days"]))


def check(w,d,t,now):
    """Small operator rule witness, separate from the companion. No database modification."""
    if not w or sha256(d/"proof.json")!=w.proof or t["receipt"]!=w.proof:
        return "unverified"
    when=time(t["observed_at"])
    if when!=w.measured or now<when:
        return "invalid_time"
    if now>=w.expiry:
        return "expired"
    if now>=w.review:
        return "review_due"
    if (when+timedelta(days=t["review_days"]),when+timedelta(days=t["retain_days"]))!=(w.review,w.expiry):
        return "schedule_changed"
    return "within_original_window"


def run(root,binary):
    f=Fixture(root,binary)
    r=f.r
    now=lambda:datetime.now(UTC)
    def file(d,t):
        return r.run("record","--proof",d/"proof.json",body=t)["id"]
    # Positive control and both absolute boundaries, including exactly at the deadline.
    key="continuity"
    d=f.make(key,age=1,review_days=30,retain_days=90)
    w=Window.first_run(d)
    first=r.record(d)
    r.approve(d,key,first,"fixture")
    row=r.read(key)
    assert row["status"]=="ready" and r.record(d)==first and r.read(key)==row
    assert (time(row["review_due"]),time(row["expires"]))==(w.review,w.expiry)
    correction=dict(trial(d),previous=first,guidance="Verify this fixture again.")
    assert check(w,d,correction,now())=="within_original_window"
    assert check(w,d,dict(correction,review_days=60),now())=="schedule_changed"
    assert check(w,d,dict(correction,retain_days=120),now())=="schedule_changed"
    assert check(w,d,dict(correction,review_days=25),now())=="schedule_changed"
    assert check(w,d,dict(correction,observed_at=now().isoformat()),now())=="invalid_time"
    assert check(None,d,correction,now())=="unverified"
    us=timedelta(microseconds=1)
    tests=[(w.review-us,"within_original_window"),(w.review,"review_due"),(w.expiry-us,"review_due"),(w.expiry,"expired")]
    assert all(check(w,d,correction,instant)==expected for instant,expected in tests)
    next_id=file(d,correction)
    assert next_id!=first
    hold(r.read(key),"pending_review")
    r.approve(d,key,next_id,"fixture")
    again=r.read(key)
    assert again["status"]=="ready" and (time(again["review_due"]),time(again["expires"]))==(w.review,w.expiry)
    # Same proof, two different negative controls. Only the fixture deliberately bypasses policy.
    adversarial=[]
    for key,age,rd,life,new_review,new_life in [
        ("finder",31,30,90,60,90),("same_name",4,1,2,30,90)
    ]:
        past=f.make(key,age=age,review_days=rd,retain_days=life)
        prior=Window.first_run(past)
        ident=r.record(past)
        old_status="review_due" if age<life else "expired"
        hold(r.read(key),old_status)
        if old_status=="expired":
            assert r.run("prune","--apply")["expired_payloads"]==1
            assert r.read(key)["id"]==ident
            hold(r.read(key),"expired")
        else:
            assert r.record(past)==ident
            hold(r.read(key),"review_due")
        late=dict(trial(past),previous=ident,review_days=new_review,retain_days=new_life)
        assert check(prior,past,late,now())==old_status
        assert check(None,past,late,now())=="unverified"
        forged=file(past,late)
        assert forged!=ident
        hold(r.read(key),"pending_review")
        assert check(prior,past,late,now())==old_status
        r.approve(past,key,forged,"fixture")
        raw=r.read(key)
        assert raw["status"]=="ready" and json.loads(raw["context"])["current"]["receipt"]==prior.proof
        r.run("suspend","--lesson",key,"--expected",forged,"--by","fixture","--reason","recheck")
        hold(r.read(key),"suspended")
        assert file(past,late)==forged
        hold(r.read(key),"suspended")
        rejects(lambda:file(past,dict(late,previous=forged)), "fresh measurement after suspension")
        # A genuinely separate observation is permitted with prospective default changes.
        new=f.make(key,forged,review_days=new_review,retain_days=new_life)
        window=Window.first_run(new)
        assert window.proof!=prior.proof and window.measured>time(r.read(key)["suspended_at"])
        assert check(prior,new,trial(new),now())=="unverified"
        assert check(window,new,trial(new),now())=="within_original_window"
        new_id=r.record(new)
        hold(r.read(key),"pending_review")
        r.approve(new,key,new_id,"fixture")
        assert r.read(key)["status"]=="ready"
        adversarial.append(dict(age_days=age,initial=[rd,life],requested=[new_review,new_life],
                                pruned=age>=life,policy_refusal=old_status,proof_unchanged=True,
                                actual_after_policy_bypass_and_approval="ready",
                                same_id_retry_after_stop="suspended",
                                old_successor_after_stop="rejected",fresh_measurement_after_review="ready"))
    return dict(scope="real ledger, synthetic observations, separate operator-rule model",companion=BIN,
        identical_retry_preserved_id_and_dates=True,eligible_rewording_retained_both_deadlines=True,
        original_window_required=True,missing_first_record="unverified",
        synthetic_clock=[value for _,value in tests],negative_controls=adversarial)


if __name__=="__main__":
    p=ArgumentParser(description=__doc__)
    p.add_argument("--binary",type=Path,required=True)
    b=p.parse_args().binary.resolve(strict=True)
    assert sha256(b)==BIN
    with TemporaryDirectory() as t:
        print(json.dumps(run(Path(t),b),indent=2))
