"""Real A0 Lite pipe, isolated one-turn readers. Only synthetic data, no external provider."""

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

from fixture import ARMS, SYSTEM, cases

REV = "aa2de23cd864334f21992e3c3800eb288ee7d34a"
MODEL = "74a4da8c9fdbcd15bd1f6d01d621410d31c6fc00986f5eb687824e7b93d7a9db"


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
                max_tokens=8,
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


def correct(response, expected):
    return response.strip().removesuffix(".").casefold() == expected.casefold()


def main():
    p = argparse.ArgumentParser()
    p.add_argument("host", type=Path)
    p.add_argument("binary", type=Path)
    p.add_argument("gguf", type=Path)
    p.add_argument("log", type=Path)
    p.add_argument("--threads", default=1, type=int)
    p.add_argument("--smoke", action="store_true")
    p.add_argument(
        "--warm", action="store_true", help="replay the original prefix-cache diagnostic"
    )
    a = p.parse_args()

    def git(*args):
        return subprocess.check_output(["git", "-C", str(a.host), *args], text=True).strip()

    assert git("rev-parse", "HEAD") == REV and not git("status", "--porcelain", "--", "a0lite")
    entry = a.host.resolve() / "a0lite/__main__.py"
    cards = list(cases(a.binary.resolve()))
    assert len(cards) == 60
    rng = random.Random(20261221)
    pairs = [(card, arm) for card in cards for arm in ARMS]
    rng.shuffle(pairs)
    if not a.warm:
        for card in cards:
            prefix, rows = card["prompts"]["resolved"].split("\nRecords\n")
            selected = json.loads(rows)
            if selected:
                e = selected[0]
                rows = (
                    f"[{e['id']} | {e['source_ref']} | recorded {e['recorded_at'][:10]}] "
                    f"valid_from {e['valid_from'][:10]} valid_until {e['valid_until'][:10]}\n{e['summary']}"
                )
            card["prompts"]["compact"] = prefix + "\nRecords\n" + rows
            pairs.append((card, "compact"))
    done = set()
    if a.log.exists():
        for line in a.log.read_text().splitlines():
            r = json.loads(line)
            assert r["model"] == MODEL and r["host"] == REV and ("prompt_sha256" not in r) == a.warm
            done.add((r["case"], r["arm"]))
    with HTTPServer(("127.0.0.1", 0), Provider) as srv:
        srv.active = None
        srv.system_prompt = SYSTEM
        srv.reset_model = not a.warm
        srv.model = None if a.smoke else loadmodel(a.gguf, a.threads)
        t = threading.Thread(target=srv.serve_forever, daemon=True)
        t.start()
        try:
            for i, (card, arm) in enumerate(pairs):
                if (card["case"], arm) in done:
                    continue
                result = ask(entry, srv, card["prompts"][arm])
                if a.smoke:
                    assert result["response"] == "CHECK"
                    print("Transport verified. No model used.")
                    return
                record = {k: v for k, v in card.items() if k != "prompts"}
                if not a.warm:
                    record["prompt_sha256"] = hashlib.sha256(
                        (SYSTEM + "\n" + card["prompts"][arm]).encode()
                    ).hexdigest()
                record.update(
                    model=MODEL,
                    host=REV,
                    arm=arm,
                    **result,
                    correct=correct(result["response"], card["expected"]),
                )
                with a.log.open("a") as f:
                    f.write(json.dumps(record, sort_keys=True) + "\n")
                print(i + 1, "/", len(pairs), srv.elapsed, "s", flush=True)
        finally:
            srv.shutdown()
            t.join()


if __name__ == "__main__":
    main()
