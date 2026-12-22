"""Observe the point at which a real stop can block a fresh turn. Public temporary ledger only."""

import argparse
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from unittest.mock import patch

import quote_reader as handoff
from capture import Reader, build, clean, dump, observe, sha256, write_trial
from cutoff_probe import REPAIRED
from handoff_test import CASE, QUESTION
from isolated import MODEL, REV, Provider, loadmodel


def code():
    return {
        k: sha256(Path(__file__).with_name(k))
        for k in (
            "quote_timing.py",
            "quote_reader.py",
            "recipient.py",
            "handoff.py",
            "isolated.py",
            "handoff_test.py",
        )
    }


def run(repo, host, model, folder):
    assert clean(repo) == REPAIRED and clean(host) == REV
    cli, ledger = build(repo)
    r = Reader(ledger, repo, folder / "drafts", host)
    assert r.run("init")["format"] == 2
    output = []
    events = []
    requests = []
    base = loadmodel(model, 2)
    mode = None
    ident = None

    def stop():
        r.run(
            "suspend",
            "--lesson",
            CASE,
            "--expected",
            ident,
            "--by",
            "fixture",
            "--reason",
            "safety",
        )
        assert r.read(CASE)["status"] == "suspended"
        events.append("stop_committed")

    def record(name, previous):
        path = folder / name
        obs = observe(CASE, repo, cli)
        assert obs["ok"]
        write_trial(r, obs, path, "fixture", previous, reviewed=True)
        key = r.record(path)
        r.approve(path, CASE, key, "fixture")
        assert r.read(CASE)["status"] == "ready"
        return key

    class Counter(Provider):
        def do_POST(self):
            requests.append(1)
            events.append("request_received")
            super().do_POST()

    class Proxy:
        def __getattr__(self, name):
            return getattr(base, name)

        def __call__(self, *args, **kwargs):
            # Provider already checked the exact request body before calling the local model.
            events.append("prompt_parsed")
            if mode == "during":
                stop()
            result = base(*args, **kwargs)
            events.append("generated")
            return result

    def use_model(*args, **kwargs):
        if mode == "before":
            stop()
        return Proxy()

    def turn(stage, expected, limit=2048):
        events.clear()
        before = len(requests)
        res = handoff.answer(r, CASE, QUESTION, model, max_tokens=limit)
        count = len(requests) - before
        if expected == "ready":
            assert res["status"] in ("ready", "no_selection")
            expected = res["status"]
            assert res["prompt_tokens"] + 1 == limit
        assert "model_answer" not in res
        assert res["status"] == expected and count == res["model_calls"]
        assert (res["context_bytes"] > 0) == bool(count)
        if expected == "ready":
            assert res["quotes"] and res["prompt_tokens"] + 1 == limit
        else:
            assert all(
                k not in res for k in ("observed", "quotes", "explanation", "guidance")
            )
        output.append(
            dict(
                stage=stage,
                status=expected,
                limit=limit,
                requests=count,
                evidence_bytes=res["context_bytes"],
                shown="quotes" in res,
                events=list(events),
                prompt_tokens=res.get("prompt_tokens"),
                required=res.get("required_tokens"),
            )
        )
        print(
            stage, expected, "requests", count, "shown", output[-1]["shown"], flush=True
        )
        return res

    ident = record("first", None)
    with (
        patch.object(handoff, "Provider", Counter),
        patch.object(handoff, "loadmodel", use_model),
    ):
        need = turn("Measure budget", "token_budget", 1)["required_tokens"]
        turn("One token short", "token_budget", need - 1)
        turn("Exact budget", "ready", need)
        mode = "before"
        turn("Stop between reads", "changed_before_delivery")
        turn("Later request", "suspended")
        ident = record("fresh", ident)
        mode = "during"
        turn("Stop after receipt", "changed_after_delivery")
        turn("After in-flight stop", "suspended")
    assert clean(repo) == REPAIRED and clean(host) == REV
    return {
        "case": CASE,
        "subject": REPAIRED,
        "model": MODEL,
        "host": REV,
        "scripts": code(),
        "turns": output,
        "run": datetime.now(timezone.utc).isoformat(),
    }


def audit(result):
    assert result["scripts"] == code()
    assert (
        result["subject"] == REPAIRED
        and result["model"] == MODEL
        and result["host"] == REV
    )
    turns = result["turns"]
    assert [t["requests"] for t in turns] == [0, 0, 1, 0, 0, 1, 0]
    assert turns[2]["status"] in ("ready", "no_selection")
    assert [t["status"] for t in turns] == [
        "token_budget",
        "token_budget",
        turns[2]["status"],
        "changed_before_delivery",
        "suspended",
        "changed_after_delivery",
        "suspended",
    ]
    assert [t["shown"] for t in turns] == [
        False,
        False,
        turns[2]["status"] == "ready",
        False,
        False,
        False,
        False,
    ]
    assert (
        turns[0]["required"]
        == turns[1]["required"]
        == turns[1]["limit"] + 1
        == turns[2]["limit"]
        == turns[2]["prompt_tokens"] + 1
    )
    assert turns[2]["events"] == ["request_received", "prompt_parsed", "generated"]
    assert turns[3]["events"] == ["stop_committed"]
    assert turns[5]["events"] == [
        "request_received",
        "prompt_parsed",
        "stop_committed",
        "generated",
    ]
    assert turns[5]["evidence_bytes"] == turns[2]["evidence_bytes"] > 0
    assert all((t["requests"] == 1) == (t["evidence_bytes"] > 0) for t in turns)
    return len(turns)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("enable assertions")
    p = argparse.ArgumentParser(description=__doc__)
    for arg in ("repo", "host", "gguf", "out"):
        p.add_argument("--" + arg, type=Path, required=True)
    a = p.parse_args()
    if a.out.exists():
        raise FileExistsError(a.out)
    with tempfile.TemporaryDirectory() as folder:
        data = run(a.repo.resolve(), a.host.resolve(), a.gguf.resolve(), Path(folder))
        print("Verified", audit(data))
        dump(a.out, data)
