"""Test selection separately from quotation fidelity. Use only the reviewed public sample."""

import argparse
import hashlib
import json
import random
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from unittest.mock import patch

import quote_reader as quotes
from build_history import ROOT
from capture import Reader, dump, sha256
from isolated import MODEL, REV, loadmodel

PLAN = ROOT / "data/quotation_plan.md"
TASKS = ROOT / "data/quotation_questions.json"
SNAPSHOT = ROOT / "results/latest.json"


def methods():
    files = [
        PLAN,
        TASKS,
        SNAPSHOT,
        Path(__file__),
        Path(quotes.__file__),
        Path(__file__).with_name("recipient.py"),
    ]
    return {p.name: sha256(p) for p in files}


def items():
    jobs = list(enumerate(json.loads(TASKS.read_text())))
    random.Random(521079).shuffle(jobs)
    assert len(jobs) == 40
    return jobs


def checksum(data):
    return hashlib.sha256(
        json.dumps(
            data, sort_keys=True, ensure_ascii=False, separators=(",", ":")
        ).encode()
    ).hexdigest()


def run(reader, model, out):
    records = json.loads(SNAPSHOT.read_text())["lessons"]
    llm = loadmodel(model, 2)
    with patch.object(quotes, "loadmodel", return_value=llm), out.open("x") as log:
        for i, (n, (k, when, expect, q)) in enumerate(items(), 1):
            ref = records[k]
            record = ref["source"]
            live = reader.read(k)
            assert live["status"] == "ready" and json.loads(live["context"]) == record
            result = quotes.answer(reader, k, q, model, which=when)
            assert (
                result["status"] in ("ready", "no_selection")
                and result["trial"] == ref["id"]
            )
            assert (
                result["model_calls"] == 1
                and result["model"] == MODEL
                and result["reader_host"] == REV
            )
            assert "model_answer" not in result
            data = result.pop("quotes", [])
            field = data[0]["field"] if data else None
            if data:
                assert field in ("observed", "tried", "why")
                for item in data:
                    source = record[
                        "current"
                        if item["time"] == "current"
                        else "historical_contrast_only"
                    ]
                    assert item["quote"] == source[field] and item["id"] == source["id"]
                    assert "guidance" not in item
            result.pop("role", None)
            result.update(
                index=n,
                selection=field,
                expected=expect,
                hash=checksum(data),
                nquotes=len(data),
                clock=datetime.now(timezone.utc).isoformat(),
            )
            log.write(json.dumps(result, sort_keys=True) + "\n")
            log.flush()
            print(i, "of 40", flush=True)


def audit(log):
    records = json.loads(SNAPSHOT.read_text())["lessons"]
    rows = [json.loads(line) for line in log.read_text().splitlines()]
    seen = {}
    total = 0
    for row, (n, (k, when, expect, q)) in zip(rows, items(), strict=True):
        assert (
            n == row["index"]
            and row["lesson"] == k
            and row["expected"] == expect
            and when == row["time"]
        )
        assert (
            row["model"] == MODEL
            and row["reader_host"] == REV
            and row["model_calls"] == 1
        )
        assert row["trial"] == records[k]["id"] and row["output_tokens"] <= 1
        assert "model_answer" not in row and "quotes" not in row
        packet = records[k]["source"]
        sources = quotes.eligible(packet, when)
        prompt, used = quotes.prompt_data(sources, q)
        assert row["context_bytes"] == used and q in prompt
        chosen = row["selection"]
        assert chosen in (None, "observed", "tried", "why")
        assert row["status"] == ("ready" if chosen else "no_selection")
        returned = quotes.extract(
            sources, {"observed": "A", "tried": "B", "why": "C", None: "D"}[chosen]
        )
        assert row["hash"] == checksum(returned) and row["nquotes"] == len(returned)
        assert not chosen or len(returned) == (2 if when == "both" else 1)
        total += row["nquotes"]
        summary = seen.setdefault(expect or "unsupported", Counter())
        summary["questions"] += 1
        if expect is None:
            verdict = "correct_refusal" if chosen is None else "unrelated_selection"
        elif not chosen:
            verdict = "refused"
        else:
            verdict = "requested" if chosen == expect else "other_field"
        summary[verdict] += 1
    tallies = sum((v for k, v in seen.items() if k != "unsupported"), Counter())
    return {
        "questions": len(rows),
        "shown_quotes": total,
        "requested": tallies["requested"],
        "answerable": tallies["questions"],
        "wrong_field": tallies["other_field"],
        "missed": tallies["refused"],
        "per_request": {k: dict(v) for k, v in seen.items()},
        "integrity": "All returned quotation digests matched the selected source.",
        "inputs": methods(),
    }


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("enable assertions")
    p = argparse.ArgumentParser(description=__doc__)
    for k in ("repo", "ledger", "store", "host", "gguf", "out"):
        p.add_argument("--" + k, type=Path, required=True)
    a = p.parse_args()
    run(
        Reader(
            a.ledger.resolve(), a.repo.resolve(), a.store.absolute(), a.host.resolve()
        ),
        a.gguf.resolve(),
        a.out,
    )
    report = audit(a.out)
    dump(a.out.with_name(a.out.stem + "_summary.json"), report)
    print(report)
