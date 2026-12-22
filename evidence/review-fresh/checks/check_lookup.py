"""Verify the suggested capture lookup against the pilot CLI on synthetic data."""
import argparse
import json
import sys
import tempfile
from pathlib import Path

if not __debug__:
    raise RuntimeError("Run with assertions enabled")
root = Path.cwd()
sys.path.insert(0, str(root / "review-major/checks"))
from check_ledger import Fixture, hold, rejects, sha256

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--binary", type=Path, required=True)
binary = parser.parse_args().binary.resolve(strict=True)
identity = sha256(binary)
assert identity == "59cfe3d28e6617b29f430b1313b3630339c75d629d8a666a1defe47812fbb454"
capture = root / "Tree-Ring-Memory/scripts/repository_lessons/capture.py"
assert capture.read_bytes() == (root / "lessons/experiments/capture.py").read_bytes()
samples = []
with tempfile.TemporaryDirectory() as tmp:
    f = Fixture(Path(tmp), binary)
    r = f.r
    sentinel = "Synthetic finding only."

    def read_id(stage, key, expected_id, status):
        row = r.run("recall", "--lesson", key, "--bytes", "0")
        hold(row, status)
        assert row["lesson"] == key and row.get("id") == expected_id
        assert (expected_id is None) == (status == "missing")
        assert sentinel not in json.dumps(row)
        samples.append({
            "case": stage,
            "status": row["status"],
            "id_present": "id" in row,
            "context_bytes": len(row["context"].encode("utf-8")),
            "stop_visible": bool(row.get("suspended_at")),
        })
        return row

    read_id("absent", "finder", None, "missing")
    stale_first_draft = f.make("finder")
    draft = f.make("finder", guide=sentinel)
    current = r.record(draft)
    rejects(lambda: r.record(stale_first_draft), "predecessor changed")
    read_id("awaiting approval", "finder", current, "pending_review")
    r.approve(draft, "finder", current, "operator")
    normal = r.read("finder")
    assert normal["status"] == "ready" and normal["used_bytes"] > 0
    assert sentinel in normal["context"] and normal["id"] == current
    before = read_id("approved", "finder", current, "over_budget")
    assert "suspended_at" not in before
    assert r.read("finder")["status"] == "ready"
    r.run(
        "suspend", "--lesson", "finder", "--expected", current,
        "--by", "operator", "--reason", "recheck",
    )
    after = read_id("stop between reads", "finder", current, "suspended")
    assert after["suspended_at"] and before["id"] == after["id"]
    marker = r.run("withdraw", "--lesson", "finder", "--expected", current)["id"]
    assert marker != current
    read_id("withdrawal marker", "finder", marker, "withdrawn")
    expired_id = r.record(f.make("continuity", age=3, guide=sentinel))
    read_id("expired", "continuity", expired_id, "expired")
    assert r.run("prune", "--apply") == {"applied": True, "expired_payloads": 1}
    read_id("after prune", "continuity", expired_id, "expired")

print(json.dumps({
    "companion": identity,
    "capture_source": sha256(capture),
    "default_ready_read_contains_guidance": True,
    "competing_first_insert": "stale draft rejected at record",
    "zero_budget_changes_approval": False,
    "suspension_changes_id": False,
    "withdrawal_changes_id": True,
    "zero_budget_reads": samples,
}, indent=2))
