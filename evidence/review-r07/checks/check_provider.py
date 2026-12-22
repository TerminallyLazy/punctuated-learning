"""Local a0lite diagnostic. Test missing usage after a real model entry. No study proposal."""

import json
import subprocess
import sys
from argparse import ArgumentParser
from hashlib import sha256
from http.server import HTTPServer
from pathlib import Path
from threading import Thread

if not __debug__:
    raise RuntimeError("Use Python without -O.")
ROOT = Path(__file__).resolve().parents[2]
ADAPTER = ROOT / "lessons/experiments/isolated.py"
EXPECTED = "e9339242552f8ecc176ea01f71deddcd86a857aecbd1ca10157e8464e014e2f2"
assert sha256(ADAPTER.read_bytes()).hexdigest() == EXPECTED
sys.path.insert(0, str(ADAPTER.parent))
from isolated import MODEL, REV, Provider, ask, loadmodel

SYSTEM = "Choose one option. Respond with A or B."
QUESTION = "Which day follows Monday? A. Tuesday B. Sunday"


def verify(host):
    def git(*args):
        return subprocess.check_output(["git", "-C", str(host), *args], text=True).strip()

    assert git("rev-parse", "HEAD") == REV
    assert Path(git("rev-parse", "--show-toplevel")).resolve() == host
    assert not git("status", "--porcelain", "--untracked-files=all")


class NoUsage(RuntimeError):
    """Injected only after the real local inference finishes."""


class Instrument:
    """Enforce one model entry and reject a mismatching rendering before entry."""

    def __init__(self, model, drop):
        self.model, self.drop, self.entries = model, drop, 0
        self.expected = (
            "<|im_start|>system\n"
            + SYSTEM
            + "<|im_end|>\n<|im_start|>user\n"
            + QUESTION
            + "<|im_end|>\n<|im_start|>assistant\n"
        )
        self.size = len(model.tokenize(self.expected.encode(), add_bos=True, special=True))
        assert 0 < self.size < 2048

    def __call__(self, text, **options):
        assert text == self.expected and options["max_tokens"] == 1 and not self.entries
        self.entries += 1
        result = self.model(text, **options)
        if self.drop:
            raise NoUsage()
        return result


class LocalProvider(Provider):
    def do_POST(self):
        try:
            super().do_POST()
        except NoUsage:
            self.server.injected = True
            self.send_error(503, "Deliberate missing meter")


def case(host, model, mode):
    model.reset()
    model._ctx.kv_cache_clear()
    model.set_seed(20261221)
    wrapper = Instrument(model, mode == "lose_meter")
    with HTTPServer(("127.0.0.1", 0), LocalProvider) as server:
        server.system_prompt, server.active = SYSTEM, None
        server.model, server.max_output, server.reset_model = wrapper, 1, False
        server.injected = False
        thread = Thread(target=server.serve_forever, daemon=True)
        thread.start()
        failed = False
        try:
            ask(host / "a0lite/__main__.py", server, QUESTION)
            if mode == "after_usage":
                raise RuntimeError("Deliberate post-meter recipient failure")
        except (AssertionError, RuntimeError):
            if mode == "success":
                raise
            failed = True
        finally:
            server.shutdown()
            thread.join()
        assert wrapper.entries == 1 and failed == (mode != "success")
        assert server.injected == (mode == "lose_meter")
        measured = server.result
        assert (measured is None) == server.injected
        if measured:
            assert measured["prompt"] == wrapper.size and measured["generated"] <= 1
        return {
            "mode": mode,
            "calls": wrapper.entries,
            "confirmed": True,
            "failed": failed,
            "input_tokens": measured["prompt"] if measured else None,
            "output_tokens": measured["generated"] if measured else None,
            "enforced_input": wrapper.size,
            "enforced_output": server.max_output,
            "enforced_entries": 1,
            "token_upper": wrapper.size + 1,
        }


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--host", type=Path, required=True)
    parser.add_argument("--model", type=Path, required=True)
    args = parser.parse_args()
    host = args.host.resolve(strict=True)
    verify(host)
    model = loadmodel(args.model.resolve(strict=True), 3)
    try:
        runs = [case(host, model, x) for x in ("success", "lose_meter", "after_usage", "success")]
    finally:
        model.close()
    verify(host)
    assert runs[0] == runs[-1]
    print(
        json.dumps(
            {
                "host": REV,
                "model": MODEL,
                "adapter": EXPECTED,
                "trials": runs,
                "new_proposals": 0,
                "actual_teaching": 0,
            },
            sort_keys=True,
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
