"""Pinned tokenizer and real CLI boundaries on disposable, synthetic records only."""

import argparse
import json
import tempfile
from pathlib import Path

from check_ledger import Fixture, hold, sha256, validate
from isolated import loadmodel
from quote_reader import SYSTEM, prompt_data
from recipient import length


def repeat_value(encoded):
    # A quote is one byte in the field and two after JSON escaping.
    return '"' * (encoded // 2) + "x" * (encoded % 2)


def packet_check(f):
    r = f.r
    key = "finder"
    earlier = f.make(
        key,
        result="failed",
        guide=None,
        observed="é" + "x" * 450,
        tried="q" * 390,
        source="s" * 195,
        why="h" * 475,
        basis="hypothesis",
    )
    old = r.record(earlier)
    limits = {"source": 200, "observed": 480, "tried": 400, "why": 480, "guidance": 480}
    initial = {k: "x" for k in limits}
    draft = f.make(key, old, basis="hypothesis", **initial)
    latest = r.record(draft)
    r.approve(draft, key, latest, "reviewer", old)
    row = r.read(key)
    template = validate(row, key, f.repo, None)
    fixed = row["used_bytes"] - len(initial)
    results = []
    for target in (6000, 6001):
        for attempt in range(6):
            extra = target - fixed - len(limits)
            fields = {}
            for name, cap in limits.items():
                take = min(2 * cap - 1, extra)
                fields[name] = repeat_value(take + 1)
                extra -= take
            assert extra == 0
            draft = f.make(key, latest, basis="hypothesis", **fields)
            latest = r.record(draft)
            r.approve(draft, key, latest, "reviewer", old)
            row = r.read(key)
            # Independently reconstruct the size, including variable time precision.
            head = r.run("history", "--lesson", key)["attempts"][0]["entry"]
            t = head["evidence"]["trial"]
            packet = json.loads(json.dumps(template))
            current = packet["current"]
            current.update(
                {
                    k: t[k]
                    for k in [
                        "source",
                        "observed",
                        "tried",
                        "why",
                        "observed_at",
                        "receipt",
                    ]
                }
            )
            current.update(id=latest, recorded_at=head["recorded_at"])
            packet.update(
                guidance=t["guidance"],
                reviewed_at=head["approval"]["at"],
                review_due=row["review_due"],
            )
            text = json.dumps(
                packet, ensure_ascii=False, sort_keys=True, separators=(",", ":")
            )
            if len(text.encode()) != target:
                continue
            assert len(text) < target
            if target == 6000:
                assert (
                    row["status"] == "ready"
                    and row["used_bytes"] == target
                    and text == row["context"]
                )
                assert validate(row, key, f.repo, None) == packet
                hold(r.run("recall", "--lesson", key, "--bytes", "5999"), "over_budget")
            else:
                hold(row, "over_budget")
                hold(r.run("recall", "--lesson", key, "--bytes", "6001"), "over_budget")
            results.append([target, row["status"], row["used_bytes"]])
            break
        else:
            raise AssertionError("Unable to fix timestamp precision")
    return results


def tokenizer(model):
    m = loadmodel(model, 2)
    letters = {k: m.tokenize(k.encode(), add_bos=False, special=True) for k in "ABCD"}
    assert all(len(v) == 1 for v in letters.values()) and m.n_ctx() == 2048
    # Tokenizer-only exercise of the reader's formatted-input counting function.
    # Deliberately long strings isolate the token ceiling from all other gates.
    note = {
        "revision": "b" * 40,
        "observed": "",
        "tried": "Read the test file",
        "why": None,
    }
    results = []
    for goal in (2048, 2049):
        n = 1650
        for _ in range(4):
            note["observed"] = "x" + " x" * n
            prompt, size = prompt_data([("current", note)], "Which result?")
            needed = length(m, SYSTEM, prompt) + 1
            if needed == goal:
                assert size < 6000
                results.append([needed - 1, 1, needed <= m.n_ctx()])
                break
            n += goal - needed
        else:
            raise AssertionError("Unable to construct token boundary")
    assert results == [[2047, 1, True], [2048, 1, False]]
    return {
        "one_token_ids": letters,
        "formatted_input_reply_and_fit": results,
        "model_calls": 0,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--binary", type=Path, required=True)
    parser.add_argument("--gguf", type=Path, required=True)
    args = parser.parse_args()
    binary = args.binary.resolve(strict=True)
    assert (
        sha256(binary)
        == "59cfe3d28e6617b29f430b1313b3630339c75d629d8a666a1defe47812fbb454"
    )
    with tempfile.TemporaryDirectory() as tmp:
        data = packet_check(Fixture(Path(tmp), binary))
    print(
        json.dumps(
            {
                "complete_packet_status_and_bytes": data,
                "tokenizer": tokenizer(args.gguf),
            },
            indent=2,
        )
    )
