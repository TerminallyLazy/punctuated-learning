"""R03. Exercise an operator-controlled release gate around the pinned local companion."""
from argparse import ArgumentParser
from datetime import datetime
import json
import os
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

if not __debug__:
    raise RuntimeError("Keep assertions enabled")
os.umask(0o077)
sys.path.insert(0,str(Path.cwd()/"review-major/checks"))
from check_ledger import Fixture, clean, hold, rejects, sha256, validate

BIN="59cfe3d28e6617b29f430b1313b3630339c75d629d8a666a1defe47812fbb454"


def confirm(row,key,expected):
    return (type(row) is dict and row.get("lesson")==key and row.get("id")==expected
            and row.get("status")=="suspended" and row.get("context")==""
            and type(row.get("used_bytes")) is int and row["used_bytes"]==0)


def prepare(f,key,external,previous=None):
    d=f.make(key,previous,review_days=30,retain_days=90)
    proof,trial=d/"proof.json",d/"trial.json"
    proof.write_text(json.dumps(dict(json.loads(proof.read_text()),probe=sha256(external))))
    trial.write_text(json.dumps(dict(json.loads(trial.read_text()),receipt=sha256(proof))))
    return d


class Gate:
    """Review fixture. A cold start denies every key until the operator explicitly admits it."""
    def __init__(self, f):
        self.f=f
        self.session=object()
        self.open={}
        self.generation=0
        self.sent=0

    def close(self, key=None):
        self.generation+=1
        if key is None:
            self.open.clear()
        else:
            self.open.pop(key,None)

    def admit(self, key, ident, d, path):
        proof=json.loads((d/"proof.json").read_text())
        row=self.f.r.read(key)
        packet=validate(row,key,self.f.repo,None)
        assert packet and packet["current"]["id"]==ident
        assert packet["current"]["receipt"]==sha256(d/"proof.json")
        assert sha256(path)==proof["probe"]
        self.open[key]=(ident,path,proof["probe"])

    def begin(self,key):
        if key not in self.open:
            return None
        ident,path,expected=self.open[key]
        try:
            eligible=sha256(path)==expected
        except OSError:
            eligible=False
        if not eligible:
            self.close(key)
            return None
        row=self.f.r.read(key)
        if row.get("id")!=ident or not validate(row,key,self.f.repo,None):
            self.close(key)
            return None
        return key,ident,self.generation,self.session

    def send(self,token):
        if token is None or token!=self.begin(token[0]):
            return False
        self.sent+=1
        return True


def run(tmp,binpath):
    f=Fixture(tmp,binpath)
    key,other="continuity","finder"
    repo=f.sha
    probe=tmp/"outside"; probe.write_text("fixture 1")
    stable=tmp/"other"; stable.write_text("independent")
    r=f.r
    def start(k,p):
        d=prepare(f,k,p)
        h=r.record(d)
        r.approve(d,k,h,"fixture")
        return d,h
    before,first=start(key,probe)
    alt,unaffected=start(other,stable)
    gate=Gate(f)
    gate.admit(key,first,before,probe)
    gate.admit(other,unaffected,alt,stable)
    live=gate.begin(key)
    assert live and gate.begin(other)
    active=r.read(key)
    probe.write_text("fixture 2")  # Simulated unannounced dependency change
    assert clean(f.repo)==repo and r.read(key)==active and active["status"]=="ready"
    assert not gate.send(live) and gate.begin(key) is None
    assert gate.begin(other)
    probe.write_text("fixture 1")
    assert gate.begin(key) is None  # Restoring a file cannot clear the incident
    gate.close()  # Operator cannot isolate the affected delivery paths.
    assert gate.begin(other) is None and not gate.send(live)
    def stop(expected):
        return r.run("suspend","--lesson",key,"--expected",expected,
                     "--by","fixture","--reason","changed-check")
    rejects(lambda:stop(unaffected),"suspension requires the current")
    assert r.read(key)==active
    assert gate.begin(key) is gate.begin(other) is None
    assert not gate.send(live) and gate.sent==0
    # New gate instance models restart, with the unresolved incident still under operator control.
    gate=Gate(f)
    assert gate.begin(key) is gate.begin(other) is None
    observed=r.run("recall","--lesson",key,"--bytes","0")
    assert observed["id"]==first
    hold(observed,"over_budget")
    stop(first)
    stopped=r.read(key)
    assert confirm(stopped,key,first)
    # A lost acknowledgement is ambiguous. Reconcile privately before admitting a reader.
    original_cutoff=stopped["suspended_at"]
    stop(first)
    assert r.read(key)==stopped
    rejects(lambda:r.run("suspend","--lesson",key,"--expected",first,
                         "--by","fixture","--reason","safety"),
            "already suspended by a different request")
    confirmed=r.read(key)
    assert confirm(confirmed,key,first) and confirmed["suspended_at"]==original_cutoff
    assert not gate.send(live) and gate.begin(other) is None and gate.sent==0
    bad=[dict(stopped,lesson=other),dict(stopped,id=unaffected),dict(stopped,status="changed_inputs"),
         dict(stopped,context="text"),dict(stopped,used_bytes=1),dict(stopped,used_bytes=False),
         dict(stopped,used_bytes="0"),None,{}]
    assert all(not confirm(row,key,first) for row in bad)
    # Re-admit only the separate, revalidated key. Require a fresh check after confirmation.
    gate.admit(other,unaffected,alt,stable)
    assert gate.send(gate.begin(other)) and gate.begin(key) is None
    probe.write_text("fixture 2")
    fresh=prepare(f,key,probe,first)
    assert datetime.fromisoformat(json.loads((fresh/"trial.json").read_text())["observed_at"]) > datetime.fromisoformat(stopped["suspended_at"])
    current=r.record(fresh)
    hold(r.read(key),"pending_review")
    assert current!=first and gate.begin(key) is None
    r.approve(fresh,key,current,"fixture")
    assert gate.begin(key) is None
    gate.admit(key,current,fresh,probe)
    assert gate.begin(key) and not gate.send(live)
    assert r.read(key)["comparison"]=="different_check"
    # An unavailable external input also fails closed.
    ticket=gate.begin(key)
    probe.rename(tmp/"unavailable")
    assert not gate.send(ticket) and gate.begin(key) is None and gate.sent==1
    assert r.read(key)["status"]=="ready" and clean(f.repo)==repo
    return dict(scope="real companion, synthetic records, simulated local release gate",companion=BIN,
        clean_revision_unchanged=True,external_change_raw_recall="ready",changed_or_unavailable_released=False,
        rollback_reopened=False,wrong_id_stop="rejected",raw_recall_after_failed_stop="ready",
        paused_dispatches=0,unresolved_restart="closed",invalid_confirmations_refused=len(bad),
        correct_stop="suspended",same_stop_retry="original cutoff",changed_reason_retry="rejected",
        unrelated_after_revalidation=True,old_ticket_released=False,
        changed_probe_comparison="different_check",
        post_confirmation_successor=["pending_review","ready","explicitly re-admitted"],
        model_calls=0)


if __name__=="__main__":
    p=ArgumentParser(description=__doc__)
    p.add_argument("--binary",type=Path,required=True)
    b=p.parse_args().binary.resolve(strict=True)
    assert sha256(b)==BIN
    with TemporaryDirectory() as t:
        print(json.dumps(run(Path(t),b),indent=2))
