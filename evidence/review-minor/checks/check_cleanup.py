"""Read CLI help and Cargo metadata. Exercise only a new, synthetic local Git fixture."""

import argparse
import hashlib
import json
import subprocess
import sys
import tempfile
from pathlib import Path

if not __debug__:
    raise RuntimeError("Run with assertions enabled")
root = Path.cwd()
sys.path.insert(0, str(root / "review-major/checks"))
from check_ledger import Fixture, hold

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--binary", type=Path, required=True)
parser.add_argument("--cargo", default="cargo")
args = parser.parse_args()
binary = args.binary.resolve(strict=True)
identity = hashlib.sha256(binary.read_bytes()).hexdigest()
assert identity == "59cfe3d28e6617b29f430b1313b3630339c75d629d8a666a1defe47812fbb454"


def stdout(*cmd, cwd=root):
    return subprocess.run(
        cmd, text=True, check=True, cwd=cwd, capture_output=True
    ).stdout


help_text = stdout(binary, "prune", "--help")
assert "--apply" in help_text and "Count expired payloads" in help_text
commands = [
    "init",
    "upgrade-v1",
    "manifest",
    "record",
    "approve",
    "recall",
    "scan",
    "investigate",
    "history",
    "suspend",
    "withdraw",
    "prune",
]
for sub in commands:
    assert "Usage:" in stdout(binary, sub, "--help")
metadata = json.loads(
    stdout(
        args.cargo,
        "metadata",
        "--locked",
        "--offline",
        "--no-deps",
        "--format-version",
        "1",
        cwd=root / "Tree-Ring-Memory",
    )
)
cli = next(c for c in metadata["packages"] if c["name"] == "tree-ring-memory-cli")
assert cli["default_run"] == "tree-ring"
expected = {
    "repository-lessons": [
        "tree-ring-memory-core/repository-lessons",
        "tree-ring-memory-sqlite/repository-lessons",
    ]
}
assert cli["features"] == expected
bins = {
    t["name"]: t.get("required-features", [])
    for t in cli["targets"]
    if "bin" in t["kind"]
}
assert bins == {"tree-ring": [], "tree-ring-lessons": ["repository-lessons"]}
with tempfile.TemporaryDirectory() as td:
    f = Fixture(Path(td), binary)
    r = f.r
    good = f.make("continuity")
    good_id = r.record(good)
    r.approve(good, "continuity", good_id, "operator")
    prior = r.record(f.make("finder", age=4))
    latest = r.record(f.make("finder", prior, age=3))

    def confirm():
        expired = r.read("finder")
        hold(expired, "expired")
        assert expired["id"] == latest
        history = r.run("history", "--lesson", "finder")["attempts"]
        assert [h["id"] for h in history] == [latest, prior]
        assert all(
            "entry" not in h and h["time_status"] == "expired" for h in history
        ), history
        live = r.read("continuity")
        assert (
            live["id"] == good_id
            and live["status"] == "ready"
            and live["used_bytes"] > 0
        )

    confirm()
    visits = []
    for applied, count in [(False, 2), (False, 2), (True, 2), (False, 0), (True, 0)]:
        sample = r.run("prune", *(["--apply"] if applied else []))
        assert sample == {"applied": applied, "expired_payloads": count}, sample
        visits.append(sample)
        confirm()
print(
    json.dumps(
        {
            "companion": identity,
            "commands": commands,
            "feature": cli["features"],
            "binaries": bins,
            "default_run": cli["default_run"],
            "prune_help": help_text.strip().splitlines()[0],
            "responses": visits,
            "expired_history_entries_visible": 0,
            "retained_expired_ids": 2,
            "unrelated_approved_lesson": "ready",
        },
        indent=2,
    )
)
