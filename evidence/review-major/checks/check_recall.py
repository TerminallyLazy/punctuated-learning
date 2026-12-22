"""Exercise the pinned CLI and field reader using synthetic local-only data."""

import argparse
import json
import os
import subprocess
import sys
import tempfile
from datetime import UTC, datetime
from pathlib import Path
from threading import Event

from check_ledger import (
    Fixture,
    base,
    commit,
    dump,
    git,
    hold,
    rejects,
    sha256,
    validate,
)
from quote_reader import answer


def show(f, key, which="both", field="observed", exit_code=0):
    env = dict(
        os.environ,
        TRM_LEDGER=str(f.r.binary),
        TRM_STORE=str(f.r.store),
        TRM_REPO=str(f.repo),
        TRM_HOST=str(f.host or f.root / "absent"),
    )
    args = [
        sys.executable,
        "-B",
        base / "lessons/live.py",
        "show",
        key,
        "--time",
        which,
    ]
    if field:
        args += ["--field", field]
    x = subprocess.run(
        args, check=False, env=env, text=True, capture_output=True, timeout=20
    )
    assert x.returncode == exit_code, (x.returncode, x.stderr[:100], x.stdout[:130])
    return json.loads(x.stdout) if field else x.stdout


def compare_check(f):
    key = "host"
    r = f.r
    old_repo = f.sha
    old_host = f.platform
    failed = f.make(key, result="failed", guide=None)
    oldid = r.record(failed)
    hold(r.read(key), "pending_review")
    rejects(lambda: r.approve(failed, key, oldid, "reviewer"), "invalid lesson review")
    hold(r.read(key), "pending_review")
    # Same observation on the identical subject. Retain timestamp and proof.
    amended = f.root / "amended"
    amended.mkdir()
    for fn in ("report.json", "proof.json"):
        (amended / fn).write_bytes((failed / fn).read_bytes())
    t = json.loads((failed / "trial.json").read_text())
    t.update(
        previous=oldid,
        guidance="Hold this synthetic host until the activation test passes.",
    )
    dump(amended / "trial.json", t)
    caution = r.record(amended)
    assert caution != oldid
    r.approve(amended, key, caution, "reviewer")
    assert r.read(key)["status"] == "ready"
    assert show(f, key, "current")["quotes"][0]["id"] == caution
    for when in ("both", "past"):
        assert show(f, key, when, exit_code=2)["status"] == "no_reviewed_contrast"
    assert "Current observation" in show(f, key, field=None)
    (f.repo / "file.txt").write_text("second")
    commit(f.repo, "second")
    (f.host / "file.txt").write_text("updated platform")
    commit(f.host, "updated platform")
    f.refresh()
    assert f.sha != old_repo and f.platform != old_host
    hold(r.read(key), "changed_host")
    now = f.make(key, caution)
    current = r.record(now)
    r.approve(now, key, current, "reviewer", caution)
    row = r.read(key)
    packet = validate(row, key, f.repo, f.host)
    assert t["guidance"] not in row["context"]
    assert packet["current"]["id"] == current
    assert packet["historical_contrast_only"]["id"] == caution
    pair = show(f, key)["quotes"]
    assert [q["id"] for q in pair] == [current, caution]
    assert [q["revision"] for q in pair] == [f.sha, old_repo]
    assert [q["host_revision"] for q in pair] == [f.platform, old_host]
    assert show(f, key, "past")["quotes"] == pair[1:]
    assert show(f, key, "past", "why", 2)["status"] == "missing_field"
    n = row["used_bytes"]
    assert (
        r.run("recall", "--lesson", key, "--bytes", str(n))["context"] == row["context"]
    )
    hold(r.run("recall", "--lesson", key, "--bytes", str(n - 1)), "over_budget")
    git(
        f.repo,
        "-c",
        "user.name=Fixture",
        "-c",
        "user.email=fixture@example.invalid",
        "-c",
        "commit.gpgsign=false",
        "-c",
        "core.hooksPath=/dev/null",
        "commit",
        "--allow-empty",
        "-qm",
        "unwatched",
    )
    hold(r.read(key), "recheck_revision")
    assert r.read(key, True)["status"] == "unchanged_inputs"
    (f.repo / "file.txt").write_text("changed")
    hold(r.read(key), "changed_inputs")
    (f.repo / "file.txt").write_text("second")
    git(
        f.repo,
        "-c",
        "core.hooksPath=/dev/null",
        "switch",
        "-q",
        "--orphan",
        "other-history",
    )
    (f.repo / "file.txt").write_text("second")
    commit(f.repo, "independent root")
    hold(r.read(key), "different_history")
    return {
        "failed_without_guidance": "recorded, approval refused",
        "amended": "new ID, same proof, approved",
        "missing_contrast_exit": {
            "current_field": 0,
            "past_field": 2,
            "both_field": 2,
            "unfiltered_both": 0,
        },
        "pair_retains_both_revisions_and_both_hosts": True,
        "historical_guidance_in_packet": False,
        "historical_why": "missing_field",
        "byte_fit": "ready",
        "one_less": "over_budget",
        "descendant": "recheck_revision",
        "offline": "unchanged_inputs",
        "watched_change": "changed_inputs",
        "divergent": "different_history",
    }


def historical_deadline(f):
    """Use a real earlier review deadline. No clock adjustment or operator store."""
    key = "finder"
    r = f.r
    past = f.make(key, result="failed", guide=None, age=1 - 5 / 86400)
    earlier = r.record(past)
    due = datetime.fromisoformat(r.read(key)["review_due"])
    present = f.make(key, earlier)
    latest = r.record(present)
    r.approve(present, key, latest, "reviewer", earlier)
    assert len(show(f, key)["quotes"]) == 2
    assert r.read(key)["status"] == "ready"
    remaining = (due - datetime.now(UTC)).total_seconds()
    assert 0 < remaining <= 5
    Event().wait(remaining + 0.05)
    row = r.read(key)
    assert row["id"] == latest and datetime.fromisoformat(
        row["review_due"]
    ) > datetime.now(UTC)
    hold(row, "contrast_unavailable")
    for when in ("current", "past", "both"):
        assert show(f, key, when, exit_code=2)["status"] == "contrast_unavailable"
        meta = answer(r, key, "What was observed?", None, which=when)
        assert (
            meta["status"] == "contrast_unavailable"
            and meta["model_calls"] == meta["context_bytes"] == 0
        )
    return {
        "earlier_standalone_approval": False,
        "original_pair": "ready",
        "head_still_in_time": True,
        "once_earlier_review_due": "contrast_unavailable",
        "blocked_show_and_ask_modes": 3,
        "model_calls": 0,
    }


def uncertain(f):
    r = f.r
    key = "finder"
    invalid = f.make(key, result="inconclusive")
    rejects(lambda: r.record(invalid), "inconclusive trial cannot prescribe guidance")
    unknown = f.make(key, result="inconclusive", guide=None)
    stamp = r.record(unknown)
    hold(r.read(key), "pending_review")
    rejects(lambda: r.approve(unknown, key, stamp, "reviewer"), "invalid lesson review")
    return "guidance rejected, unguided filing cannot be approved"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--binary", type=Path, required=True)
    binary = parser.parse_args().binary.resolve(strict=True)
    assert (
        sha256(binary)
        == "59cfe3d28e6617b29f430b1313b3630339c75d629d8a666a1defe47812fbb454"
    )
    with tempfile.TemporaryDirectory() as tmp:
        result = compare_check(Fixture(Path(tmp), binary, True))
    with tempfile.TemporaryDirectory() as tmp:
        result["inconclusive"] = uncertain(Fixture(Path(tmp), binary))
    with tempfile.TemporaryDirectory() as tmp:
        result["selected_contrast"] = historical_deadline(Fixture(Path(tmp), binary))
    print(json.dumps(result, indent=2))
