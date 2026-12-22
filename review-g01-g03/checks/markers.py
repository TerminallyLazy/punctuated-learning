"""Operator protocol exercise for the *proposed* G03 commands. Use only the isolated prototype.

All Git repositories, stores, notes and observations below are synthetic and disposable.
Each CLI request starts a new process. The script never changes the system clock.
"""

import json
import os
import sys
from argparse import ArgumentParser
from datetime import datetime, timedelta
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory

if not __debug__:
    raise RuntimeError("Keep assertions enabled")
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "review-complete/checks"))
from containment import KEY, READ, Lab, now

STALE = "take a fresh measurement after suspension or withdrawal"


def time_string(t):
    scale = (
        "microseconds" if t.microsecond % 1000 else ("milliseconds" if t.microsecond else "seconds")
    )
    return t.isoformat(timespec=scale).replace("+00:00", "Z")


def stable(lab):
    f = lab.store / "repository-lessons.sqlite"
    st = f.stat()
    return [str(lab.tree.resolve()), str(lab.store.resolve()), st.st_dev, st.st_ino]


def read_status(lab, ident):
    row = lab.run("stop-status", "--lesson", KEY, "--expected", ident)
    assert set(row) == {"operator_only", "lesson", "id", "time_status", "cutoff"}
    assert row["operator_only"] is True and row["lesson"] == KEY and row["id"] == ident
    return row


def save(path, record):
    raw = json.dumps(record, sort_keys=True, separators=(",", ":")).encode()
    with path.open("xb") as f:
        f.write(raw)
        f.flush()
        os.fsync(f.fileno())
    handle = os.open(path.parent, os.O_RDONLY | os.O_DIRECTORY)
    try:
        os.fsync(handle)
    finally:
        os.close(handle)
    return sha256(raw).hexdigest()


def args(plan):
    return [
        "stop-marker",
        "--lesson",
        KEY,
        "--expected",
        plan["id"],
        "--status",
        plan["status"],
        "--prior",
        plan["prior"] or "none",
        "--through",
        plan["target"],
    ]


class Held(Exception):
    pass


def check(ok):
    if not ok:
        raise Held


def reconcile(lab, path, digest, receipt):
    # The separately trusted actor has exclusive incident custody. The CLI cannot
    # authenticate a person or date work that took place before confirmation.
    check(path.is_file())
    raw = path.read_bytes()
    check(sha256(raw).hexdigest() == digest)
    intent = json.loads(raw)
    check(
        intent["store"] == stable(lab)
        and intent["key"] == KEY
        and intent["actor"] == "operator"
        and intent["reason"] == "recheck"
        and datetime.fromisoformat(intent["pause"]) < datetime.fromisoformat(intent["target"])
    )
    if receipt.exists():
        saved = json.loads(receipt.read_bytes())
        check(saved["intent"] == digest and saved["cutoff"] == intent["target"])
    current = read_status(lab, intent["id"])
    check(
        current["time_status"] == intent["status"]
        and current["time_status"] in ("expired", "withdrawn")
    )
    if current["cutoff"] == intent["prior"] and not receipt.exists():
        lab.run(*args(intent))
    elif current["cutoff"] != intent["target"]:
        raise Held
    fresh = read_status(lab, intent["id"])
    check(fresh["time_status"] == intent["status"] and fresh["cutoff"] == intent["target"])
    lab.read(intent["id"], intent["status"], zero=True)
    check(stable(lab) == intent["store"])
    if not receipt.exists():
        save(
            receipt, {"intent": digest, "cutoff": fresh["cutoff"], "confirmed": time_string(now())}
        )
    return json.loads(receipt.read_bytes())


def must_hold(action):
    try:
        action()
    except Held:
        return
    raise AssertionError("Ambiguous evidence accepted")


def new_intent(lab, ident, status, prior):
    pause = time_string(now())
    lab.read(ident, status, zero=True)
    check(
        read_status(lab, ident)
        == {
            "operator_only": True,
            "lesson": KEY,
            "id": ident,
            "time_status": status,
            "cutoff": prior,
        }
    )
    t = time_string(now())
    check(
        (prior is None or datetime.fromisoformat(t) > datetime.fromisoformat(prior))
        and datetime.fromisoformat(t) > datetime.fromisoformat(pause)
    )
    return {
        "id": ident,
        "store": stable(lab),
        "key": KEY,
        "status": status,
        "prior": prior,
        "pause": pause,
        "target": t,
        "reason": "recheck",
        "actor": "operator",
    }


def allow_capture(lab, plan, proof, start, observation=None):
    check(stable(lab) == plan["store"])
    status = read_status(lab, plan["id"])
    check(
        status["time_status"] == plan["status"]
        and status["cutoff"] == plan["target"] == proof["cutoff"]
    )
    check(
        datetime.fromisoformat(proof["cutoff"]) < datetime.fromisoformat(proof["confirmed"]) < start
    )
    check(observation is None or start < observation <= now())


def exercise(lab, case):
    lab.start(case)
    status = "withdrawn" if case == "withdrawn" else "expired"
    intent = lab.root / (case + ".intent")
    receipt = lab.root / (case + ".receipt")
    prior = None
    if status == "withdrawn":
        first = lab.file()
        lab.approve(first)
        lab.read(first, "ready")
        start = now()
        ident = lab.run("withdraw", "--lesson", KEY, "--expected", first)["id"]
        assert ident != first
        prior = read_status(lab, ident)["cutoff"]
        assert start <= datetime.fromisoformat(prior) < now()
    else:
        ident = lab.file(when=now() - timedelta(days=9))
        if case == "pruned":
            assert lab.run("prune", "--apply")["expired_payloads"] == 1
    before = lab.run("prune")["expired_payloads"]
    assert before == int(case == "unpruned")
    plan = new_intent(lab, ident, status, prior)
    target = datetime.fromisoformat(plan["target"])
    digest = save(intent, plan)
    lab.run(*args(dict(plan, id="0" * 64)), error="terminal marker mismatch")
    lab.run(
        *args(dict(plan, target=time_string(now() + timedelta(days=1)))),
        error="invalid cutoff interval",
    )
    lab.run(
        *args(dict(plan, status="withdrawn" if status == "expired" else "expired")),
        error="prior cutoff changed" if status == "expired" else "terminal marker mismatch",
    )
    if prior:
        lab.run(*args(dict(plan, target=prior)), error="invalid cutoff interval")
    assert read_status(lab, ident)["cutoff"] == prior
    if case != "pruned":
        # Simulate loss of the command response. No receipt is saved on this path.
        lab.run(*args(plan))
    must_hold(lambda: reconcile(lab, lab.root / "absent", digest, receipt))
    must_hold(lambda: reconcile(lab, intent, "f" * 64, receipt))
    proof = reconcile(lab, intent, digest, receipt)
    assert datetime.fromisoformat(proof["confirmed"]) > target
    assert lab.run("prune")["expired_payloads"] == before
    assert lab.run("history", "--lesson", KEY)["attempts"] == [
        {"lesson": KEY, "id": ident, "time_status": status}
    ]
    assert reconcile(lab, intent, digest, receipt) == proof
    # Stale direct writes always fail, even an exact replay. Only the operator
    # can reconcile the previous intent by inspecting the committed value.
    lab.run(*args(plan), error="prior cutoff changed")
    lab.run(*args(dict(plan, target=time_string(now()))), error="prior cutoff changed")
    assert read_status(lab, ident)["cutoff"] == plan["target"]
    for at in (target - timedelta(microseconds=1), target):
        lab.file(when=at, previous=ident, error=STALE)
    lab.file(previous=None, error="predecessor changed")
    start = now()
    assert start > datetime.fromisoformat(proof["confirmed"])
    must_hold(
        lambda: allow_capture(lab, plan, proof, datetime.fromisoformat(proof["confirmed"]), start)
    )
    allow_capture(lab, plan, proof, start)
    lab.read(ident, status, zero=True)
    measured = now()
    lab.read(ident, status, zero=True)
    allow_capture(lab, plan, proof, start, measured)
    current = lab.file(previous=ident, when=measured)
    lab.read(current, "pending_review")
    lab.approve(current)
    lab.read(current, "ready")
    lab.file(previous=current, when=target, error=STALE)
    lab.read(current, "ready")
    return {
        "case": case,
        "head": status,
        "held_bytes": 0,
        "prior": "existing" if prior else "none",
        "confirmation": "response lost, recovered" if case != "pruned" else "resumed from intent",
        "retry": "same receipt",
        "before_and_at_cutoff": "rejected",
        "new_head": ["pending_review", "ready"],
        "unchanged_body_count": before,
        "after_approval_backfill": "rejected",
        "start_at_confirmation": "held",
    }


def races(lab):
    lab.start("newer")
    ident = lab.file(when=now() - timedelta(days=9))
    plan = new_intent(lab, ident, "expired", None)
    newer = lab.file(previous=ident)
    lab.run(*args(plan), error="terminal marker mismatch")
    lab.run("stop-status", "--lesson", KEY, "--expected", ident, error="stop head changed")
    lab.read(newer, "pending_review")
    assert read_status(lab, newer)["cutoff"] is None
    lab.run(*args(dict(plan, id=newer)), error="terminal marker mismatch")
    lab.stop(newer)
    row = lab.run(*READ, "--bytes", "0")
    stamp = row["suspended_at"]
    assert row["status"] == "suspended" and read_status(lab, newer)["cutoff"] == stamp
    lab.stop(newer)
    assert read_status(lab, newer)["cutoff"] == stamp
    lab.start("advance")
    ident = lab.file(when=now() - timedelta(days=9))
    plan = new_intent(lab, ident, "expired", None)
    saved = lab.root / "initial"
    digest = save(saved, plan)
    other = new_intent(lab, ident, "expired", None)
    lab.run(*args(other))
    must_hold(lambda: reconcile(lab, saved, digest, lab.root / "none"))
    assert read_status(lab, ident)["cutoff"] == other["target"]
    lab.start("during-capture")
    ident = lab.file(when=now() - timedelta(days=9))
    original = new_intent(lab, ident, "expired", None)
    path = lab.root / "before"
    proof = reconcile(lab, path, save(path, original), lab.root / "before.receipt")
    start = now()
    allow_capture(lab, original, proof, start)
    first = lab.run(*READ, "--bytes", "0")
    newer = new_intent(lab, ident, "expired", proof["cutoff"])
    lab.run(*args(newer))
    observed = now()
    assert datetime.fromisoformat(newer["target"]) < observed
    assert first == lab.run(*READ, "--bytes", "0")
    must_hold(lambda: allow_capture(lab, original, proof, start, observed))
    lab.read(ident, "expired", zero=True)
    lab.start("different-store")
    must_hold(lambda: reconcile(lab, saved, digest, lab.root / "none"))
    assert lab.run(*READ, "--bytes", "0") == {
        "lesson": KEY,
        "status": "missing",
        "context": "",
        "used_bytes": 0,
    }
    lab.run("stop-status", "--lesson", KEY, "--expected", ident, error="stop head changed")
    lab.run(*args(plan), error="terminal marker mismatch")
    return {
        "changed_head": "rejected",
        "retained_stop": "cutoff unchanged",
        "unexplained_cutoff": "held",
        "other_store": "held",
        "missing_head": "rejected",
        "missing_or_changed_intent": "held",
        "unchanged_reads_with_advanced_cutoff": "held",
    }


def run(exe):
    with TemporaryDirectory() as tmp:
        lab = Lab(Path(tmp).resolve(), exe)
        results = [exercise(lab, x) for x in ("unpruned", "pruned", "withdrawn")]
        return {
            "kind": "disposable prototype",
            "cases": results,
            "conflicts": races(lab),
            "calls": lab.calls,
        }


if __name__ == "__main__":
    os.umask(0o077)
    p = ArgumentParser(description=__doc__)
    p.add_argument("prototype", type=Path)
    print(json.dumps(run(p.parse_args().prototype.resolve(strict=True)), indent=2, sort_keys=True))
