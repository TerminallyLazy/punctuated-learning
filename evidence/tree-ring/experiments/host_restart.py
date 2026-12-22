"""A0 Lite 0.19 lifecycle proof, with a new process for each pipe session.

The test extension replaces only the provider with one scripted memory-tool
call, plus an assertion guard. No private home, real model, or user data.
"""

import hashlib
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

NAME = "terminallylazy/tree_ring_memory"
REV = "aa2de23cd864334f21992e3c3800eb288ee7d34a"
SCRIPT = r"""
from core.extensions import wrap
from pathlib import Path
import json,os
calls=[]
@wrap("extensions.llm.complete",order=-10000)
async def memory_fixture(call,proceed):
    messages=call.args[0]
    visible=str(messages[-1])
    if not calls:
        # The startup attachment has reached the model-call boundary.
        assert "Project memory (" in visible
        assert "Indigo" not in visible and "Amber" not in visible
        assert ("blue widgets" in visible)==(os.environ["EXPECT"]=="blue")
        assert ("green widgets" in visible)==(os.environ["EXPECT"]=="green")
        name=os.environ["TRIAL_TOOL"]
        assert name in [tool["function"]["name"] for tool in call.args[2]]
        calls.append(name)
        args=json.loads(os.environ["TRIAL_ARGS"])
        return {"role":"assistant","content":"","tool_calls":[{"id":"fixture","type":"function","function":
            {"name":name,"arguments":json.dumps(args)}}]}
    assert len(calls)==1
    result=messages[-1]["content"]
    assert "Indigo night dispatch" not in result and "Amber private" not in result
    if calls[0]=="tree_ring_capture":
        assert result.startswith("Saved: mem_"),result
        proof={"captured_id":result.split()[-1]}
    else:
        assert "blue widgets" not in result
        assert ("green widgets" in result)==(os.environ["EXPECT"]=="green")
        proof={"focused_checked":True}
    Path(os.environ["RESULT_PATH"]).write_text(json.dumps(proof))
    return {"role":"assistant","content":"verified"}
"""


def run(host, archive, scenario=None, extension=SCRIPT):
    assert (
        hashlib.sha256(archive.read_bytes()).hexdigest()
        == archive.with_suffix(".zip.sha256").read_text().split()[0]
    )
    assert (
        subprocess.check_output(["git", "-C", host, "rev-parse", "HEAD"], text=True).strip() == REV
    )
    app = host / "a0lite"
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        cwd = root / "atlas"
        (cwd / ".a0lite").mkdir(parents=True)
        state = root / "state/config/.a0lite"
        plugins = state / "plugins"
        plugins.mkdir(parents=True)
        (state / "extensions").mkdir()
        (state / "extensions/check_restart.py").write_text(extension)
        env = {
            "HOME": tmp,
            "A0LITE_HOME": str(root / "state"),
            "PATH": os.defpath,
            "LANG": "C.UTF-8",
            "PYTHONDONTWRITEBYTECODE": "1",
        }

        def cmd(args, *, stdin=None, settings=None):
            r = subprocess.run(
                args,
                cwd=cwd,
                env={**env, **(settings or {})},
                capture_output=True,
                text=True,
                input=stdin,
                timeout=30,
            )
            assert r.returncode == 0, (r.returncode, r.stderr[-650:], r.stdout[-480:])
            return r.stdout

        cmd(["unzip", "-q", str(archive), "-d", str(plugins)])
        cli = plugins / NAME / "bin/tree-ring"
        cmd(
            [
                sys.executable,
                "-IBc",
                "import sys;sys.path.insert(0,sys.argv[1]);from pathlib import Path;from core import paths;paths.set_trust(Path.cwd(),True)",
                str(app),
            ]
        )
        config = {
            p.parent.relative_to(app / "plugins").as_posix(): False
            for p in (app / "plugins").glob("*/*/plugin.json")
        }
        config.update({NAME: True, "a0lite/pipe": True})
        (state / "config.json").write_text(
            json.dumps(
                {
                    "plugins": config,
                    "provider": "invalid",
                    "model": "no-network",
                    "providers": {"invalid": {"url": "http://127.0.0.1:1/", "key": ""}},
                }
            )
        )

        def tree(*args):
            return json.loads(cmd([cli, "--json", *args]))

        tree("init")
        tree("integrations", "enable-plugin", "--harness", "a0lite")
        tree("timeline", "enable")
        tree(
            "timeline",
            "record",
            "digest.day",
            "Indigo night dispatch",
            "--project",
            "atlas",
            "--agent-profile",
            "a0lite",
            "--valid-from",
            "2025-01-01T00:00:00Z",
            "--valid-until",
            "2025-03-01T00:00:00Z",
            "--review-at",
            "2034-01-01T00:00:00Z",
            "--expires-at",
            "2035-01-01T00:00:00Z",
            "--operation-id",
            "op-historical",
            "--source-ref",
            "issue-a",
        )
        tree(
            "remember",
            "Amber private record",
            "--event-type",
            "decision",
            "--scope",
            "agent",
            "--project",
            "atlas",
            "--agent-profile",
            "peer",
        )
        if scenario:
            return scenario(root, app, cwd, cmd, tree)
        proof_root = cwd / ".tree-ring/activation/receipts/a0lite"
        tests = []

        def turn(expected, action, **data):
            marker = root / f"pass-{len(tests)}.json"
            before = set(proof_root.rglob("*.json"))
            events = cmd(
                [sys.executable, "-IB", app / "__main__.py", "pipe"],
                stdin=json.dumps({"message": "review test case"}) + "\n",
                settings={
                    "EXPECT": expected,
                    "TRIAL_TOOL": "tree_ring_" + action,
                    "TRIAL_ARGS": json.dumps(data),
                    "RESULT_PATH": str(marker),
                },
            )
            responses = [json.loads(line) for line in events.splitlines()]
            assert (
                marker.exists()
                and responses[-1] == {"done": True}
                and any(e.get("assistant") == "verified" for e in responses)
            ), events[-1100:]
            files = set(proof_root.rglob("*.json")) - before
            assert len(files) == 1
            raw = next(iter(files)).read_text()
            assert "widgets" not in raw and "Indigo" not in raw
            tests.append(dict(saw_at_provider=expected, action=action, receipt=True))
            return json.loads(marker.read_text())

        old = turn(
            "none", "capture", event_type="decision", slot=1, summary="Orchard uses blue widgets."
        )
        new = turn(
            "blue", "capture", event_type="decision", slot=1, summary="Orchard uses green widgets."
        )
        tree("supersede", old["captured_id"], new["captured_id"])
        turn("green", "recall", query="Orchard")
        tree("forget", new["captured_id"], "--mode", "redact", "--reason", "withdrawn")
        turn("none", "recall", query="Indigo")
        return dict(
            host=REV,
            mode="new pipe process per session, scripted completions",
            tool_capture="scripted project capture via a0lite",
            model_inference=False,
            tests=tests,
        )


if __name__ == "__main__":
    host, archive, output = [Path(s).resolve() for s in sys.argv[1:]]
    data = run(host, archive)
    output.write_text(json.dumps(data, indent=2) + "\n")
    print(
        "PASS",
        len(data["tests"]),
        "separate processes, redacted project receipts, actual plugin tools",
    )
