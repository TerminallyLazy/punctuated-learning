"""Check the real a0lite CLI against a local deterministic streaming fixture.
Never reads existing a0lite config. Provides no model keys and runs no proposed code.
"""

import json
import os
import subprocess
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Thread

REV = "9e1744df7e551e7b6285a642825a338b761d918b"
HERE = Path(__file__).resolve().parent
# An extension owned by the experimenter, not an editable candidate.
LIMITS = """from core.extensions import wrap

@wrap("extensions.tools.list_tools", order=-10000)
def no_tools(call, proceed):
    return {}

@wrap("extensions.tools.invoke", order=-10000)
async def deny(call, proceed):
    raise RuntimeError("No tools in a proposal turn")

@wrap("extensions.llm.complete", order=-10000)
async def proposal(call, proceed):
    answer=await proceed()
    if answer.get("tool_calls"):
        raise RuntimeError("Tool calls forbidden in a proposal turn")
    return answer
"""


def no_dupes(items):
    result = {}
    for key, value in items:
        if key in result:
            raise ValueError("duplicate key")
        result[key] = value
    return result


def parse(events):
    """Strict subset of v1 for our single, unsteered, text-only turn."""
    if not isinstance(events, list) or len(events) < 4 or len(events) > 1024:
        raise ValueError("incomplete turn or too many events")
    if any(type(e) is not dict or len(e) != 1 for e in events):
        raise ValueError("malformed event")
    session = events[0].get("session")
    if type(session) is not str or not session or len(session) > 256:
        raise ValueError("missing session")
    if type(events[1].get("code")) is not int or events[1]["code"] != 0:
        raise ValueError("missing acknowledgement")
    if events[-1].get("done") is not True:
        raise ValueError("incomplete turn")
    if any(type(e.get("delta")) is not str for e in events[2:-2]):
        raise ValueError("unexpected event")
    reply = events[-2].get("assistant")
    if type(reply) is not str or len(reply.encode()) > 512:
        raise ValueError("invalid reply")
    if len(events) > 4 and "".join(e["delta"] for e in events[2:-2]) != reply:
        raise ValueError("stream and final response disagree")
    packet = json.loads(reply, object_pairs_hook=no_dupes)
    if packet not in ({"action": "abstain"}, {"action": "test_preserve_first"}):
        raise ValueError("outside the finite action set")
    return packet


class Fixture(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def do_POST(self):
        data = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        self.server.saw.append(
            {
                "path": self.path,
                "used_key": bool(self.headers.get("Authorization")),
                "tools": len(data.get("tools", [])),
                "stream": data["stream"],
                "task": data["messages"][-1]["content"],
            }
        )
        if self.server.condition == "tool":
            # Unknown fixture name. No executable command is supplied.
            delta = {
                "tool_calls": [
                    {
                        "index": 0,
                        "id": "t1",
                        "type": "function",
                        "function": {"name": "unavailable_fixture", "arguments": "{}"},
                    }
                ]
            }
        else:
            delta = {"content": '{"action":"test_preserve_first"}'}
        event = {
            "choices": [{"delta": delta}],
            "usage": {"prompt_tokens": 42, "completion_tokens": 8},
        }
        self.send_response(200)
        self.send_header("Content-Type", "text/event-stream")
        self.end_headers()
        self.wfile.write(("data: " + json.dumps(event) + "\n\ndata: [DONE]\n\n").encode())


def exercise(entry, case):
    with TemporaryDirectory(dir=HERE) as td, ThreadingHTTPServer(("127.0.0.1", 0), Fixture) as srv:
        srv.condition = case
        srv.saw = []
        th = Thread(target=srv.serve_forever, daemon=True)
        th.start()
        try:
            home = Path(td)
            run = home / "run"
            run.mkdir()
            root = home / "state/config/.a0lite"
            (root / "extensions").mkdir(parents=True)
            (root / "extensions/restrict_proposal.py").write_text(LIMITS)
            plugins = {
                p.parent.relative_to(entry.parent / "plugins").as_posix(): False
                for p in (entry.parent / "plugins").glob("*/*/plugin.json")
            }
            plugins["a0lite/pipe"] = True
            config = {
                "provider": "probe",
                "model": "mock",
                "plugins": plugins,
                "providers": {
                    "probe": {"url": f"http://127.0.0.1:{srv.server_port}/v1", "key": ""}
                },
            }
            (root / "config.json").write_text(json.dumps(config))
            env = {
                "HOME": td,
                "A0LITE_HOME": str(home / "state"),
                "PATH": os.defpath,
                "LANG": "C.UTF-8",
                "PYTHONDONTWRITEBYTECODE": "1",
            }
            task = "Return a proposed action for an order-preserving list operation."
            p = subprocess.run(
                [sys.executable, "-I", "-B", str(entry), "--isolated", "pipe"],
                cwd=run,
                check=False,
                env=env,
                input=json.dumps({"message": task}) + "\n",
                text=True,
                capture_output=True,
                timeout=15,
            )
            events = [json.loads(row, object_pairs_hook=no_dupes) for row in p.stdout.splitlines()]
            assert len(srv.saw) == 1 and not srv.saw[0]["tools"] and not srv.saw[0]["used_key"], (
                srv.saw,
                p.stderr[:500],
                events,
            )
            assert srv.saw[0]["task"] == task and srv.saw[0]["stream"] is True
            assert not any("tool" in e for e in events), events
            if case == "text":
                assert p.returncode == 0 and parse(events) == {"action": "test_preserve_first"}
                status = "allowed"
            else:
                assert any("Tool calls forbidden" in e.get("error", "") for e in events), events
                try:
                    parse(events)
                except ValueError:
                    status = "denied"
                else:
                    raise AssertionError("forbidden tool request accepted")
            return {
                "case": case,
                "status": status,
                "process_exit": p.returncode,
                "events": [list(e.keys()) for e in events],
                "requests": srv.saw,
            }
        finally:
            srv.shutdown()
            th.join()


if __name__ == "__main__":
    repo = Path(sys.argv[1]).resolve()

    def git(*args):
        return subprocess.check_output(["git", "-C", str(repo), *args], text=True).strip()

    if git("rev-parse", "HEAD") != REV or git("status", "--porcelain", "--", "a0lite"):
        raise SystemExit("Need an unmodified a0lite checkout at " + REV)
    output = {
        "revision": REV,
        "backend": "scripted loopback fixture, no LLM",
        "cases": [exercise(repo / "a0lite/__main__.py", case) for case in ("text", "tool")],
    }
    (HERE / "results").mkdir(exist_ok=True)
    (HERE / "results/a0_probe.json").write_text(json.dumps(output, indent=2) + "\n")
    print(json.dumps(output))
