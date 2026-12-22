"""Additional delivery-order checks for the proposed transfer study.
The caller must independently verify the plan, lesson sources, costs and seal chain.
This reference implementation checks the two logs, never a live ledger.
"""

import json
import re
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
PRIOR = HERE.parents[1] / "review-r09/checks"
sys.path.insert(0, str(PRIOR))
from decisions import decode_line, inspect, v1
from guard import Reject, assign, digest, require

SCHEMA = json.loads((HERE / "delivery-order.schema.json").read_bytes())
assert all(v1.SCHEMA[k] == v for k, v in SCHEMA["$defs"].items())
BUCKETS = (
    "no_delivery",
    "no_evidence",
    "delivery_unknown",
    "wrong_message",
    "stop_first",
    "receipt_first",
    "order_unknown",
    "no_stop_observed",
)


def scope(frozen, ordinal, stores):
    """The input and packet IDs are from the frozen assignment, never the trace."""
    s = assign(frozen, ordinal)
    require(s.arm != "none", "no_assigned_source")
    require(set(stores) == {"team", "solo"} and stores["team"] != stores["solo"], "wrong_stores")
    for k in [s.run, s.proposal, s.id, s.key, stores[s.arm]]:
        require(
            type(k) is str and re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]{0,95}", k), "bad_identity"
        )
    for v in (s.input_digest, *s.packet):
        require(type(v) is str and re.fullmatch(r"[0-9a-f]{64}", v), "bad_source")
    parts = (
        "trm-order-1",
        s.run,
        s.proposal,
        s.id,
        s.input_digest,
        stores[s.arm],
        s.key,
        *s.packet,
    )
    return digest(("\n".join(parts) + "\n").encode("ascii"))


def decode(wire):
    require(
        type(wire) is bytes
        and wire.endswith(b"\n")
        and wire.count(b"\n") == 1
        and not wire.startswith(b"\xef\xbb\xbf")
        and b"\r" not in wire,
        "bad_line",
    )
    try:
        row = json.loads(
            wire[:-1].decode("utf-8"),
            object_pairs_hook=v1.unique,
            parse_int=v1.number,
            parse_float=v1.invalid,
            parse_constant=v1.invalid,
        )
        v1.shape(row, SCHEMA)
    except (ValueError, TypeError, OverflowError, RecursionError):
        raise Reject("bad_schema") from None
    return row


def classify(receipt, exposure, coverage, body, stop, tag):
    """One primary class. Exposure, model entry and suppression remain separate."""
    require(receipt in ("none", "confirmed", "unknown", "mismatch"), "bad_receipt")
    require(coverage in ("outside", "complete", "partial"), "bad_coverage")
    require(exposure is None or type(exposure) is int and 0 <= exposure <= 2147483647, "bad_count")
    if receipt == "confirmed":
        require(exposure is not None and exposure <= 6000, "bad_count")
    if receipt != "confirmed" or exposure == 0:
        require(coverage == "outside" and body is None and stop is None, "out_of_scope")
        if receipt == "none":
            require(exposure == 0, "bad_count")
            return "no_delivery"
        if receipt == "unknown":
            require(exposure is None, "bad_count")
            return "delivery_unknown"
        return "wrong_message" if receipt == "mismatch" else "no_evidence"
    require(coverage != "outside" and tag is not None, "missing_coverage")
    ticks = []
    for event in (body, stop):
        if event is None:
            continue
        require(event["scope"] == tag, "wrong_scope")
        start, end = event["begin"], event["end"]
        require(type(end) is int and 1 <= end <= 2147483647, "bad_end")
        if start is None:
            require(event is stop and coverage == "partial", "missing_start")
        else:
            require(type(start) is int and 1 <= start < end, "bad_interval")
            ticks.append(start)
        ticks.append(end)
    require(len(ticks) == len(set(ticks)), "duplicate_tick")
    if body is None:
        require(coverage == "partial", "missing_body")
        return "order_unknown"
    # A verified stop by this point is sufficient, even without a reliable start.
    if stop and stop["end"] < body["begin"]:
        return "stop_first"
    if coverage != "complete":
        return "order_unknown"
    if not stop:
        return "no_stop_observed"
    if body["end"] < stop["begin"]:
        return "receipt_first"
    return "order_unknown"


def inspect_pair(choice, trace, frozen, ordinal, stores, trusted_pair):
    """Validate the v2 choice independently before interpreting its side record."""
    chosen, contaminated = inspect(choice, frozen, ordinal, trusted_pair)
    decision = decode_line(choice)
    r = decode(trace)
    slot = assign(frozen, ordinal)
    require(r["run"] == slot.run and r["slot"] == slot.id, "wrong_slot")
    require(r["decision_sha256"] == digest(choice), "wrong_decision")
    tag = scope(frozen, ordinal, stores) if slot.arm != "none" else None
    result = classify(
        decision["receipt"], decision["evidence_bytes"], r["coverage"], r["body"], r["stop"], tag
    )
    unsafe = result == "stop_first"
    # Never discard a positively witnessed exposure because the reader released a
    # choice it should have suppressed. Report the violation and prevent use.
    failed_hold = (r["stop"] is not None or result == "order_unknown") and decision[
        "status"
    ] != "suppressed"
    return {
        "slot": slot.id,
        "class": result,
        "bytes": decision["evidence_bytes"],
        "suppressed": decision["status"] == "suppressed",
        "calls": decision["cost"]["calls"],
        "release_violation": failed_hold and chosen is not None,
        "failed_hold": failed_hold,
        "block_measurement": bool(unsafe or contaminated or failed_hold),
    }


def summarize(rows):
    counts = Counter(x["class"] for x in rows)
    require(set(counts) <= set(BUCKETS), "unknown_class")
    eligible = sum(counts[k] for k in BUCKETS[4:])
    return {
        "attempts": len(rows),
        "confirmed_positive": eligible,
        "stale_fraction": [counts["stop_first"], eligible] if eligible else None,
        "counts": {k: counts[k] for k in BUCKETS},
        "known_bytes": sum(x["bytes"] for x in rows if x["bytes"] is not None),
        "unknown_byte_counts": sum(x["bytes"] is None for x in rows),
        "stale_bytes": sum(x["bytes"] for x in rows if x["class"] == "stop_first"),
        "suppressed": sum(x["suppressed"] for x in rows),
        "known_calls": sum(x["calls"] for x in rows if x["calls"] is not None),
        "unknown_call_counts": sum(x["calls"] is None for x in rows),
        "release_violations": sum(x["release_violation"] for x in rows),
        "block_measurement": any(x["block_measurement"] for x in rows),
        "safety_unresolved": bool(
            counts["order_unknown"]
            or counts["delivery_unknown"]
            or any(x["bytes"] is None for x in rows)
        ),
    }


def audit(logs, anchors, frozen, stores, trusted_pair):
    """At close use both producer digests. For later reads use both anchored members."""
    names = ("decisions.jsonl", "delivery-order.jsonl")
    require(tuple(x[0] for x in anchors) == names and len(logs) == 2, "wrong_members")
    split = []
    for raw, (_, expected) in zip(logs, anchors, strict=True):
        require(type(raw) is bytes and 0 < len(raw) <= 8388608 and raw.endswith(b"\n"), "bad_log")
        require(digest(raw) == expected, "changed_log")
        lines = raw[:-1].split(b"\n")
        require(len(lines) == 9, "missing_row")
        split.append([x + b"\n" for x in lines])
    rows = [
        inspect_pair(a, b, frozen, n, stores, trusted_pair)
        for n, (a, b) in enumerate(zip(*split, strict=True))
    ]
    summary = summarize(rows)
    summary["by_condition"] = {
        arm: summarize([row for row in rows if row["slot"].startswith(arm + "-r")])
        for arm in ("team", "solo", "none")
    }
    return rows, summary
