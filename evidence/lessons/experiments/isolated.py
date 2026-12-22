"""Real A0 Lite pipe, isolated one-turn readers. Offline repository evidence. No remote provider."""

import argparse
import hashlib
import json
import os
import random
import subprocess
import sys
import tempfile
import threading
import time
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path



REV = "aa2de23cd864334f21992e3c3800eb288ee7d34a"
MODEL = "6a1a2eb6d15622bf3c96857206351ba97e1af16c30d7a74ee38970e434e9407e"


def limits(system):
    return (
        """from core.extensions import wrap
@wrap("extensions.tools.list_tools", order=-10000)
def no_tools(call, proceed):
    return {}
@wrap("extensions.tools.invoke", order=-10000)
async def deny(call, proceed):
    raise RuntimeError("No tools in a read-only trial")
@wrap("extensions.agent.system_prompt",order=-10000)
def system(call,proceed):
    return """
        + repr(system)
        + """
@wrap("extensions.llm.complete",order=-10000)
async def plain(call,proceed):
    result=await proceed()
    if result.get("tool_calls"):
        raise RuntimeError("Invalid reader result")
    return result
"""
    )


class Provider(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def do_POST(self):
        server = self.server
        n = int(self.headers.get("Content-Length", 0))
        if not 1 <= n <= 30000 or self.path != "/v1/chat/completions" or server.active is None:
            self.send_error(400)
            return
        content = json.loads(self.rfile.read(n))
        msgs = content["messages"]
        assert (
            content.get("stream")
            and not content.get("tools")
            and not self.headers.get("Authorization")
        )
        assert [m["role"] for m in msgs] == ["system", "user"]
        assert msgs[0]["content"] == server.system_prompt and msgs[1]["content"] == server.active
        server.active = None
        prompt = (
            "".join("<|im_start|>" + m["role"] + "\n" + m["content"] + "<|im_end|>\n" for m in msgs)
            + "<|im_start|>assistant\n"
        )
        if server.model is None:
            answer = "CHECK"
            usage = dict(prompt_tokens=0, completion_tokens=0)
        else:
            start = time.monotonic()
            if server.reset_model:
                server.model.reset()
                server.model._ctx.kv_cache_clear()
                server.model.set_seed(20261221)
            item = server.model(
                prompt,
                max_tokens=getattr(server, "max_output", 8),
                temperature=0.0,
                repeat_penalty=1.0,
                stop=["<|im_end|>", "<|endoftext|>"],
                echo=False,
                stream=False,
            )
            answer = item["choices"][0]["text"]
            usage = item["usage"]
            server.elapsed = round(time.monotonic() - start, 4)
        server.result = dict(
            response=answer, prompt=usage["prompt_tokens"], generated=usage["completion_tokens"]
        )
        event = dict(choices=[dict(delta=dict(content=answer))], usage=usage)
        self.send_response(200)
        self.send_header("Content-Type", "text/event-stream")
        self.end_headers()
        self.wfile.write(("data: " + json.dumps(event) + "\n\ndata: [DONE]\n\n").encode())


def ask(entry, srv, question):
    with tempfile.TemporaryDirectory() as path:
        sandbox = Path(path)
        work = sandbox / "work"
        work.mkdir()
        home = sandbox / "state/config/.a0lite"
        (home / "extensions").mkdir(parents=True)
        (home / "extensions/reader_guard.py").write_text(limits(srv.system_prompt))
        plugins = {
            p.parent.relative_to(entry.parent / "plugins").as_posix(): False
            for p in (entry.parent / "plugins").glob("*/*/plugin.json")
        }
        plugins["a0lite/pipe"] = True
        config = dict(
            provider="localtest",
            model="qwen",
            plugins=plugins,
            providers=dict(localtest=dict(url=f"http://127.0.0.1:{srv.server_port}/v1", key="")),
        )
        (home / "config.json").write_text(json.dumps(config))
        env = dict(
            HOME=path,
            A0LITE_HOME=str(sandbox / "state"),
            PATH=os.defpath,
            LANG="C.UTF-8",
            PYTHONDONTWRITEBYTECODE="1",
        )
        srv.active = question
        srv.result = None
        p = subprocess.run(
            [sys.executable, "-IB", str(entry), "--isolated", "pipe"],
            cwd=work,
            env=env,
            capture_output=True,
            input=json.dumps({"message": question}) + "\n",
            text=True,
            timeout=180,
        )
        events = [json.loads(s) for s in p.stdout.splitlines()]
        if (
            p.returncode
            or not srv.result
            or not events
            or any("error" in e or "tool" in e for e in events)
        ):
            raise RuntimeError((p.stderr[:300], str(events)[-550:]))
        replies = [e["assistant"] for e in events if "assistant" in e]
        assert (
            len(replies) == 1
            and replies[0].strip() == srv.result["response"].strip()
            and events[-1] == {"done": True}
            and srv.active is None
        ), (replies, srv.result, events[-2:])
        if replies[0] != srv.result["response"]:
            srv.result["pipe_response"] = replies[0]
        return srv.result


def loadmodel(path, threads, expected=MODEL):
    from llama_cpp import Llama

    with path.open("rb") as f:
        assert hashlib.file_digest(f, "sha256").hexdigest() == expected
    return Llama(
        model_path=str(path),
        n_ctx=2048,
        n_batch=512,
        n_threads=threads,
        n_threads_batch=threads,
        n_gpu_layers=0,
        seed=20261221,
        verbose=False,
    )


