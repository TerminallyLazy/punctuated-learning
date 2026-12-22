"""Replay the actual companion regression. Never touch the operator's live checkout or ledger."""

import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
import subprocess
import tempfile

from capture import Reader, clean, dump, git, sha256
from catalog import SQL, CORE, CLI

FIRST = "f8b4fb6efd5ef84ada4847e66ace3bf9ba67918a"
REPAIRED = "3ad0746213952b8d98fb5f0e093b47f9cb843025"
KEY = "stop_cutoff"
SPEC = {
    "title": "Reusing an old result after a safety stop",
    "watch": [SQL + "lessons.rs", CORE + "lessons.rs", CLI + "lessons/main.rs"],
    "pr": None,
    "terms": ["suspension", "stale proof", "old result", "recheck", "backfill"],
    "tried": "Stopped the lesson, interrupted the recheck and returned to the prior checkout. After a fresh approved result, tried to submit an older measurement again.",
    "before": "The immediate retry was blocked. Once a new result had been reviewed, the old measurement could be refiled, approved again and served.",
    "after": "Both attempts to reuse the pre-stop measurement were refused. The newly measured and approved result remained current.",
    "why": "The first implementation checked only the immediate predecessor for a stop. Keeping the latest cutoff separately for each lesson blocked the later import too.",
    "lesson": "Check the time of the underlying measurement against the last stop even after a fresh successor has been approved. Use the format 2 companion.",
}


def save(reader, path, kind, previous=None):
    path.mkdir()
    revision = clean(reader.repo)
    common = dict(
        lesson="fixture",
        check="read",
        revision=revision,
        host_revision=None,
        outcome="worked",
        observed_at=datetime.now(timezone.utc).isoformat(),
    )
    dump(path / "report.json", dict(kind=kind, **common))
    dump(
        path / "proof.json",
        dict(
            **common,
            measurement=kind,
            inputs=reader.manifest(revision, ["file.txt"]),
            probe=sha256(Path(__file__)),
            report=sha256(path / "report.json"),
        ),
    )
    dump(
        path / "trial.json",
        dict(
            **common,
            by="fixture",
            previous=previous,
            receipt=sha256(path / "proof.json"),
            watch=["file.txt"],
            source="Disposable fixture",
            tried="Read a sample file",
            observed="Fixture reading " + kind,
            why=None,
            basis="unknown",
            guidance="Check fixture " + kind,
            review_days=1,
            retain_days=2,
        ),
    )


def commit(repo, label):
    git(repo, "add", "file.txt")
    git(
        repo,
        "-c",
        "user.name=Fixture",
        "-c",
        "user.email=fixture@example.invalid",
        "-c",
        "commit.gpgsign=false",
        "-c",
        "core.hooksPath=/dev/null",
        "commit",
        "-qm",
        label,
    )


def check(repo, binary, scratch):
    subject = clean(repo)
    subject_hash = sha256(binary)
    digest = sha256(Path(__file__))
    fixture = scratch / "example"
    fixture.mkdir()
    git(fixture, "init", "-q")
    (fixture / "file.txt").write_text("first")
    commit(fixture, "initial")
    base = clean(fixture)
    r = Reader(binary, fixture, scratch / "private")
    version = r.run("init")["format"]
    states = []

    def status(stage, expected):
        row = r.read("fixture")
        assert row["status"] == expected, row["status"]
        assert bool(row["context"]) == (expected == "ready")
        assert row["used_bytes"] == len(row["context"].encode())
        observed = (
            json.loads(row["context"])["current"]["measurement"]
            if row["context"]
            else None
        )
        states.append(dict(stage=stage, status=expected, reading=observed))
        return observed

    def try_reuse(folder):
        try:
            return r.record(folder)
        except RuntimeError as err:
            if "take a fresh measurement after suspension" not in str(err):
                raise
            return None

    old = scratch / "first"
    save(r, old, "old")
    first = r.record(old)
    r.approve(old, "fixture", first, "operator")
    assert status("Initial review", "ready") == "old"
    prior = scratch / "prior"
    save(r, prior, "early", first)
    original_hash = sha256(prior / "proof.json")
    (fixture / "file.txt").write_text("second")
    commit(fixture, "edit")
    status("Input changed", "changed_inputs")
    stop = [
        "suspend",
        "--lesson",
        "fixture",
        "--expected",
        first,
        "--by",
        "operator",
        "--reason",
        "safety",
    ]
    r.run(*stop)
    status("Stop committed", "suspended")

    # Simulate an operator going away after the stop. No replacement row is written.
    git(fixture, "switch", "--detach", "-q", base)
    r = Reader(binary, fixture, scratch / "private")
    status("Restart and return to original commit", "suspended")
    assert not r.read("fixture", allow=True)["context"]
    assert try_reuse(prior) is None
    status("Early measurement refused", "suspended")
    new = scratch / "current"
    save(r, new, "fresh", first)
    successor = r.record(new)
    status("Fresh measurement", "pending_review")
    r.approve(new, "fixture", successor, "operator")
    assert status("Fresh review", "ready") == "fresh"

    # The operator refiles the same evidence with only the predecessor field changed.
    # Explicit review is still necessary on the earlier version.
    draft = json.loads((prior / "trial.json").read_text())
    draft["previous"] = successor
    (prior / "trial.json").write_text(json.dumps(draft))
    assert sha256(prior / "proof.json") == original_hash
    incoming = try_reuse(prior)
    if incoming:
        status("Older measurement accepted", "pending_review")
        r.approve(prior, "fixture", incoming, "operator")
        assert status("Earlier measurement approved again", "ready") == "early"
    else:
        assert status("Older measurement refused", "ready") == "fresh"
        assert r.read("fixture")["id"] == successor
    assert (
        clean(repo) == subject
        and sha256(binary) == subject_hash
        and sha256(Path(__file__)) == digest
    )
    return dict(
        case=KEY,
        revision=subject,
        host_revision=None,
        binary=subject_hash,
        probe=digest,
        observed_at=datetime.now(timezone.utc).isoformat(),
        ok=incoming is None,
        observed="backfill_refused" if incoming is None else "backfill_served",
        ledger_format=version,
        steps=states,
    )


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("enable assertions")
    p = argparse.ArgumentParser(description=__doc__)
    for k in ["repo", "ledger", "out"]:
        p.add_argument("--" + k, type=Path, required=True)
    a = p.parse_args()
    with tempfile.TemporaryDirectory() as folder:
        report = check(a.repo.resolve(), a.ledger.resolve(), Path(folder).resolve())
        dump(a.out, report)
        print(report["revision"][:7], report["observed"])
