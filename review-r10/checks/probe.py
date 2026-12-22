"""Real a0lite and disposable Tree Ring stops. No live project ledger or shared provider.
Only the public Finder test is used. No saved prompts, generated text or stop cutoffs.
"""

import json
import sys
from argparse import ArgumentParser
from hashlib import sha256
from http.server import HTTPServer
from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Lock, Thread

if not __debug__:
    raise RuntimeError("Use Python with assertions.")
HERE = Path(__file__).resolve().parent
X = HERE.parents[1] / "lessons/experiments"
sys.path[:0] = [str(X), str(HERE.parents[1] / "review-r09/checks")]
from capture import Reader, build, clean, observe, write_trial
from cutoff_probe import REPAIRED
from guard import check_messages, frame
from handoff import gate
from handoff_test import CASE, QUESTION
from isolated import MODEL, REV, Provider, ask, loadmodel
from quote_reader import SYSTEM, eligible, extract, prompt_data
from recipient import length

MODES = (
    "clean",
    "before_dispatch",
    "headers_only",
    "stop_first",
    "receipt_first",
    "overlap_early",
    "overlap_late",
    "wrong_head",
    "other_store",
    "provider_error",
    "after_call",
)


def tag(x):
    return sha256(x).hexdigest()


def unique(pairs):
    assert len(dict(pairs)) == len(pairs)
    return dict(pairs)


class Trial:
    """An observer starts before dispatch. The intervals enclose the operations."""

    def __init__(self, mode, reader, peer, head, canonical):
        self.mode, self.reader, self.peer, self.head = mode, reader, peer, head
        self.target = canonical
        self.events = []
        self.mutex = Lock()
        self.receipt = "none"
        self.exposure = 0
        self.requests = 0
        self.calls = 0
        self.input_tokens = 0
        self.output_tokens = 0
        self.dropped = False
        self.retried = False
        self.collision = False
        self.denied = False

    def tick(self, kind):
        with self.mutex:
            assert kind not in self.events
            self.events.append(kind)

    def suspend(self, reader, expected):
        return reader.run(
            "suspend",
            "--lesson",
            CASE,
            "--expected",
            expected,
            "--by",
            "fixture",
            "--reason",
            "safety",
        )

    def confirm(self, reader):
        row = reader.read(CASE)
        assert row["lesson"] == CASE and row["status"] == "suspended" and row["id"] == self.head
        assert not row["context"] and row["used_bytes"] == 0
        assert row["suspension_reason"] == "safety" and row["suspended_at"]
        return row["suspended_at"]

    def commit(self, reader):
        assert self.suspend(reader, self.head) == {"id": self.head, "status": "suspended"}

    def stopped(self, reader):
        stamp = self.confirm(reader)
        self.tick("stop_confirmed" if reader is self.reader else "peer_confirmed")
        return stamp

    def stop(self):
        self.tick("stop_begin")
        self.commit(self.reader)
        return self.stopped(self.reader)

    def observe(self, handler):
        self.requests += 1
        assert self.requests == 1
        self.tick("headers")
        # The HTTP sender is already in flight. Bytes might be in a socket buffer.
        # Only a validated body establishes the study receipt, never the headers.
        if self.mode == "headers_only":
            self.receipt = "unknown"
            self.exposure = None
            return None
        if self.mode == "stop_first":
            stamp = self.stop()
        elif self.mode in ("overlap_early", "overlap_late"):
            self.tick("stop_begin")
            if self.mode == "overlap_early":
                self.commit(self.reader)
        elif self.mode == "wrong_head":
            self.tick("stop_attempt")
            wrong = ("0" if self.head[0] != "0" else "1") + self.head[1:]
            try:
                self.suspend(self.reader, wrong)
            except RuntimeError as exc:
                assert "suspension requires" in str(exc)
                self.denied = True
            assert self.denied and self.reader.read(CASE)["status"] == "ready"
            self.tick("stop_failed")
        elif self.mode == "other_store":
            self.tick("peer_begin")
            self.commit(self.peer)
            self.stopped(self.peer)
            live = self.reader.read(CASE)
            assert (
                self.peer.read(CASE)["id"] == live["id"] == self.head and live["status"] == "ready"
            )
            self.collision = True
        n = int(handler.headers["Content-Length"])
        assert 1 <= n <= 30000 and handler.path == "/v1/chat/completions"
        raw = handler.rfile.read(n)
        assert len(raw) == n and not handler.headers.get("Authorization")
        self.tick("verify_begin")
        request = json.loads(raw.decode("utf8"), object_pairs_hook=unique)
        assert request.get("stream") and not request.get("tools")
        check_messages(self.target, request["messages"])
        body = request["messages"][1]["content"]
        evidence, tail = body.rsplit("\n\nQuestion: ", 1)
        assert tail.startswith(QUESTION)
        self.exposure = len(evidence.encode())
        assert self.exposure == self.target[2]
        self.receipt = "confirmed"
        self.tick("verified")
        if self.mode == "stop_first":
            # A redundant stop cannot move the original upper bound past receipt.
            self.commit(self.reader)
            assert self.confirm(self.reader) == stamp
            self.retried = True
            self.tick("retry_confirmed")
        elif self.mode == "receipt_first":
            self.stop()
        elif self.mode in ("overlap_early", "overlap_late"):
            if self.mode == "overlap_late":
                self.commit(self.reader)
            self.stopped(self.reader)
        elif self.mode == "provider_error":
            self.tick("injected_error")
        if self.mode not in ("clean", "other_store", "after_call"):
            return None
        assert self.reader.read(CASE)["status"] == "ready"
        return raw


class Observer(Provider):
    def do_POST(self):
        tape = self.server.tape
        raw = tape.observe(self)
        if raw is None:
            tape.dropped = True
            self.send_error(422, "local control withheld")
            return
        original = self.rfile
        try:
            self.rfile = BytesIO(raw)
            super().do_POST()
        finally:
            self.rfile = original


class AtEntry:
    def __init__(self, llm, tape):
        self.llm = llm
        self.tape = tape

    def __call__(self, text, **opts):
        t = self.tape
        assert text.encode() == frame(*t.target[:2]) and t.receipt == "confirmed"
        assert opts["max_tokens"] == 1 and t.calls == 0
        t.calls += 1
        t.tick("model_entry")
        result = self.llm(text, **opts)
        t.input_tokens = result["usage"]["prompt_tokens"]
        t.output_tokens = result["usage"]["completion_tokens"]
        t.tick("model_return")
        return result


def dispatch(tape, host, llm):
    llm.reset()
    llm._ctx.kv_cache_clear()
    llm.set_seed(20261221)
    with HTTPServer(("127.0.0.1", 0), Observer) as srv:
        srv.active = None
        srv.system_prompt = SYSTEM
        srv.max_output = 1
        srv.model = AtEntry(llm, tape)
        srv.reset_model = False
        srv.tape = tape
        worker = Thread(target=srv.serve_forever, daemon=True)
        worker.start()
        try:
            tape.tick("dispatch")
            try:
                result = ask(host / "a0lite/__main__.py", srv, tape.target[1].decode())
            except (RuntimeError, AssertionError):
                if not tape.dropped:
                    raise RuntimeError("unexpected local request failure") from None
                result = None
        finally:
            srv.shutdown()
            worker.join()
    assert tape.requests == 1 and tape.dropped is (result is None)
    assert tape.calls == int(result is not None)
    return result


def run(repo, host, model, tmp):
    assert clean(repo) == REPAIRED and clean(host) == REV
    cli, ledger = build(repo)
    llm = loadmodel(model, 2)
    proof = observe(CASE, repo, cli)
    assert proof["ok"] and proof["observed"] == "regular_ignored"
    trial = tmp / "trial"

    def initialize(name):
        r = Reader(ledger, repo, tmp / name, host)
        assert r.run("init")["format"] == 2
        if not trial.exists():
            write_trial(r, proof, trial, "fixture", None, reviewed=True)
        key = r.record(trial)
        r.approve(trial, CASE, key, "fixture")
        assert r.read(CASE)["status"] == "ready"
        return r, key

    # One real public observation, independently filed in disposable stores.
    peer, same_id = initialize("peer")
    controls = []
    for mode in MODES:
        r, head = initialize(mode)
        assert head == same_id
        row, packet = gate(r, CASE)
        assert packet and row["id"] == head
        visible = eligible(packet, "current")
        prompt, count = prompt_data(visible, QUESTION)
        tokens = length(llm, SYSTEM, prompt)
        assert 1 <= count <= 6000 and 1 <= tokens <= 2047
        tape = Trial(mode, r, peer, head, (SYSTEM.encode(), prompt.encode(), count))
        tape.tick("ready")
        if mode == "before_dispatch":
            tape.stop()
        latest, _ = gate(r, CASE)
        sent = latest == row
        assert sent == (mode != "before_dispatch")
        result = dispatch(tape, host, llm) if sent else None
        if mode == "after_call":
            tape.stop()
        final, allowed = gate(r, CASE)
        same = final == row
        tape.tick("final_same" if same else "final_blocked")
        assert same or (not allowed and final["status"] == "suspended" and final["id"] == head)
        assert result is None or (tape.input_tokens == tokens and tape.output_tokens <= 1)
        if result and same:
            shown = bool(extract(eligible(allowed, "current"), result["response"].strip()))
            state = "available" if shown else "no_selection"
        else:
            shown = False
            state = "suppressed" if sent else "withheld"
        assert not shown or mode in ("clean", "other_store")
        if not same:
            assert r.read(CASE)["status"] == "suspended" and not shown
        controls.append(
            {
                "case": mode,
                "head": head,
                "context": tag(row["context"].encode()),
                "events": tape.events,
                "requests": tape.requests,
                "receipt": tape.receipt,
                "evidence_bytes": tape.exposure,
                "calls": tape.calls,
                "input_tokens": tape.input_tokens,
                "output_tokens": tape.output_tokens,
                "status": state,
                "shown": shown,
                "final_same": same,
                "checked_retry": tape.retried,
                "checked_peer": tape.collision,
                "checked_denial": tape.denied,
            }
        )
        print(mode, tape.receipt, tape.exposure, tape.calls, state, file=sys.stderr, flush=True)
    assert clean(repo) == REPAIRED and clean(host) == REV
    files = [HERE / "probe.py", HERE.parents[1] / "review-r09/checks/guard.py"]
    files.extend(
        X / f
        for f in (
            "isolated.py",
            "capture.py",
            "handoff.py",
            "quote_reader.py",
            "recipient.py",
            "handoff_test.py",
        )
    )
    return {
        "source": REPAIRED,
        "host": REV,
        "model": MODEL,
        "key": CASE,
        "probe": proof["probe"],
        "instruments": {x.name: tag(x.read_bytes()) for x in files},
        "cases": controls,
    }


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    for name in ("repo", "host", "gguf"):
        parser.add_argument("--" + name, type=Path, required=True)
    a = parser.parse_args()
    with TemporaryDirectory(prefix="tree-ring-order-") as temp:
        x = run(
            a.repo.resolve(strict=True),
            a.host.resolve(strict=True),
            a.gguf.resolve(strict=True),
            Path(temp),
        )
    print(json.dumps(x, sort_keys=True, indent=2))
