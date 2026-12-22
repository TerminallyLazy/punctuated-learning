"""Synthetic observations in throwaway Git repos. No installed ledger or live checkouts are used."""

import argparse
import json
import sys
import tempfile
from datetime import UTC, datetime, timedelta
from pathlib import Path

if not __debug__:
    raise RuntimeError("Run with assertions enabled")
base = Path.cwd()
sys.path.insert(0, str(base / "lessons/experiments"))
from capture import Reader, clean, dump, git, sha256
from cutoff_probe import commit
from recipient import validate


def checkout(parent, name):
    repo = parent / name
    repo.mkdir()
    git(repo, "init", "-q")
    (repo / "file.txt").write_text(name)
    commit(repo, "base")
    return repo


class Fixture:
    def __init__(self, root, binary, with_host=False):
        self.root = root
        self.repo = checkout(root, "project")
        self.host = checkout(root, "platform") if with_host else None
        self.r = Reader(binary, self.repo, root / "store", self.host)
        assert self.r.run("init")["format"] == 2
        self.sequence = 0
        self.refresh()

    def refresh(self):
        self.sha = clean(self.repo)
        self.platform = clean(self.host) if self.host else None
        self.manifest = self.r.manifest(self.sha, ["file.txt"])

    def make(
        self,
        key,
        prior=None,
        result="worked",
        guide="Use the fixture only.",
        age=0,
        **extra,
    ):
        self.sequence += 1
        out = self.root / f"run-{self.sequence}"
        out.mkdir(mode=0o700)
        when = datetime.now(UTC) - timedelta(days=age)
        flags = {
            "lesson": key,
            "check": "trm." + key,
            "revision": self.sha,
            "host_revision": self.platform,
            "outcome": result,
            "observed_at": when.isoformat(timespec="microseconds"),
        }
        report = out / "report.json"
        proof = out / "proof.json"
        dump(report, dict(**flags, fixture="synthetic", control="pass"))
        dump(
            proof,
            dict(
                **flags,
                inputs=self.manifest,
                measurement=result,
                probe=sha256(Path(__file__)),
                report=sha256(report),
            ),
        )
        t = dict(
            **flags,
            watch=["file.txt"],
            previous=prior,
            receipt=sha256(proof),
            by="tester",
            tried="Read a disposable fixture.",
            source=out.name + "/report.json",
            observed="Fixture result " + result,
            why=None,
            basis="unknown",
            guidance=guide,
            review_days=1,
            retain_days=2,
        )
        t.update(extra)
        dump(out / "trial.json", t)
        return out


def hold(row, status):
    assert (
        row["status"] == status and row["used_bytes"] == 0 and row["context"] == ""
    ), row["status"]


def rejects(fn, reason):
    try:
        fn()
    except RuntimeError as err:
        assert reason in str(err), str(err)
        return
    raise AssertionError("Expected rejection: " + reason)


def size_checks(f):
    r = f.r

    def expired(key, prior=None):
        return r.record(f.make(key, prior, age=4))

    for i in range(255):
        expired("k" + str(i))
    prior = expired("finder")
    assert r.run("prune", "--apply")["expired_payloads"] == 256
    assert len(r.run("scan")["lessons"]) == 256
    expired("overflow")
    assert r.run("prune", "--apply")["expired_payloads"] == 1
    rejects(lambda: r.run("scan"), "too many lessons")
    hold(r.read("finder"), "expired")
    assert r.read("finder")["id"] == prior
    hold(r.read("continuity"), "missing")
    # Exercise the individual read -> draft -> record path at both sizes.
    # The archived ordinary capture runner itself still uses a global scan.
    for i in range(511):
        prior = expired("finder", prior)
    assert r.run("prune", "--apply")["expired_payloads"] == 511
    assert len(r.run("history", "--lesson", "finder")["attempts"]) == 512
    assert r.read("finder")["id"] == prior
    draft = f.make("finder", r.read("finder")["id"])
    new = r.record(draft)
    hold(r.read("finder"), "pending_review")
    rejects(lambda: r.run("history", "--lesson", "finder"), "over 512")
    rejects(lambda: r.run("scan"), "too many lessons")
    assert r.read("finder")["id"] == new
    r.approve(draft, "finder", new, "reviewer")
    assert validate(r.read("finder"), "finder", f.repo, None)["current"]["id"] == new
    rejects(lambda: r.record(f.make("finder", prior)), "predecessor changed")
    return {
        "scan_succeeded": 256,
        "scan_rejected": 257,
        "history_succeeded": 512,
        "history_rejected": 513,
        "expired_bodies_removed": 768,
        "stale_predecessor": "rejected",
        "exact_key_after_overflow": "ready",
        "ordinary_runner": "unchanged",
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--binary", type=Path, required=True)
    binary = parser.parse_args().binary.resolve(strict=True)
    assert (
        sha256(binary)
        == "59cfe3d28e6617b29f430b1313b3630339c75d629d8a666a1defe47812fbb454"
    )
    with tempfile.TemporaryDirectory() as tmp:
        print(json.dumps(size_checks(Fixture(Path(tmp), binary)), indent=2))
