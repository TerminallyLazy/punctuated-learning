"""Test R05 selection and loss of historical evidence in local stores. Simulated dispatch only."""
from argparse import ArgumentParser
from dataclasses import dataclass
from hashlib import sha256 as digest
from pathlib import Path
from tempfile import TemporaryDirectory
import json
from check_containment import BIN, Fixture, hold, sha256, validate
from check_ledger import commit, git, Reader

KEY = "continuity"


def pair(row, repo):
    p = validate(row, KEY, repo, None)
    if not p or not p["historical_contrast_only"]:
        return None
    now, then = p["current"], p["historical_contrast_only"]
    assert now["outcome"] == "worked" and then["outcome"] == "failed"
    assert now["revision"] != then["revision"]
    facts = [(rec["revision"], rec["host_revision"], rec["observed_at"], rec["source"], rec["observed"])
             for rec in (now, then)] + [now["tried"]]
    return (now["id"], then["id"], digest(row["context"].encode()).hexdigest(),
            json.dumps(facts, separators=(",",":"), ensure_ascii=False).encode())


@dataclass
class Turn:
    frozen: tuple
    reads: int = 0

    def run(self, reader, after_first=None, after_send=None):
        receipts = []

        def receive(material):
            assert material == self.frozen[-1]
            assert b"Fixture passed on B." in material and b"Fixture failed on E." in material
            receipts.append(len(material))
            if after_send:
                after_send()
            return "fixture"

        def read():
            self.reads += 1
            row = reader.read(KEY)
            if pair(row, reader.repo) != self.frozen:
                return None
            return row

        def result(status, sent):
            assert sent == len(receipts)
            return dict(status=status, reads=self.reads, simulated_receipts=sent,
                        exposed_fact_bytes=sum(receipts),
                        release=status=="selected", test="fixture" if status=="selected" else None)

        if self.frozen is None:
            # A control turn has no evidence. Use a sentinel instead of a ledger handle.
            assert reader is None
            return result("no_record_control", 0)
        first = read()
        if first is None:
            return result("withheld", 0)
        if after_first:
            after_first()
        if read() != first:
            return result("withheld", 0)
        assert receive(pair(first,reader.repo)[-1]) == "fixture"
        if read() != first:
            return result("suppressed", 1)
        return result("selected", 1)


def exercise(tmp, binary):
    fixture = Fixture(tmp, binary)
    repo, base = fixture.repo, fixture.sha
    second = Reader(binary, repo, tmp/"second")
    assert second.run("init")["format"] == 2
    stores = [fixture.r, second]
    (repo/"file.txt").write_text("synthetic change")
    commit(repo, "teaching fixture")
    fixture.refresh()
    earlier = fixture.make(KEY, result="failed", guide=None, observed="Fixture failed on E.")
    olds = [r.record(earlier) for r in stores]
    for r in stores:
        hold(r.read(KEY), "pending_review")
    git(repo,"switch","--detach","-q",base)
    fixture.refresh()
    assert fixture.sha == base
    now = fixture.make(KEY, olds[0], observed="Fixture passed on B.")
    trial = json.loads((now/"trial.json").read_text())
    frozen = []
    for r, prev in zip(stores, olds, strict=True):
        current = r.run("record","--proof",now/"proof.json",body=dict(trial,previous=prev))["id"]
        r.approve(now,KEY,current,"fixture",contrast=prev)
        saved = pair(r.read(KEY),repo)
        assert saved[:2] == (current,prev)
        frozen.append(saved)
    assert frozen[0][-1] == frozen[1][-1]
    baseline = Turn(frozen[0]).run(stores[0])
    # An actual working entry with an incorrect frozen predecessor must not pass.
    a,b,d,facts = frozen[0]
    mismatched = Turn((a,a,d,facts)).run(stores[0])
    altered = Turn((a,b,d,facts+b" ")).run(stores[0])
    assert mismatched["status"] == altered["status"] == "withheld"
    assert baseline["status"] == "selected"
    def replace(i):
        # Independently valid successor, same clean base, deliberately no historical selection.
        r = stores[i]
        new = fixture.make(KEY,frozen[i][0],observed="New result with no teaching contrast.")
        head = r.record(new)
        r.approve(new,KEY,head,"fixture")
        row = r.read(KEY)
        assert row["status"] == "ready" and head != frozen[i][0]
        assert validate(row,KEY,repo,None)["historical_contrast_only"] is None
        assert pair(row,repo) is None
    before = Turn(frozen[0]).run(stores[0], after_first=lambda:replace(0))
    between = Turn(frozen[0]).run(stores[0])
    after = Turn(frozen[1]).run(stores[1], after_send=lambda:replace(1))
    control = Turn(None).run(None)
    assert (before["status"], between["status"], after["status"]) == ("withheld","withheld","suppressed")
    assert [v["reads"] for v in (before,between,after,control)] == [2,1,3,0]
    assert [v["simulated_receipts"] for v in (before,between,after,control)] == [0,0,1,0]
    assert after["exposed_fact_bytes"] == baseline["exposed_fact_bytes"] == len(facts) > 0
    assert all(not v["release"] and v["test"] is None for v in (before,between,after,mismatched,altered))
    return dict(scope="two real ledgers, synthetic records, simulated dispatch, no model",
                companion=BIN, same_original_facts=True, raw_replacement="ready without contrast",
                baseline=baseline, wrong_earlier_id=mismatched, changed_shared_facts=altered,
                replacement_before_dispatch=before, replacement_between_turns=between,
                replacement_after_dispatch=after, no_record=control, model_calls=0)


if __name__ == "__main__":
    cli = ArgumentParser(description=__doc__)
    cli.add_argument("--binary", type=Path, required=True)
    binary = cli.parse_args().binary.resolve(strict=True)
    assert sha256(binary) == BIN
    with TemporaryDirectory() as directory:
        print(json.dumps(exercise(Path(directory),binary),indent=2))
