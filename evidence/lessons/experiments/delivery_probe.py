"""Trace provider requests around a real stop, invalid receipt, rollback and new review.

The test intercepts HTTP request counts in the local provider. The output has
no prompt, response, explanation, receipt content, credential or local path.
"""

import argparse
import subprocess
import tempfile
import uuid
from pathlib import Path
from unittest.mock import patch

import handoff as free_reader
import quote_reader
from capture import Reader, clean, dump, git, observe, probes, write_trial
from cutoff_probe import REPAIRED
from handoff_test import CASE, QUESTION
from isolated import REV, Provider
from stress import build, commit


class Count(Provider):
    requests = 0

    def do_POST(self):
        Count.requests += 1
        super().do_POST()


def exercise(args, tmp, handoff):
    repo = tmp / "work"
    subprocess.run(
        [
            "git",
            "clone",
            "-q",
            "--no-local",
            "--no-checkout",
            args.repo.resolve(),
            repo,
        ],
        check=True,
    )
    git(repo, "switch", "--detach", "-q", REPAIRED)
    assert clean(repo) == REPAIRED
    home = tmp / "state"

    def restart():
        return Reader(args.ledger.resolve(), repo, home, args.host.resolve())

    reader = restart()
    assert reader.run("init")["format"] == 2
    logs = []

    def probe(label, status, which="current", bad=None):
        before = Count.requests
        row = reader.read(CASE)
        try:
            if bad is not None:
                with patch.object(reader, "read", return_value=bad):
                    data = handoff.answer(
                        reader, CASE, QUESTION, args.gguf, which=which
                    )
            else:
                data = handoff.answer(reader, CASE, QUESTION, args.gguf, which=which)
        except AssertionError:
            if bad is None:
                raise
            data = {"status": "invalid_envelope", "context_bytes": 0, "model_calls": 0}
        delta = Count.requests - before
        assert data["status"] == status and delta == data["model_calls"] == int(
            status == "ready"
        ), (status, delta, data["status"])
        if status == "ready":
            assert data["reader_host"] == REV
            if handoff is quote_reader:
                assert "model_answer" not in data
                assert data["quotes"] and data["quotes"][0]["id"] == row["id"]
                assert data["output_tokens"] <= 1
            else:
                assert data["observed"] and data["model_answer"]
            assert data["context_bytes"] > 0
        else:
            assert (
                not data["context_bytes"]
                and "model_answer" not in data
                and "observed" not in data
                and "quotes" not in data
            )
        meta = dict(
            run=str(uuid.uuid4()),
            stage=label,
            case=CASE,
            policy="exact",
            selection=which,
            trial=row.get("id"),
            status=status,
            checkout=clean(repo),
            reader_host=REV,
            probe=probes(CASE),
            provider_requests=delta,
            bytes=data["context_bytes"],
            prompt_tokens=data.get("prompt_tokens", 0),
        )
        logs.append(meta)
        print(label, status, delta, flush=True)

    def capture(name, previous=None):
        block = tmp / name
        report = observe(CASE, repo, build(repo, args.cache.resolve()))
        assert report["ok"] and report["observed"] == "regular_ignored"
        write_trial(reader, report, block, "fixture", previous, reviewed=True)
        return reader.record(block), block

    probe("No record", "missing")
    first, path = capture("before")
    probe("Pending", "pending_review")
    reader.approve(path, CASE, first, "fixture")
    probe("Reviewed result", "ready")
    probe("No approved contrast", "no_reviewed_contrast", "past")
    good = reader.read(CASE)
    probe("Wrong case in response", "invalid_envelope", bad=dict(good, lesson="other"))
    probe("Mismatched context length", "invalid_envelope", bad=dict(good, used_bytes=0))
    probe(
        "Refusal with leftover text",
        "invalid_envelope",
        bad=dict(good, status="changed_inputs"),
    )
    watched = repo / "crates/tree-ring-memory-cli/src/activation/manifest.rs"
    with watched.open("a") as f:
        f.write("\n// Recheck fixture.\n")
    commit(repo, "Inspect a change")
    probe("Input changed", "changed_inputs")
    reader.run(
        "suspend",
        "--lesson",
        CASE,
        "--expected",
        first,
        "--by",
        "operator",
        "--reason",
        "safety",
    )
    probe("Stop persisted", "suspended")
    try:
        reader.run("record", "--proof", tmp / "absent.json", body={"lesson": CASE})
    except RuntimeError as err:
        assert "invalid trial JSON" in str(err)
    else:
        raise AssertionError("unexpected record success")
    probe("Record failed", "suspended")
    git(repo, "switch", "--detach", "-q", REPAIRED)
    reader = restart()
    probe("Restart on original commit", "suspended")
    assert not reader.read(CASE, allow=True)["context"]
    new, path = capture("after", first)
    probe("New measurement", "pending_review")
    reader.approve(path, CASE, new, "fixture")
    probe("New review", "ready")
    reader.run("withdraw", "--lesson", CASE, "--expected", new)
    probe("Withdrawn", "withdrawn")
    return dict(probe_case=CASE, revision=REPAIRED, turns=logs, requests=Count.requests)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("enable assertions")
    p = argparse.ArgumentParser(description=__doc__)
    for field in ["repo", "ledger", "host", "gguf", "cache", "out"]:
        p.add_argument("--" + field, type=Path, required=True)
    p.add_argument("--reader", choices=("quote", "free"), default="quote")
    a = p.parse_args()
    if a.out.exists():
        raise FileExistsError(a.out)
    handoff = quote_reader if a.reader == "quote" else free_reader
    with tempfile.TemporaryDirectory() as td, patch.object(handoff, "Provider", Count):
        events = exercise(a, Path(td).resolve(), handoff)
        assert events["requests"] == 2 and len(events["turns"]) == 14
        events["reader"] = a.reader
        dump(a.out, events)
