"""Separate the two archived suites from new, deliberately interleaved local controls."""

import json
import re
import sys

from ordering import HERE, PRIOR, classify, digest, summarize, v1

ROOT = HERE.parents[1]
X = ROOT / "lessons/experiments"
sys.path.insert(0, str(X))
import quote_timing
from cutoff_probe import REPAIRED
from isolated import MODEL, REV

HISTORY = ROOT / "lessons/results"
SAVED = HERE / "observed"
HASHES = {
    "quote_delivery.json": "b0b424a043a2a7e8feb53c7598996d69e3bf08fd1fb552428306e9aad58ab819",
    "quote_inflight.json": "914f63de123639a2e539d65d3c31d2d2abc9f3185d522caf36b54f6e107675c8",
}
CHECKS = {
    "clean": (
        "ready dispatch headers verify_begin verified model_entry model_return final_same",
        "no_stop_observed",
    ),
    "before_dispatch": ("ready stop_begin stop_confirmed final_blocked", "no_delivery"),
    "headers_only": ("ready dispatch headers final_same", "delivery_unknown"),
    "stop_first": (
        "ready dispatch headers stop_begin stop_confirmed verify_begin verified retry_confirmed final_blocked",
        "stop_first",
    ),
    "receipt_first": (
        "ready dispatch headers verify_begin verified stop_begin stop_confirmed final_blocked",
        "receipt_first",
    ),
    "overlap_early": (
        "ready dispatch headers stop_begin verify_begin verified stop_confirmed final_blocked",
        "order_unknown",
    ),
    "overlap_late": (
        "ready dispatch headers stop_begin verify_begin verified stop_confirmed final_blocked",
        "order_unknown",
    ),
    "wrong_head": (
        "ready dispatch headers stop_attempt stop_failed verify_begin verified final_same",
        "order_unknown",
    ),
    "other_store": (
        "ready dispatch headers peer_begin peer_confirmed verify_begin verified model_entry model_return final_same",
        "no_stop_observed",
    ),
    "provider_error": (
        "ready dispatch headers verify_begin verified injected_error final_same",
        "no_stop_observed",
    ),
    "after_call": (
        "ready dispatch headers verify_begin verified model_entry model_return stop_begin stop_confirmed final_blocked",
        "receipt_first",
    ),
}


def read(path):
    return json.loads(
        path.read_bytes().decode(),
        object_pairs_hook=v1.unique,
        parse_int=v1.number,
        parse_constant=v1.invalid,
        parse_float=v1.invalid,
    )


def same(a, b):
    assert json.dumps(a, sort_keys=True) == json.dumps(b, sort_keys=True)


def archive(path):
    for name, expected in HASHES.items():
        assert digest((HISTORY / name).read_bytes()) == expected
    historical = read(HISTORY / "quote_delivery.json")
    earlier = read(HISTORY / "quote_inflight.json")
    delivery = read(path / "delivery.json")
    timing = read(path / "timing.json")
    for source in (historical, delivery):
        assert set(source) == {"turns", "reader", "requests", "revision", "probe_case"}
        assert (
            source["reader"] == "quote"
            and source["revision"] == REPAIRED
            and source["probe_case"] == "finder"
        )
        rows = source["turns"]
        assert len(rows) == 14 and len({x["run"] for x in rows}) == 14
        assert all(re.fullmatch("[0-9a-f-]{36}", x["run"]) for x in rows)
        first, second, marker = (rows[n]["trial"] for n in (1, 11, 13))
        assert len({first, second, marker}) == 3
        assert all(re.fullmatch("[0-9a-f]{64}", s) for s in (first, second, marker))
        assert [i["trial"] for i in rows] == [None] + [first] * 10 + [second] * 2 + [marker]
        changed = rows[7]["checkout"]
        assert changed != REPAIRED and re.fullmatch("[0-9a-f]{40}", changed)
        assert [i["checkout"] for i in rows] == [REPAIRED] * 7 + [changed] * 3 + [REPAIRED] * 4
        assert sum(i["provider_requests"] for i in rows) == source["requests"] == 2
        assert [i["stage"] for i in rows if i["provider_requests"]] == [
            "Reviewed result",
            "New review",
        ]
    omit = {"checkout", "run", "trial"}
    for a, b in zip(historical["turns"], delivery["turns"], strict=True):
        assert a["run"] != b["run"]
        same(
            {k: v for k, v in a.items() if k not in omit},
            {k: v for k, v in b.items() if k not in omit},
        )
    assert earlier["run"] != timing["run"]
    assert quote_timing.audit(earlier) == quote_timing.audit(timing) == 7
    same(
        {k: v for k, v in earlier.items() if k != "run"},
        {k: v for k, v in timing.items() if k != "run"},
    )
    result = {}
    for suite, source, field, size in (
        ("delivery", delivery, "provider_requests", "bytes"),
        ("timing", timing, "requests", "evidence_bytes"),
    ):
        turns = source["turns"]
        reached = [i for i in turns if i[field]]
        assert len(reached) == sum(i[field] for i in turns) == 2
        assert all((x[size], x["prompt_tokens"]) == (386, 202) for x in reached)
        assert all(x[size] == 0 for x in turns if not x[field])
        result[suite] = {
            "cases": len(turns),
            "requests": len(reached),
            "stages": [i["stage"] for i in reached],
            "bytes": sum(x[size] for x in turns),
            "shown": sum(x.get("shown", x["status"] == "ready") for x in turns),
            "suppressed": sum(x["status"] == "changed_after_delivery" for x in turns),
        }
    assert result["timing"]["stages"] == ["Exact budget", "Stop after receipt"]
    assert result["timing"]["shown"] == 1 and result["delivery"]["shown"] == 2
    assert result["timing"]["suppressed"] == 1 and result["delivery"]["suppressed"] == 0
    return result


def analyze(event):
    """Classify the actual observable bounds. Mode names cannot supply a hidden order."""
    events = event["events"]

    def interval(begin, end):
        if end not in events:
            return None
        return {
            "begin": events.index(begin) + 1,
            "end": events.index(end) + 1,
            "scope": event["context"],
        }

    receipt = event["receipt"]
    coverage = "outside"
    body = stop = None
    if receipt == "confirmed" and event["evidence_bytes"] > 0:
        coverage = "partial" if "stop_failed" in events else "complete"
        body = interval("verify_begin", "verified")
        stop = interval("stop_begin", "stop_confirmed")
    bucket = classify(receipt, event["evidence_bytes"], coverage, body, stop, event["context"])
    return {
        "case": event["case"],
        "class": bucket,
        "bytes": event["evidence_bytes"],
        "calls": event["calls"],
        "suppressed": event["status"] == "suppressed",
        "block_measurement": bucket == "stop_first",
        "release_violation": False,
    }


def observed(path):
    sample = read(path / "probe.json")
    assert set(sample) == {"source", "host", "model", "key", "probe", "instruments", "cases"}
    assert sample["source"] == REPAIRED and sample["model"] == MODEL and sample["host"] == REV
    assert (
        sample["key"] == "finder"
        and sample["probe"] == read(HISTORY / "quote_delivery.json")["turns"][0]["probe"]
    )
    src = [HERE / "probe.py", PRIOR / "guard.py"] + [
        X / f
        for f in (
            "isolated.py",
            "capture.py",
            "handoff.py",
            "quote_reader.py",
            "recipient.py",
            "handoff_test.py",
        )
    ]
    assert sample["instruments"] == {p.name: digest(p.read_bytes()) for p in src}
    rows = sample["cases"]
    assert [x["case"] for x in rows] == list(CHECKS)
    assert len({x["head"] for x in rows}) == 1
    assert len({x["context"] for x in rows}) == len(CHECKS)
    results = []
    for row in rows:
        mode = row["case"]
        events, expected = CHECKS[mode]
        assert set(row) == {
            "case",
            "head",
            "context",
            "events",
            "requests",
            "receipt",
            "evidence_bytes",
            "calls",
            "input_tokens",
            "output_tokens",
            "status",
            "shown",
            "final_same",
            "checked_retry",
            "checked_peer",
            "checked_denial",
        }
        assert all(re.fullmatch("[0-9a-f]{64}", row[k]) for k in ("head", "context"))
        assert row["events"] == events.split()
        calls = int("model_entry" in row["events"])
        receipt = {"before_dispatch": "none", "headers_only": "unknown"}.get(mode, "confirmed")
        assert (
            row["receipt"] == receipt
            and row["evidence_bytes"] == {"unknown": None, "none": 0, "confirmed": 386}[receipt]
        )
        for key in ("requests", "input_tokens", "output_tokens", "calls"):
            assert type(row[key]) is int
        assert row["requests"] == int("headers" in row["events"])
        assert (row["calls"], row["input_tokens"], row["output_tokens"]) == (
            calls,
            202 * calls,
            calls,
        )
        assert row["final_same"] is ("final_same" in row["events"])
        assert row["checked_retry"] is (mode == "stop_first")
        assert row["checked_peer"] is (mode == "other_store")
        assert row["checked_denial"] is (mode == "wrong_head")
        assert row["shown"] is (mode in ("clean", "other_store"))
        assert row["status"] == (
            "available" if row["shown"] else "suppressed" if row["requests"] else "withheld"
        )
        r = analyze(row)
        assert r["class"] == expected
        results.append(r)

    # Opposite provable orders give the same ordinary summary. Both instrumented
    # overlap schedules even have the same sequence of retained markers.
    def strip(x, except_events=False):
        remove = {"case", "context", "checked_retry"}
        if not except_events:
            remove.add("events")
        return {k: v for k, v in x.items() if k not in remove}

    same(strip(rows[3]), strip(rows[4]))
    same(strip(rows[5], True), strip(rows[6], True))
    report = summarize(results)
    assert report["stale_fraction"] == [1, 9] and report["unknown_byte_counts"] == 1
    assert (
        report["attempts"] == 11 and report["stale_bytes"] == 386 and report["known_bytes"] == 3474
    )
    assert report["known_calls"] == 3 and report["suppressed"] == 8
    return {
        "cases": results,
        "totals": report,
        "requests": sum(x["requests"] for x in rows),
        "input_tokens": sum(x["input_tokens"] for x in rows),
        "output_tokens": sum(x["output_tokens"] for x in rows),
    }
