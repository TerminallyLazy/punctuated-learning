"""Test instrumentation for one isolated turn. Never install these shims on a real store."""

import json
import os
import runpy
import subprocess
import sys
from pathlib import Path

LOG = Path(os.environ["STEPS"])


def log(event, **data):
    with LOG.open("a") as f:
        print(json.dumps(dict(event=event, **data)), file=f)


def ledger(args):
    # Reader.read() has exactly one strict shape. No alternate command is forwarded.
    env = os.environ
    flags = ["--repo", env["TRM_REPO"], "--store", env["TRM_STORE"]]
    if env["TRM_HOST"]:
        flags += ["--a0lite", env["TRM_HOST"]]
    assert args == flags + ["recall", "--lesson", env["KEY"]]
    count = sum(json.loads(s)["event"] == "read" for s in LOG.read_text().splitlines()) + 1
    mode = env["INTERVENTION"]
    binary = env["REAL_LEDGER"]
    if (mode, count) in {("before", 2), ("after", 3)}:
        raw = subprocess.check_output(
            [
                binary,
                *flags,
                "suspend",
                "--lesson",
                env["KEY"],
                "--expected",
                env["ID"],
                "--by",
                "fixture",
                "--reason",
                "safety",
            ]
        )
        assert json.loads(raw) == {"id": env["ID"], "status": "suspended"}
        log("suspend", id=env["ID"])
    if mode == "error" and count == 3:
        # Simulate loss of the companion. No invented successful ledger response.
        log("unavailable")
        return 71
    data = subprocess.check_output([binary, *args])
    row = json.loads(data)
    assert row["lesson"] == env["KEY"] and row["id"] == env["ID"]
    n = len(row["context"].encode())
    assert n == row["used_bytes"] and bool(n) == (row["status"] == "ready")
    log("read", status=row["status"], bytes=n, id=row["id"])
    sys.stdout.buffer.write(data)
    return 0


def reader(args):
    assert args[0] == "-B"
    source = Path(args[1])
    assert source == Path(os.environ["LIVE"]).parent / "experiments/quote_reader.py"
    sys.path.insert(0, str(source.parent))
    import isolated

    log("reader")
    original = isolated.loadmodel

    class Server(isolated.Provider):
        def do_POST(self):
            assert self.server.active is not None
            log("request")
            super().do_POST()

    def build(*a, **kw):
        model = original(*a, **kw)

        class Meter:
            def __getattr__(self, name):
                return getattr(model, name)

            def reset(self):
                # The pinned Provider checks messages, streaming and absence of tools first.
                log("receipt")
                model.reset()

            def __call__(self, prompt, **options):
                # Only this public fixture's eligible fields, question and system instruction.
                expected = Path(os.environ["EXPECTED"]).read_text()
                assert prompt == expected and os.environ["TRM_STORE"] not in prompt
                assert options["max_tokens"] == 1
                log("entry")
                reply = model(prompt, **options)
                text = reply["choices"][0]["text"].strip()
                field = {"A": "observed", "B": "tried", "C": "why", "D": "abstain"}.get(
                    text, "other"
                )
                log("returned", selection=field, usage=reply["usage"])
                return reply

        return Meter()

    isolated.Provider = Server
    isolated.loadmodel = build
    sys.argv = args[1:]
    runpy.run_path(str(source), run_name="__main__")
    raise RuntimeError("the reader did not return an exit status")


if __name__ == "__main__":
    assert __debug__ and sys.argv[1] in {"ledger", "reader"}
    raise SystemExit((ledger if sys.argv[1] == "ledger" else reader)(sys.argv[2:]))
