"""Optional local a0lite and GGUF check. No network service, real proposal or evidence write.
The isolated pipe and the model see only a familiar public exercise. Never log message bodies.
"""

import json
import subprocess
import sys
from argparse import ArgumentParser
from http.server import HTTPServer
from io import BytesIO
from pathlib import Path
from threading import Thread

from example import SOURCE, compose, format_messages, prepare
from guard import (
    HERE,
    PROFILE_ID,
    Reject,
    assign,
    at_entry,
    before_send,
    digest,
    expected,
    receive,
    release,
)

if not __debug__:
    raise RuntimeError("Enable assertions.")

ADAPTER = HERE.parents[1] / "lessons/experiments/isolated.py"
assert (
    digest(ADAPTER.read_bytes())
    == "e9339242552f8ecc176ea01f71deddcd86a857aecbd1ca10157e8464e014e2f2"
)
sys.path.insert(0, str(ADAPTER.parent))
from isolated import MODEL, REV, Provider, ask, loadmodel


def host_identity(host):
    def git(*args):
        return subprocess.check_output(
            ["git", "--no-replace-objects", "-C", str(host), *args], text=True
        ).strip()

    assert Path(git("rev-parse", "--show-toplevel")).resolve() == host
    assert git("rev-parse", "HEAD") == REV
    assert not git("status", "--porcelain", "--untracked-files=all")


class CheckedModel:
    """This wrapper only admits the expected final byte sequence and a one-token response."""

    def __init__(self, llm, target, mode):
        self.llm = llm
        self.target = target
        self.mode = mode
        self.calls = 0
        self.seen = False
        self.matched = False
        self.render = None
        self.receipt = "none"
        self.exposure = 0

    def __call__(self, text, **settings):
        assert not self.seen and settings["max_tokens"] == 1
        self.seen = True
        actual = text.encode()
        if self.receipt != "confirmed":
            raise Reject("wrong_message")
        if self.mode == "changed_prefix":
            actual = actual[:-1]  # controlled transport-boundary fault
        self.render = at_entry(self.target, actual)
        count = len(self.llm.tokenize(actual, add_bos=True, special=True))
        if not 1 <= count <= 2047:
            raise Reject("context_budget")
        self.matched = True
        self.calls += 1
        return self.llm(actual.decode("utf-8"), **settings)


class LocalProvider(Provider):
    def do_POST(self):
        original = self.rfile
        try:
            length = int(self.headers["Content-Length"])
            assert 1 <= length <= 30000
            raw = original.read(length)
            gate = self.server.model
            gate.receipt, gate.exposure = receive(gate.target, raw)
            # Only in the public negative control, let the archived caller-equality
            # check see the same bytes despite the mismatch. Model entry still fails.
            if gate.receipt != "confirmed" and gate.mode != "caller_echo":
                raise Reject("wrong_message")
            self.rfile = BytesIO(raw)
            super().do_POST()
        except Reject:
            self.server.blocked = True
            self.send_error(422, "local diagnostic mismatch")
        finally:
            self.rfile = original


def timebox(host, llm, canonical, messages, mode):
    llm.reset()
    llm._ctx.kv_cache_clear()
    llm.set_seed(20261221)
    wrapper = CheckedModel(llm, canonical, mode)
    with HTTPServer(("127.0.0.1", 0), LocalProvider) as server:
        server.active = None
        server.system_prompt = messages[0]["content"]
        server.max_output = 1
        server.model = wrapper
        server.reset_model = False
        server.blocked = False
        thread = Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            try:
                result = ask(host / "a0lite/__main__.py", server, messages[1]["content"])
            except (RuntimeError, AssertionError):
                if not server.blocked:
                    raise RuntimeError("pipe diagnostic did not complete") from None
                result = None
        finally:
            server.shutdown()
            thread.join()
        assert wrapper.seen and server.active is None
        assert server.blocked == (mode in ("changed_prefix", "caller_echo"))
        if server.blocked:
            assert wrapper.calls == 0 and result is None and not wrapper.matched
        else:
            assert wrapper.calls == 1 and wrapper.matched and result is not None
        return wrapper, result


def run(host, model):
    host_identity(host)
    llm = loadmodel(model, 2)
    # Test the output alphabet apart from any automatic BOS on the input side.
    tokens = [llm.tokenize(x.encode(), add_bos=False, special=False) for x in "ABCD"]
    assert all(len(x) == 1 for x in tokens) and len({x[0] for x in tokens}) == 4
    assert all(llm.detokenize(x) == c.encode() for x, c in zip(tokens, "ABCD", strict=True))
    frozen, records, packets = prepare()
    rows = []
    cases = [("clean", n) for n in range(9)] + [
        ("wrong_excerpt", 1),
        ("caller_echo", 1),
        ("changed_prefix", 1),
        ("late_hold", 1),
        ("restored", 1),
    ]
    for mode, n in cases:
        slot = assign(frozen, n)
        target = expected(frozen, slot, records.__getitem__)
        packet = packets.get(slot.arm)
        size = len(packet) if packet is not None else 0
        messages = compose(frozen, slot, packet)
        if mode in ("wrong_excerpt", "caller_echo"):
            # Deliberately copy only the other condition's displayed text. IDs stay fixed.
            messages = compose(frozen, slot, packets["team"])
        wire = format_messages(messages)
        count = len(llm.tokenize(wire, add_bos=True, special=True))
        assert 1 <= count <= 2047
        try:
            before_send(slot, slot, target, messages, wire, count, size)
            match = True
        except Reject as error:
            assert str(error) == "wrong_message"
            match = False
        assert match == (mode not in ("wrong_excerpt", "caller_echo"))
        record = {
            "case": mode,
            "slot": slot.id,
            "sender_match": match,
            "dispatch": mode != "wrong_excerpt",
        }
        model_call = None
        wrapper = None
        if record["dispatch"]:
            # The negative control deliberately reaches the *old* check despite the new precheck.
            # It uses only fixed public text. The independent entry check must prevent model entry.
            wrapper, model_call = timebox(host, llm, target, messages, mode)
        if model_call:
            assert model_call["prompt"] == count and model_call["generated"] <= 1
        final = release(
            slot,
            wrapper.render if wrapper else None,
            model_call["response"] if model_call else None,
            model_call["generated"] if model_call else None,
            dispatched=record["dispatch"],
            confirmed=bool(model_call),
            final_ok=mode != "late_hold",
        )
        record.update(
            legacy_body_check=wrapper.seen if wrapper else None,
            entry_match=wrapper.matched if wrapper else None,
            calls=wrapper.calls if wrapper else 0,
            input_tokens=model_call["prompt"] if model_call else 0,
            output_tokens=model_call["generated"] if model_call else 0,
            receipt=wrapper.receipt if wrapper else "none",
            excerpt_bytes=wrapper.exposure if wrapper else 0,
            **final,
        )
        rows.append(record)
        print(slot.id, mode, record["calls"], record["status"], file=sys.stderr, flush=True)
    host_identity(host)
    assert rows[-1] == {**rows[1], "case": "restored"}
    return {
        "host": REV,
        "model": MODEL,
        "profile": PROFILE_ID,
        "source": digest(SOURCE.read_bytes()),
        "single_token_letters": 4,
        "instruments": {
            x.name: digest(x.read_bytes())
            for x in (ADAPTER, HERE / "guard.py", HERE / "example.py", HERE / "probe.py")
        },
        "new_proposals": 0,
        "new_teaching_rounds": 0,
        "ledger_operations": 0,
        "cases": rows,
    }


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--host", type=Path, required=True)
    parser.add_argument("--model", type=Path, required=True)
    a = parser.parse_args()
    print(
        json.dumps(
            run(a.host.resolve(strict=True), a.model.resolve(strict=True)), sort_keys=True, indent=2
        )
    )
