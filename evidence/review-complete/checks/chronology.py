"""Measure filing order versus observation order on a private fixture using the real CLI."""

import argparse
import json
import os
import sys
from datetime import datetime
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory

if not __debug__:
    raise RuntimeError("Run without -O.")
sys.path.insert(0, str(Path(__file__).resolve().parent))
from containment import KEY, READ, Lab, now


def make(lab, folder, outcome, previous):
    inputs = lab.run("manifest", "--revision", lab.rev, "--path", "read.rs")["inputs"]
    measured = now().isoformat().replace("+00:00", "Z")
    common = {
        "lesson": KEY,
        "check": "reload",
        "revision": lab.rev,
        "host_revision": None,
        "observed_at": measured,
        "outcome": outcome,
    }
    proof = {
        **common,
        "inputs": inputs,
        "probe": "1" * 64,
        "report": sha256(outcome.encode()).hexdigest(),
        "measurement": outcome,
    }
    raw = json.dumps(proof, sort_keys=True, separators=(",", ":")).encode()
    folder.mkdir()
    (folder / "proof.json").write_bytes(raw)
    return {
        **common,
        "watch": ["read.rs"],
        "previous": previous,
        "by": "pilot",
        "source": "fixture",
        "tried": "Run the synthetic control",
        "observed": "Synthetic " + outcome,
        "basis": "unknown",
        "why": None,
        "receipt": sha256(raw).hexdigest(),
        "guidance": "Keep the check" if outcome == "worked" else "Recheck the failure",
        "review_days": 2,
        "retain_days": 8,
    }


def order(lab, label, early_outcome, reverse):
    lab.start(label)
    orig = lab.file()
    lab.approve(orig)
    lab.stop(orig)
    row = lab.run(*READ)
    assert row["status"] == "suspended" and not row["used_bytes"]
    cutoff = datetime.fromisoformat(row["suspended_at"])
    later_outcome = "failed" if early_outcome == "worked" else "worked"
    first = lab.store.parent / (label + "-early")
    last = lab.store.parent / (label + "-late")
    early = make(lab, first, early_outcome, orig)
    late = make(lab, last, later_outcome, orig)
    assert (
        cutoff
        < datetime.fromisoformat(early["observed_at"])
        < datetime.fromisoformat(late["observed_at"])
    )
    visits = [(early, first), (late, last)]
    (a, folder_a), (b, folder_b) = visits[::-1] if reverse else visits
    lab.proof = folder_a / "proof.json"
    accepted = lab.run("record", "--proof", lab.proof, trial=a)["id"]
    lab.approve(accepted)
    lab.read(accepted, "ready")
    lab.proof = folder_b / "proof.json"
    cmd = ["record", "--proof", lab.proof]
    lab.run(*cmd, trial=b, error="predecessor changed")
    lab.read(accepted, "ready")
    # A deliberate new filing copy after the conflict, with unchanged measurement and proof.
    second = {**b, "previous": accepted}
    assert sha256(lab.proof.read_bytes()).hexdigest() == second["receipt"]
    ident = lab.run(*cmd, trial=second)["id"]
    pending = lab.read(ident, "pending_review")
    evidence = lab.run("investigate", "--lesson", KEY)
    assert (
        evidence["comparison"] == "reversed"
        and evidence["previous"] == accepted
        and evidence["id"] == ident
    )
    approve = [
        "approve",
        "--proof",
        lab.proof,
        "--lesson",
        KEY,
        "--expected",
        ident,
        "--by",
        "operator",
    ]
    if reverse:
        lab.run(*approve, "--contrast", accepted, error="contrast must be a live contrary result")
        lab.read(ident, "pending_review")
        lab.approve(ident)
    else:
        lab.run(*approve, "--contrast", accepted)
    r = lab.run(*READ)
    assert r["status"] == "ready" and r["id"] == ident
    packet = json.loads(r["context"])
    assert packet["current"]["outcome"] == b["outcome"] and packet["current"]["id"] == ident
    assert datetime.fromisoformat(packet["current"]["observed_at"]) == datetime.fromisoformat(
        b["observed_at"]
    )
    assert bool(packet.get("historical_contrast_only")) is not reverse
    return {
        "earlier_measurement": early_outcome,
        "later_measurement": later_outcome,
        "filed_first": a["outcome"],
        "stale_predecessor": "refused",
        "first_still_ready_after_refusal": True,
        "updated_predecessor": pending["status"],
        "adjacent_comparison": evidence["comparison"],
        "explicit_contrast": "refused" if reverse else "approved",
        "approved_without_contrast": reverse,
        "current_result": packet["current"]["outcome"],
        "current_is_latest_measurement": not reverse,
    }


def exercise(exe):
    with TemporaryDirectory(prefix="tree-ring-order-") as tmp:
        lab = Lab(Path(tmp).resolve(), exe)
        cases = [
            order(lab, "newer-first-" + outcome, outcome, True) for outcome in ("failed", "worked")
        ]
        forward = order(lab, "in-order", "failed", False)
        return {"reverse_order": cases, "in_order_control": forward, "cli_calls": lab.calls}


if __name__ == "__main__":
    os.umask(0o077)
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("executable", type=Path)
    print(
        json.dumps(
            exercise(p.parse_args().executable.resolve(strict=True)), indent=2, sort_keys=True
        )
    )
