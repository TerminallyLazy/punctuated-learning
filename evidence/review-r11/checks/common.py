"""Inputs for the R11 reporting controls. The only workload is the public Writer example."""

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "review-r10/checks"))
import ordering
from example import fingerprint, prepare
from guard import assign, digest

if not __debug__:
    raise RuntimeError("Enable Python assertions.")

STORES = {"team": "private-team", "solo": "private-solo"}
STOPS = {"before_ninth": 81, "after_usage": 82, "split_log": 83, "complete": 0}
HOLD = 5  # The fixture refuses team-r1 before dispatch.


def assignment(run):
    frozen, sources, packets = prepare()
    frozen["run"] = run
    # Preserve the original blinded fields, recomputing their binding for each diagnostic.
    frozen["input"] = fingerprint(
        {k: v for k, v in frozen.items() if k not in ("profile", "input", "pairs")}
    )
    return frozen, sources, packets


def timing(frozen, n, wire, bounds):
    slot = assign(frozen, n)
    body = None
    if bounds is not None:
        begin, end = bounds
        body = {"scope": ordering.scope(frozen, n, STORES), "begin": begin, "end": end}
    return {
        "kind": "delivery_order",
        "v": 1,
        "run": frozen["run"],
        "slot": slot.id,
        "decision_sha256": digest(wire),
        "coverage": "complete" if body else "outside",
        "body": body,
        "stop": None,
    }
