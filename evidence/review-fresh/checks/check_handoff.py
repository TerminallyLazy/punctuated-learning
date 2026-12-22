"""Exercise failure attribution, proof identity and a stale stop on a temporary ledger."""
import argparse
import json
import sys
import tempfile
from pathlib import Path

if not __debug__:
    raise RuntimeError("Run with assertions enabled")
root = Path.cwd()
sys.path.insert(0, str(root / "review-major/checks"))
from check_ledger import Fixture, commit, git, hold, rejects, sha256, validate

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--binary", type=Path, required=True)
binary = parser.parse_args().binary.resolve(strict=True)
identity = sha256(binary)
assert identity == "59cfe3d28e6617b29f430b1313b3630339c75d629d8a666a1defe47812fbb454"


def confirm_proof(source, run):
    trial = json.loads((run / "trial.json").read_text())
    proof = json.loads((run / "proof.json").read_text())
    assert source["receipt"] == trial["receipt"] == sha256(run / "proof.json")
    assert proof["report"] == sha256(run / "report.json")
    assert proof["revision"] == source["revision"]
    assert proof["outcome"] == source["outcome"]
    assert "probe" not in source
    return proof["probe"]


with tempfile.TemporaryDirectory() as tmp:
    f = Fixture(Path(tmp), binary)
    r = f.r
    base = f.sha
    key = "continuity"
    (f.repo / "file.txt").write_text("Synthetic edit")
    commit(f.repo, "teaching example")
    f.refresh()
    edit = f.sha
    assert base != edit
    signal = "Teaching-only failure on the edited subject."
    failure = f.make(key, result="failed", observed=signal)
    earlier = r.record(failure)
    # A retained observation may serve as a contrast without live approval.
    hold(r.read(key), "pending_review")
    git(f.repo, "switch", "--detach", "-q", base)
    f.refresh()
    assert f.sha == base
    recovery = f.make(key, earlier, result="worked", observed="Restored base passed.")
    restored = r.record(recovery)
    r.approve(recovery, key, restored, "operator", contrast=earlier)
    row = r.read(key)
    packet = validate(row, key, f.repo, None)
    head = packet["current"]
    past = packet["historical_contrast_only"]
    assert head["id"] == restored and head["revision"] == base
    assert past["id"] == earlier and past["revision"] == edit
    assert head["outcome"] == "worked" and past["outcome"] == "failed"
    assert past["observed"] == signal and signal not in json.dumps(head)
    excerpt = {k: head[k] for k in ("observed", "tried", "why", "basis")}
    assert signal not in json.dumps(excerpt)
    assert confirm_proof(head, recovery) == confirm_proof(past, failure)
    untouched = f.make("finder")
    other = r.record(untouched)
    r.approve(untouched, "finder", other, "operator")

    def stop(expected):
        return r.run(
            "suspend", "--lesson", key, "--expected", expected,
            "--by", "operator", "--reason", "safety",
        )

    rejects(lambda: stop(earlier), "suspension requires the current")
    assert validate(r.read(key), key, f.repo, None) == packet
    stop(restored)
    stopped = r.read(key)
    hold(stopped, "suspended")
    assert stopped["id"] == restored
    assert validate(r.read("finder"), "finder", f.repo, None)["current"]["id"] == other

print(json.dumps({
    "companion": identity,
    "synthetic_fixture": True,
    "different_revisions": True,
    "same_probe": True,
    "receipt_matches_proof_bytes_for_both": True,
    "probe_in_read_source": False,
    "current_outcome": "worked",
    "historical_contrast_outcome": "failed",
    "failure_text_in_current_fields": False,
    "failure_text_in_historical_observation": True,
    "stop_with_previous_id": "rejected",
    "after_rejected_stop": "ready",
    "after_current_id_stop": "suspended",
    "other_key": "ready",
}, indent=2))
