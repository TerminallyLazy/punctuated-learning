"""Retrospective, offline Tree Ring probes. Every side effect is in a scratch directory."""

import json
import os
import shutil
import sqlite3
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
HOSTS = {
    "0.10.1": "997174eae2e1c316df3e00796e805f0177ade1e0",
    "0.11.3": "9cef947a44a320ef8fb9f8816305d604319eb384",
    "0.19.0": "aa2de23cd864334f21992e3c3800eb288ee7d34a",
}
if not __debug__:
    raise RuntimeError("Verification requires assertions")


def result(ok, observed, **checks):
    assert all(v is True for v in checks.values()), (observed, checks)
    return {"ok": ok, "observed": observed, "controls": sorted(checks)}


def error_matches(r, message):
    if r.returncode != 2 or message not in r.stderr:
        raise RuntimeError((r.returncode, r.stderr[-420:]))


class Fixture:
    def __init__(self, directory, cli):
        self.tmp = Path(directory).resolve()
        self.cwd = self.tmp / "fixture-project"
        self.cwd.mkdir()
        self.env = {"HOME": str(self.tmp), "PATH": os.defpath, "LANG": "C.UTF-8"}
        self.binary = cli
        self.root = self.cwd / ".tree-ring"

    def call(self, *args, body=None, project=None):
        return subprocess.run(
            [self.binary, "--json", *args],
            check=False,
            input=json.dumps(body) if body else "",
            cwd=project or self.cwd,
            env=self.env,
            text=True,
            capture_output=True,
            timeout=30,
        )

    def ok(self, *args, **kw):
        r = self.call(*args, **kw)
        if r.returncode:
            raise RuntimeError((r.returncode, args[0], r.stderr[-420:]))
        return json.loads(r.stdout)

    def init(self, marker=".codex"):
        (self.cwd / marker).mkdir()
        assert self.ok("init")["ok"]

    def continuity(self):
        self.init()

        def put(text, project, operation):
            self.ok(
                "remember",
                text,
                "--event-type",
                "lesson",
                "--scope",
                "project",
                "--project",
                project,
                "--agent-profile",
                "worker-a",
                "--workflow-id",
                "earlier",
                "--session-id",
                "earlier-session",
                "--operation-id",
                operation,
                "--source-ref",
                "fixture://" + operation,
            )

        put("Juniper uses amber widgets.", self.cwd.name, "same")
        put("Cobalt widgets stay outside.", "unrelated", "outside")
        report = self.ok(
            "integrations",
            "preflight",
            "--harness",
            "codex",
            "--agent-profile",
            "worker-a",
            "--workflow-id",
            "later",
            "--session-id",
            "later-session",
        )
        assert report["state"] == "active"
        context = report["context"]
        ok = "Juniper uses amber widgets." in context
        return result(
            ok,
            "note_recalled" if ok else "note_missing",
            other_project_hidden="Cobalt" not in context,
        )

    def local_root(self):
        self.init()
        target = self.cwd / ".codex/hooks.json"
        before = target.read_bytes()
        args = ["integrations", "activate", "--harness", "codex", "--source-root", "."]
        r = self.call("--root", ".tree-ring", *args)
        if r.returncode:
            error_matches(
                r, "activation project memory root must be the project-local .tree-ring"
            )
        else:
            assert json.loads(r.stdout)["state"] == "configured-awaiting-proof"
        absolute = (
            self.ok("--root", self.root, *args[:-1], self.cwd)["state"]
            == "configured-awaiting-proof"
        )
        return result(
            r.returncode == 0,
            "relative_accepted" if not r.returncode else "relative_refused",
            absolute_accepted=absolute,
            hooks_unchanged=before == target.read_bytes(),
        )

    def owner_edit(self):
        self.init()
        path = self.cwd / "AGENTS.md"
        text = (
            "# Team\nKeep the lint settings.\n\n"
            + path.read_text()
            + "\n## Tests\nRun checks.\n"
        )
        path.write_text(text)
        r = self.ok(
            "--root",
            self.root,
            "integrations",
            "link",
            "--harness",
            "codex",
            "--source-root",
            self.cwd,
        )
        state = r["state"]
        assert state in ["needs-user-review", "configured-awaiting-proof"], state
        return result(
            state == "configured-awaiting-proof",
            state,
            owner_text_intact=path.read_text() == text,
        )

    def same_name(self):
        shared = self.tmp / "shared"

        def push(name):
            cwd = self.tmp / name / "project"
            cwd.mkdir(parents=True)
            (cwd / "AGENTS.md").write_text(
                "# Rules\n\nKeep " + name + " instructions.\n"
            )
            return self.call(
                "--root",
                shared,
                "dox",
                "sync",
                "--source-root",
                cwd,
                "--project",
                "project",
                project=cwd,
            )

        first = push("first")
        assert first.returncode == 0 and json.loads(first.stdout)["ok"]
        second = push("second")
        if second.returncode:
            error_matches(second, "DOX root provenance collides")
        else:
            assert json.loads(second.stdout)["ok"]
        with sqlite3.connect(f"file:{shared / 'memory.sqlite'}?mode=ro", uri=True) as c:
            saved = " ".join(x[0] for x in c.execute("SELECT raw_json FROM memories"))
        if second.returncode:
            assert (
                "Keep first instructions" in saved
                and "Keep second instructions" not in saved
            )
        else:
            assert "Keep second instructions" in saved
        return result(
            second.returncode != 0,
            "collision_blocked" if second.returncode else "second_root_accepted",
            initial_sync=True,
        )

    def absent_root(self):
        def run():
            return self.call(
                "--root",
                self.root,
                "integrations",
                "hook",
                "--harness",
                "codex",
                "--input-json-stdin",
                body={
                    "hook_event_name": "SessionStart",
                    "cwd": str(self.cwd),
                    "session_id": "worktree-session",
                    "agent_id": "worktree-worker",
                    "agent_type": "reviewer",
                    "stop_hook_active": False,
                },
            )

        missing = run()
        if missing.returncode:
            error_matches(missing, "activation.json: No such file")
        else:
            assert not missing.stdout and not missing.stderr
        assert not self.root.exists()
        self.root.mkdir()
        (self.root / "activation.json").write_text("malformed")
        malformed = run()
        return result(
            not missing.returncode,
            "absent_skipped" if not missing.returncode else "absent_error",
            no_store_created=True,
            malformed_refused=malformed.returncode != 0,
        )

    def finder(self):
        self.init(".a0lite")
        self.ok("integrations", "enable-plugin", "--harness", "a0lite")

        def start():
            return self.call(
                "integrations",
                "hook",
                "--harness",
                "a0lite",
                "--input-json-stdin",
                body={"chat": "0" * 32, "event": {"type": "SessionStart"}},
            )

        assert json.loads(start().stdout)["state"] == "active"
        meta = self.root / "activation/receipts/a0lite/.DS_Store"
        meta.write_bytes(b"metadata")
        regular = start()
        if regular.returncode:
            error_matches(regular, "activation preflight storage unavailable")
        else:
            assert json.loads(regular.stdout)["state"] == "active"
        assert meta.read_bytes() == b"metadata"
        meta.unlink()
        meta.symlink_to(self.tmp)
        error_matches(start(), "activation preflight storage unavailable")
        return result(
            not regular.returncode,
            "regular_ignored" if not regular.returncode else "regular_refused",
            clean_start=True,
            symlink_refused=True,
            metadata_preserved=True,
        )

    def host(self, source, host, version):
        state = self.tmp / "state"
        plugin = state / "config/.a0lite/plugins/terminallylazy/tree_ring_memory"
        for name in (
            "plugin.json",
            "extensions/tree_ring.py",
            "skills/tree-ring-memory/SKILL.md",
        ):
            dest = plugin / name
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(source / name, dest)
        (plugin / "bin").mkdir()
        shutil.copy2(self.binary, plugin / "bin/tree-ring")
        r = subprocess.run(
            [sys.executable, "-IB", HERE / "host_turn.py", host / "a0lite"],
            check=False,
            env=dict(self.env, A0LITE_HOME=str(state)),
            text=True,
            capture_output=True,
            cwd=self.cwd,
            timeout=40,
        )
        if r.returncode:
            raise RuntimeError(r.stderr[-1100:])
        record = json.loads(r.stdout.rsplit("OBSERVED ", 1)[1])
        if version is not None:
            assert record["host"] == version
        return record


def check(case, cli, *args):
    from catalog import CASES

    if case not in CASES:
        raise ValueError("unknown check")
    with tempfile.TemporaryDirectory(prefix="tree-ring-probe-") as tmp:
        return getattr(Fixture(tmp, cli), case)(*args)
