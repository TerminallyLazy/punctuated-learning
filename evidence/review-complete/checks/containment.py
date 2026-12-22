"""Exercise the published lesson CLI in disposable Git repositories and private stores.

Supply a trusted tree-ring-lessons executable. The host fixture is only a Git identity.
It never runs a0lite. Synthetic observations exercise the ledger, not a model.
"""

import argparse
import json
import os
import re
import subprocess
from datetime import UTC, datetime, timedelta
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from time import sleep

if not __debug__:
    raise RuntimeError("Run without -O.")

KEY = "reader"
READ = ["recall", "--lesson", KEY]
STOP_ERROR = "suspension requires the current, retained attempt"


def now():
    return datetime.now(UTC)


def repo(path, env):
    path.mkdir()

    def git(*args):
        return subprocess.check_output(
            [
                "git",
                "-c",
                "user.name=Test",
                "-c",
                "user.email=test@example.invalid",
                "-c",
                "core.hooksPath=/dev/null",
                "-c",
                "commit.gpgsign=false",
                *args,
            ],
            cwd=path,
            text=True,
            env=env,
            stderr=subprocess.PIPE,
        ).strip()

    git("init", "-q", "--object-format=sha1")
    (path / "read.rs").write_text("fixture " + path.name + "\n")
    git("add", "read.rs")
    git("commit", "-qm", "fixture")
    return git("rev-parse", "HEAD")


class Lab:
    def __init__(self, root, exe):
        self.root = root
        self.exe = exe
        self.env = {
            "HOME": str(root),
            "PATH": os.environ["PATH"],
            "GIT_CONFIG_NOSYSTEM": "1",
            "GIT_CONFIG_GLOBAL": os.devnull,
            "LC_ALL": "C",
        }
        self.tree = root / "Tree fixture"
        self.host = root / "Host fixture"
        self.proof = root / "proof.json"
        self.rev = repo(self.tree, self.env)
        self.href = repo(self.host, self.env)
        self.calls = 0

    def run(self, *args, host=False, trial=None, error=None):
        cmd = [self.exe, "--repo", self.tree, "--store", self.store]
        if host:
            cmd += ["--a0lite", self.host]
        result = subprocess.run(
            cmd + list(args),
            input=json.dumps(trial) if trial else "",
            capture_output=True,
            check=False,
            text=True,
            timeout=30,
            cwd=self.root,
            env=self.env,
        )
        self.calls += 1
        if error:
            assert result.returncode == 2 and result.stdout == "", args[0]
            assert error in json.loads(result.stderr)["error"], (args[0], result.stderr)
            return error
        assert result.returncode == 0 and not result.stderr, (args[0], result.stderr)
        return json.loads(result.stdout)

    def start(self, label):
        self.store = self.root / label
        assert self.run("init") == {"initialized": True, "format": 2}

    def file(self, when=None, previous=None, host=False, error=None):
        watch = ["read.rs", "later.rs"]
        inputs = self.run(
            "manifest", "--revision", self.rev, "--path", watch[0], "--path", watch[1]
        )["inputs"]
        fields = {
            "lesson": KEY,
            "check": "reload",
            "revision": self.rev,
            "host_revision": self.href if host else None,
            "observed_at": (when or now()).isoformat().replace("+00:00", "Z"),
            "outcome": "worked",
        }
        proof = dict(**fields, inputs=inputs, probe="1" * 64, report="2" * 64, measurement="result")
        raw = json.dumps(proof, separators=(",", ":")).encode()
        self.proof.write_bytes(raw)
        trial = dict(
            **fields,
            watch=watch,
            previous=previous,
            by="pilot",
            source="fixture",
            receipt=sha256(raw).hexdigest(),
            tried="Start a new session",
            observed="A session probe",
            why=None,
            basis="unknown",
            guidance="A fixture only",
            review_days=2,
            retain_days=8,
        )
        result = self.run("record", "--proof", self.proof, trial=trial, host=host, error=error)
        if error:
            return result
        assert result["recorded"] and re.fullmatch("[0-9a-f]{64}", result["id"])
        return result["id"]

    def approve(self, key, host=False):
        self.run(
            "approve",
            "--lesson",
            KEY,
            "--expected",
            key,
            "--by",
            "operator",
            "--proof",
            self.proof,
            host=host,
        )

    def read(self, key, status, host=False, zero=False):
        row = self.run(*READ, *(["--bytes", "0"] if zero else []), host=host)
        assert row["lesson"] == KEY and row["id"] == key and row["status"] == status, (
            status,
            row["status"],
        )
        assert row["used_bytes"] == len(row["context"].encode()) and bool(row["context"]) == (
            status == "ready"
        )
        return {"status": row["status"], "same_id": True, "used_bytes": row["used_bytes"]}

    def stop(self, key, host=False, error=None):
        result = self.run(
            "suspend",
            "--lesson",
            KEY,
            "--expected",
            key,
            "--by",
            "operator",
            "--reason",
            "recheck",
            host=host,
            error=error,
        )
        if not error:
            assert result == {"status": "suspended", "id": key}
        return error or result["status"]


def markers(lab):
    rows = []
    for case in ("expired", "pruned", "withdrawn"):
        lab.start(case)
        status = "withdrawn" if case == "withdrawn" else "expired"
        if status == "withdrawn":
            first = lab.file()
            lab.approve(first)
            lab.read(first, "ready")
            ident = lab.run("withdraw", "--lesson", KEY, "--expected", first)["id"]
            assert ident != first
        else:
            ident = lab.file(when=now() - timedelta(days=9))
            assert lab.run("prune") == {"applied": False, "expired_payloads": 1}
            if case == "pruned":
                assert lab.run("prune", "--apply") == {"applied": True, "expired_payloads": 1}
                assert lab.run("prune")["expired_payloads"] == 0
        pre = lab.read(ident, status)
        refusal = lab.stop(ident, error=STOP_ERROR)
        post = lab.read(ident, status)
        assert pre == post
        # An independent synthetic control. No actual risky retest is performed.
        successor = lab.file(previous=ident)
        assert successor != ident
        filed = lab.read(successor, "pending_review")
        lab.approve(successor)
        lab.read(successor, "ready")
        rows.append(
            {
                "case": case,
                "initial": pre,
                "refusal": refusal,
                "after_retry": post,
                "synthetic_successor": filed["status"],
                "after_explicit_approval": "ready",
            }
        )
    return rows


def host_absent(lab):
    lab.start("offline")
    ident = lab.file(host=True)
    lab.approve(ident, host=True)
    lab.read(ident, "ready", host=True)
    safe = lab.root / "offline host fixture"
    lab.host.rename(safe)
    fail = "checkout path unavailable"
    stopped = lab.stop(ident, host=True, error=fail)
    lab.run(*READ, host=True, error=fail)
    withheld = lab.read(ident, "missing_host")
    safe.rename(lab.host)
    lab.read(ident, "ready", host=True)
    lab.host.rename(safe)
    assert lab.stop(ident) == "suspended"
    held = lab.read(ident, "suspended", zero=True)
    assert lab.read(ident, "suspended") == held
    safe.rename(lab.host)
    assert lab.read(ident, "suspended", host=True) == held
    return {
        "with_absent_host_option": stopped,
        "without_host_before_stop": withheld,
        "host_restored_after_error": "ready",
        "without_host_after_stop": held,
        "host_restored_after_confirmed_stop": "suspended",
    }


def expire_during_pause(lab):
    lab.start("expiry")
    end = now() + timedelta(seconds=6)
    ident = lab.file(when=end - timedelta(days=8))
    before = lab.stop(ident)
    assert before == "suspended" and now() < end, "Repeat on an idle machine"
    # Wait for a real cutoff on a backdated synthetic attempt. Never set the OS clock.
    sleep(max(0, (end - now()).total_seconds()) + 0.1)
    after = lab.read(ident, "expired")
    retry = lab.stop(ident, error=STOP_ERROR)
    assert lab.run("prune")["expired_payloads"] == 1
    refused = lab.file(
        when=end - timedelta(seconds=7),
        previous=ident,
        error="take a fresh measurement after suspension or withdrawal",
    )
    return {
        "command": before,
        "first_following_read": after,
        "retry": retry,
        "pre_stop_successor": refused,
    }


def exercise(exe):
    with TemporaryDirectory(prefix="tree-ring-check-") as folder:
        lab = Lab(Path(folder).resolve(), exe)
        data = {
            "markers": markers(lab),
            "host_absent": host_absent(lab),
            "expiry": expire_during_pause(lab),
        }
        return dict(**data, cli_calls=lab.calls)


if __name__ == "__main__":
    os.umask(0o077)
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("executable", type=Path)
    args = parser.parse_args()
    print(json.dumps(exercise(args.executable.resolve(strict=True)), indent=2, sort_keys=True))
