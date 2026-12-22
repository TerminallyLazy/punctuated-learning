"""Distinguish trusted operator duties from enforced behavior on an isolated fixture."""
import argparse
import json
import shutil
import sys
import tempfile
from pathlib import Path

if not __debug__:
    raise RuntimeError("Run with assertions enabled")
root = Path.cwd()
sys.path.insert(0, str(root / "review-major/checks"))
from check_ledger import Fixture, dump, hold, rejects, sha256

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--binary", type=Path, required=True)
binary = parser.parse_args().binary.resolve(strict=True)
identity = sha256(binary)
assert identity == "59cfe3d28e6617b29f430b1313b3630339c75d629d8a666a1defe47812fbb454"


def load(path):
    return json.loads(path.read_text())


def successor(root, source, previous):
    folder = root / ("new-" + source.name)
    folder.mkdir(mode=0o700)
    for name in ("report.json", "proof.json"):
        shutil.copyfile(source / name, folder / name)
    draft = load(source / "trial.json")
    dump(folder / "trial.json", dict(draft, previous=previous, review_days=60, retain_days=90))
    return folder


with tempfile.TemporaryDirectory() as tmp:
    f = Fixture(Path(tmp), binary)
    r = f.r
    external = Path(tmp) / "external-check.txt"
    external.write_text("fixture version 1")
    run = f.make("continuity")
    proof_file = run / "proof.json"
    trial_file = run / "trial.json"
    proof = dict(load(proof_file), probe=sha256(external))
    proof_file.write_text(json.dumps(proof))
    trial_file.write_text(json.dumps(dict(load(trial_file), receipt=sha256(proof_file))))
    current = r.record(run)
    r.approve(run, "continuity", current, "operator")
    before = r.read("continuity")
    assert before["status"] == "ready"
    external.write_text("fixture version 2")
    assert sha256(external) != proof["probe"]
    assert r.read("continuity") == before
    r.run(
        "suspend", "--lesson", "continuity", "--expected", current,
        "--by", "operator", "--reason", "changed-check",
    )
    hold(r.read("continuity"), "suspended")
    stopped = successor(f.root, run, current)
    rejects(lambda: r.record(stopped), "fresh measurement after suspension")

    # This intentionally violates the proposed operator rule on synthetic records.
    # It tests the distinction between a due review and a committed safety stop.
    due = f.make("finder", age=31, review_days=30, retain_days=90)
    first = r.record(due)
    assert r.record(due) == first
    hold(r.read("finder"), "review_due")
    original = load(due / "trial.json")
    held = sha256(due / "proof.json")
    changed = successor(f.root, due, first)
    next_id = r.record(changed)
    assert next_id != first
    assert sha256(changed / "proof.json") == held == original["receipt"]
    r.approve(changed, "finder", next_id, "operator")
    after = r.read("finder")
    assert after["status"] == "ready"
    assert json.loads(after["context"])["current"]["receipt"] == held

print(json.dumps({
    "companion": identity,
    "synthetic_fixture": True,
    "after_external_file_change": "ready",
    "after_explicit_stop": "suspended",
    "old_measurement_refiled_after_stop": "rejected",
    "observation_age_days": 31,
    "original_review_days": 30,
    "retention_days": 90,
    "identical_retry_id_unchanged": True,
    "before_policy_change": "review_due",
    "successor_review_days": 60,
    "proof_bytes_identical": True,
    "successor_id_changed": True,
    "after_explicit_successor_approval_without_stop": "ready",
}, indent=2))
