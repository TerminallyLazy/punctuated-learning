"""Read the proposed v2 decision rows in a rehearsal, using the pinned v1 lexical rules.
This layer expects already verified plans, budgets, source objects and slot assignments.
"""

import json
import sys
from hashlib import sha256

from guard import HERE, Reject, assign, audit, expected, require

PRIOR = HERE.parents[1] / "review-r07/checks"
sys.path.insert(0, str(PRIOR))
import read as v1

SHAPE = json.loads((HERE / "decision-v2.schema.json").read_bytes())
assert all(v1.SCHEMA[k] == v for k, v in SHAPE["$defs"].items())
BAD_RENDER = ("wrong_message", "wrong_frame", "entry_mismatch", "render_unverified")


def decode_line(data):
    require(
        type(data) is bytes
        and data.endswith(b"\n")
        and data.count(b"\n") == 1
        and b"\r" not in data
        and not data.startswith(b"\xef\xbb\xbf"),
        "bad_jsonl",
    )
    try:
        x = json.loads(
            data[:-1].decode("utf-8"),
            object_pairs_hook=v1.unique,
            parse_int=v1.number,
            parse_float=v1.invalid,
            parse_constant=v1.invalid,
        )
        v1.shape(x, SHAPE)
    except (ValueError, TypeError, OverflowError, RecursionError):
        raise Reject("invalid_shape") from None
    return x


def inspect(data, frozen, n, trusted_pair):
    """Return the recomputed choice plus a distinct integrity flag. Do not score a mismatch."""
    r = decode_line(data)
    status = r["status"]
    held = status == "withheld"
    completed = status in ("selected", "invalid", "abstain")
    c = r["cost"]
    receipt = r["receipt"]
    exposure = r["evidence_bytes"]
    require(
        r["dispatch"] is (not held) and (r["reason"] is None) == (status == "selected"),
        "bad_status",
    )
    require(c["state"] == ("complete" if completed else status), "bad_charge")
    if receipt == "mismatch":
        require(status == "suppressed" and r["reason"] == "wrong_message", "bad_mismatch")
    else:
        require(exposure is None or exposure <= 6000, "too_many_bytes")
        if receipt == "none":
            require(
                not completed
                and exposure == c["calls"] == c["input_tokens"] == c["output_tokens"] == 0,
                "bad_non_delivery",
            )
        elif receipt == "confirmed":
            require(
                not held and exposure is not None and (exposure == 0) == (r["arm"] == "none"),
                "bad_exposure",
            )
        else:
            require(status == "suppressed" and exposure is None, "bad_uncertainty")
    if completed:
        require(
            r["observed"] == r["expected"]
            and receipt == "confirmed"
            and c["calls"] == 1
            and c["input_tokens"] is not None
            and 1 <= c["input_tokens"] <= 2047,
            "missing_confirmation",
        )
        require(status == "invalid" or c["output_tokens"] == 1, "wrong_token_count")
    if held:
        require(receipt == "none", "bad_hold")
    if r["reason"] == "wrong_message" and not held:
        require(receipt == "mismatch", "missing_mismatch")
    if r["reason"] in ("entry_mismatch", "wrong_frame") and not held:
        require(receipt == "confirmed", "missing_confirmation")
    if r["reason"] in BAD_RENDER:
        require(not completed, "contradictory_reason")
    chosen = audit(r, frozen, n, trusted_pair)
    if receipt == "confirmed" and status != "selected":
        # Only closed, protected study fields here. Never revisit the live ledger
        # to reconstruct an already finished turn, even for late suppression.
        require(exposure == expected(frozen, assign(frozen, n), trusted_pair)[2], "wrong_exposure")
    contaminated = receipt == "mismatch" or (not held and r["reason"] in BAD_RENDER)
    return chosen, contaminated


class Witness:
    """Volatile log digest fed by the trusted decoder *as it emits* finalized decisions."""

    def __init__(self):
        self._hash = sha256()
        self._count = 0

    def feed(self, n, closed_row):
        require(type(n) is int and self._count == n < 9, "not_next")
        require(
            type(closed_row) is bytes
            and closed_row.endswith(b"\n")
            and closed_row.count(b"\n") == 1,
            "bad_witness_line",
        )
        self._hash.update(closed_row)
        self._count += 1

    def finish(self):
        require(self._count == 9, "unfinished")
        return self._hash.hexdigest()


def verify_log(blob, protected_digest, frozen, trusted_pair):
    require(type(blob) is bytes and blob.endswith(b"\n"), "missing_lf")
    lines = blob[:-1].split(b"\n")
    require(len(lines) == 9, "decision_count")
    derived = []
    for n, line in enumerate(lines):
        chosen, bad = inspect(line + b"\n", frozen, n, trusted_pair)
        require(not bad, "contaminated")
        derived.append((assign(frozen, n).id, chosen))
    # During closure use the decoder's independently accumulated value. Later use the
    # independently anchored member digest in seal 05. A file cannot be its own witness.
    require(sha256(blob).hexdigest() == protected_digest, "witness_mismatch")
    return derived
