"""A process-based port of Tree Ring Memory's scripted package test for A0 Lite 0.19.

Adapted from scripts/probe-a0lite.py at ce54b04, MIT, copyright 2026
TerminallyLazy. See ../LICENSE-Tree-Ring.txt. Run with trusted, local builds only.
Each worker imports the real host and plugin in a disposable HOME. The only
model is a scripted function. This test does not grant a support designation.
"""

import asyncio
import hashlib
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path
from unittest.mock import patch

NAME = "terminallylazy/tree_ring_memory"
HOST = "aa2de23cd864334f21992e3c3800eb288ee7d34a"
ORIGINAL = "Always run the full test suite before deploying to production."
LESSONS = [ORIGINAL, ORIGINAL.replace("full", "complete"), ORIGINAL.replace("before", "after")]


async def child(app, job):
    sys.path.insert(0, str(app))
    from core import VERSION, commands, config, extensions, paths, plugins

    assert VERSION == "0.19.0"
    if "trust" in job:
        paths.set_trust(Path.cwd(), job["trust"])
        return {}
    mode = job["case"]
    assert extensions.load(["--isolated"] if mode == "isolated" else []) is None
    from extensions import agent, chat, llm, skills, tools
    from extensions import input as box
    from plugins.terminallylazy.tree_ring_memory.extensions import tree_ring

    assert NAME in [p.name for p in plugins.loaded]
    assert commands.find("tree-ring") and "tree-ring-memory" in skills.discover()
    calls = []

    async def scripted(messages, on_text, schemas):
        if not calls:
            return {"role": "assistant", "content": "done"}
        name, args = calls.pop(0)
        assert name in [tool["function"]["name"] for tool in schemas]
        return {
            "role": "assistant",
            "content": "",
            "tool_calls": [
                {
                    "id": "probe",
                    "type": "function",
                    "function": {"name": name, "arguments": json.dumps(args)},
                }
            ],
        }

    llm.complete = scripted

    async def refused(command):
        try:
            await commands.run(command)
        except (LookupError, RuntimeError):
            return
        raise AssertionError("unexpected command success")

    if mode == "resume":
        chat.load(job["id"])
        assert chat.meta["id"] == job["id"] and chat.saved
        assert "tree_ring_recall" not in tools.list_tools()
        assert "amber widgets" in str(agent.messages)
        await agent.turn("resume")
        assert "amber widgets" in str(agent.messages[-2])
        return {}
    chat.new()
    assert not agent.messages
    if mode == "home":
        # agent.keep appends only once a0lite has opened the chat on disk.
        chat.save()
    if mode == "unavailable":
        await commands.run("tree-ring status")
        await refused("tree-ring enable")
        await refused("tree-ring prefer Unapproved preference")
        assert not (paths.HOME / "tree-ring-global").exists()
        with patch.object(tree_ring, "locate", side_effect=AttributeError("host changed")):
            await agent.turn("memory unavailable")
            assert (
                agent.messages[-1]["content"] == "done"
                and "tree_ring_recall" not in tools.list_tools()
            )
        return {}
    if mode == "readonly":
        with patch.object(config, "readonly", True, create=True):
            await agent.turn("read-only client")
            assert "tree_ring_recall" not in tools.list_tools() and "amber widgets" not in str(
                agent.messages
            )
        return {}
    if mode == "isolated":
        assert config.local
        await agent.turn("isolated client")
        assert "tree_ring_recall" not in tools.list_tools() and "amber widgets" not in str(
            agent.messages
        )
        return {}
    if mode == "capture":
        calls.append(
            ("tree_ring_capture", {"event_type": "decision", "slot": 1, "summary": job["fact"]})
        )
    if mode == "lookup":
        calls.append(("tree_ring_recall", {"query": "Orchard"}))
    if mode == "other_entry":
        await refused("tree-ring enable")
        return {}
    await agent.turn("synthetic prompt sentinel" if mode == "capture" else mode)
    assert not calls and agent.messages[-1]["content"] == "done"
    brief = str(agent.messages[1])
    system = str(agent.messages[0])
    visible = tools.list_tools()
    assert "tree_ring_recall" in visible
    if mode in ("outside", "home", "global_only"):
        assert "tree_ring_capture" not in visible
        assert "Project memory (" not in brief
        assert "green widgets" not in str(agent.messages) and "violet widgets" not in str(
            agent.messages
        )
        if mode == "outside":
            box.boxes.append(box.Box())
            try:
                await refused("tree-ring prefer private diagnosis")
                await commands.run("tree-ring prefer Prefer amber widgets in Orchard examples.")
            finally:
                box.boxes.pop()
        else:
            assert "amber widgets" in brief
        if mode == "home":
            assert "active (private)" in await tree_ring.status("Global")
            chat.save()
            return {"id": chat.meta["id"]}
        if job.get("no_enable"):
            await refused("tree-ring enable")
    elif mode in ("unbound", "enable"):
        assert "tree_ring_capture" in visible and "green widgets" not in str(agent.messages)
        assert "own private A0 Lite memory" in system
        if mode == "enable":
            assert not (Path.cwd() / ".tree-ring/activation/a0lite-plugin.json").exists()
            assert not (Path.cwd() / ".tree-ring/activation/receipts/a0lite").exists()
            await commands.run("tree-ring enable")
            await commands.run("tree-ring status")
    elif mode == "capture":
        result = agent.messages[-2]["content"]
        assert result.startswith("Saved: mem_"), result
        if "blue" in job["fact"]:
            assert "startup repeats pruned 1" in await tree_ring.status("Project")
        if "green" in job["fact"]:
            assert sum(text in brief for text in LESSONS[:2]) == 1 and LESSONS[2] in brief
            assert "blue widgets" in brief and "blue widgets" not in system
        return {"id": result.split()[-1]}
    elif mode == "lookup":
        for message in (brief, str(agent.messages[-2])):
            assert "green widgets" in message and "blue widgets" not in message
            assert message.index("amber widgets") < message.index("green widgets")
        assert "Project decisions take precedence" in system
        await agent.turn("same chat")
        await commands.run("tree-ring recall Orchard")
        await commands.run("tree-ring status")
    elif mode == "second":
        assert "violet widgets" in brief and "green widgets" not in str(agent.messages)
    elif mode == "first":
        assert "green widgets" in brief and "violet widgets" not in str(agent.messages)
    elif mode == "no_global":
        assert "amber widgets" not in str(agent.messages) and "green widgets" in brief
        assert "tree_ring_capture" in visible
    else:
        raise ValueError(mode)
    return {}


def run(host, archive):
    app = host / "a0lite"
    assert (
        subprocess.check_output(["git", "-C", host, "rev-parse", "HEAD"], text=True).strip() == HOST
    )
    expected = archive.with_suffix(".zip.sha256").read_text().split()[0]
    assert hashlib.sha256(archive.read_bytes()).hexdigest() == expected
    with tempfile.TemporaryDirectory() as temp:
        root = Path(temp).resolve()
        project = root / "Lite Workspace"
        (project / ".a0lite").mkdir(parents=True)
        state = root / "host"
        folder = state / "config/.a0lite/plugins"
        folder.mkdir(parents=True)
        cli = folder / NAME / "bin/tree-ring"
        env = {"HOME": temp, "A0LITE_HOME": str(state), "LANG": "C.UTF-8", "PATH": "/usr/bin:/bin"}

        def cmd(args, cwd=project, body=None):
            res = subprocess.run(
                args, cwd=cwd, env=env, text=True, capture_output=True, input=body, timeout=30
            )
            if res.returncode:
                raise RuntimeError((res.stdout[-500:], res.stderr[-1200:]))
            return res.stdout

        cmd(["unzip", "-q", archive, "-d", folder])
        private = state / "tree-ring-global"
        personal = private / ".tree-ring"
        receipts_home = personal / "activation/receipts/a0lite"
        proofs = project / ".tree-ring/activation/receipts/a0lite"
        binding = project / ".tree-ring/activation/a0lite-plugin.json"
        checks = []

        def invoke(cwd, case, **settings):
            out = root / f"receipt-{len(checks)}.json"
            args = [sys.executable, "-IB", Path(__file__).resolve(), "--worker", app, out]
            try:
                cmd(args, cwd, json.dumps({"case": case, **settings}))
            except RuntimeError as e:
                raise RuntimeError(f"Failed at {case} after {len(checks)} sessions") from e
            parsed = json.loads(out.read_text())
            if case != "trust":
                checks.append(case)
            return parsed

        def tree(*args, cwd=project):
            return cmd([cli, *args], cwd)

        def trust(cwd, flag=True):
            invoke(cwd, "trust", trust=flag)

        (root / ".tree-ring").mkdir()
        sentinel = root / ".tree-ring/memory.sqlite"
        sentinel.write_bytes(b"do not open")
        trust(root)
        invoke(root, "unavailable")
        invoke(root, "outside")
        assert private.stat().st_mode & 0o777 == 0o700
        assert (personal / "memory.sqlite").stat().st_mode & 0o077 == 0
        assert len(list(receipts_home.rglob("*.json"))) == 1
        assert sentinel.read_bytes() == b"do not open" and list(sentinel.parent.iterdir()) == [
            sentinel
        ]
        finder = receipts_home / ".DS_Store"
        finder.write_bytes(b"Finder metadata")
        fresh = invoke(root, "home")
        assert finder.read_bytes() == b"Finder metadata"
        invoke(root, "resume", id=fresh["id"])
        invoke(root, "readonly")
        invoke(root, "isolated")
        invoke(project, "global_only")
        assert not (project / ".tree-ring").exists()
        tree("init")
        tree("integrations", "enable-plugin", "--harness", "a0lite")
        trap = project / ".tree-ring/bin/tree-ring"
        trap.parent.mkdir(exist_ok=True)
        trap.write_text(f'#!/bin/sh\ntouch "{project}/ran-local"\n')
        trap.chmod(0o755)
        invoke(project, "global_only", no_enable=True)
        assert not proofs.exists() and not (project / "ran-local").exists()
        trap.unlink()
        binding.unlink()
        trust(project)
        invoke(project, "enable")
        assert not proofs.exists()
        env["TREE_RING_AUTO_MAINTAIN"] = "0"
        for text in [*LESSONS, "Orchard temporary fixture."]:
            kind = "lesson" if text in LESSONS else "temporary"
            tree(
                "remember",
                text,
                "--event-type",
                kind,
                "--scope",
                "agent",
                "--agent-profile",
                "a0lite",
            )
        del env["TREE_RING_AUTO_MAINTAIN"]
        rows = [json.loads(line) for line in tree("export").splitlines()]
        for row in rows[1:]:
            note = row["memory"]
            note["created_at"] = "2020-01-01T12:00:00Z"
            if note["event_type"] == "temporary":
                assert note["retention"] == "ephemeral" and note["expires_at"]
                note["expires_at"] = "2020-01-08T12:00:00Z"
        fixture = project / "old-notes.jsonl"
        fixture.write_text("".join(json.dumps(row) + "\n" for row in rows))
        tree("import", str(fixture), "--replace-existing")
        preview = json.loads(tree("--json", "lifecycle"))
        assert (
            preview["inner"] == 3
            and preview["summaries"] == preview["deleted"] == preview["pruned"] == 1
        )
        nested = project / "src"
        nested.mkdir()
        old = invoke(nested, "capture", fact="Orchard uses blue widgets.")
        persisted = [json.loads(line)["memory"] for line in tree("export").splitlines()[1:]]
        assert not any(e["event_type"] == "temporary" for e in persisted)
        assert {e["event_type"] for e in persisted if e["ring"] == "inner"} == {"lesson", "summary"}
        assert {e["summary"] for e in persisted if e["event_type"] == "lesson"} == set(LESSONS)
        new = invoke(nested, "capture", fact="Orchard uses green widgets.")
        tree("supersede", old["id"], new["id"])
        invoke(nested, "lookup")
        receipts = list(proofs.rglob("*.json"))
        assert len(receipts) == 3
        assert all(
            "widgets" not in p.read_text() and "sentinel" not in p.read_text() for p in receipts
        )
        assert "synthetic prompt sentinel" not in tree("export")
        original = binding.read_bytes()
        binding.write_bytes(b"{}")
        invoke(nested, "global_only")
        binding.write_bytes(original)
        for file in (binding, project / ".tree-ring/memory.sqlite", project / ".tree-ring"):
            backup = file.rename(file.with_name(file.name + ".old"))
            invoke(nested, "global_only" if file.name == "memory.sqlite" else "unbound")
            file.symlink_to(backup)
            invoke(nested, "global_only")
            file.unlink()
            backup.rename(file)
        other = nested / "other"
        (other / ".git").mkdir(parents=True)
        invoke(other, "global_only")
        (other / ".git").rmdir()
        (other / ".git").write_text("gitdir: ../worktrees/other\n")
        invoke(other, "global_only")
        assert not (other / ".tree-ring").exists()
        (other / ".git").unlink()
        (other / ".a0lite").mkdir()
        trust(other)
        invoke(other, "other_entry")
        invoke(other, "capture", fact="Orchard uses violet widgets.")
        invoke(other, "second")
        assert not (other / ".tree-ring").exists()
        projects = state / "tree-ring-projects"
        second = projects / hashlib.sha256(os.fsencode(other)).hexdigest()
        assert "violet widgets" in tree("export", cwd=second)
        trust(other, False)
        invoke(other, "global_only")
        trust(other)
        backup = projects.rename(projects.with_name("projects.old"))
        projects.symlink_to(backup)
        invoke(other, "global_only")
        projects.unlink()
        backup.rename(projects)
        invoke(project, "first")
        exported = tree("export", cwd=private)
        assert "amber widgets" in exported and not any(
            word in exported
            for word in (
                "green widgets",
                "violet widgets",
                "sentinel",
                "private diagnosis",
                "Unapproved preference",
            )
        )
        assert "amber widgets" not in tree("export") and "amber widgets" not in tree(
            "export", cwd=second
        )
        global_binding = personal / "activation/a0lite-plugin.json"
        for file in (global_binding, personal / "memory.sqlite", personal, private):
            backup = file.rename(file.with_name(file.name + ".old"))
            file.symlink_to(backup)
            invoke(project, "no_global")
            file.unlink()
            backup.rename(file)
        global_binding.unlink()
        invoke(project, "no_global")
        assert not global_binding.exists()
        receipts = list(receipts_home.rglob("*.json")) + list(proofs.rglob("*.json"))
        assert all(
            "widgets" not in p.read_text() and "sentinel" not in p.read_text() for p in receipts
        )
        assert len(receipts) == 32, len(receipts)
        main = [sys.executable, "-IB", app / "__main__.py"]
        cmd([*main, "plugins", "off", NAME])
        assert "tree-ring" not in cmd([*main, "help"])
        return dict(
            host=HOST,
            mode="separate host processes, scripted provider",
            layers=2,
            home_and_checkout_receipts=len(receipts),
            plugin_absent_after_disable=True,
            scenario_processes=len(checks),
            scenarios=checks,
        )


if __name__ == "__main__":
    if sys.argv[1] == "--worker":
        args = json.load(sys.stdin)
        result = asyncio.run(child(Path(sys.argv[2]), args))
        Path(sys.argv[3]).write_text(json.dumps(result))
    else:
        host_path, pkg, target = map(lambda x: Path(x).resolve(), sys.argv[1:])
        outcome = run(host_path, pkg)
        target.write_text(json.dumps(outcome, indent=2) + "\n")
        print(outcome)
