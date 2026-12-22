"""Check every legal ordering of two two-step filings on synthetic v1 records."""

import argparse
import json
import os
import subprocess
import sys
import traceback
from datetime import datetime, timedelta
from itertools import permutations
from pathlib import Path
from tempfile import TemporaryDirectory

if not __debug__:
    raise RuntimeError("Run without -O.")
R07 = Path(__file__).resolve().parents[2] / "review-r07/checks"
sys.path.insert(0, str(R07))
import build_example as fixture
import read as reader

ARMS = ("team", "solo")
VISITS = [(a, rev) for a in ARMS for rev in ("E", "B")]
# Four disjoint synthetic events inside the existing 21 ms filing window.
SLOTS = ((0, 4), (6, 10), (11, 15), (17, 21))


def example(order, node):
    events = dict(zip(order, SLOTS, strict=True))
    intervals = {a: [events[a, "E"][0], events[a, "B"][1]] for a in ARMS}

    def prepare(name, record):
        if name == "plan.json":
            # Even 20 ms private predictions + 21 ms filing + 130 ms shared fits.
            record["prepare"]["elapsed_ms"] = 180
        if name == "lessons.json":
            zero = datetime.fromisoformat(record["team"]["filing_cost"]["start"])
            for arm, (start, finish) in intervals.items():
                record[arm]["filing_cost"].update(
                    start=fixture.utc(zero + timedelta(milliseconds=start)),
                    finish=fixture.utc(zero + timedelta(milliseconds=finish)),
                    elapsed_ms=finish - start,
                )
        if name == "score.json":
            for arm, (start, finish) in intervals.items():
                cost = record["costs"]["preparation"][arm]["elapsed_ms"]
                for key in ("known", "actual", "upper"):
                    cost[key] = 20 + finish - start

    with TemporaryDirectory(prefix="filing-") as tmp:
        bundle = Path(tmp)
        fixture.build(bundle, prepare)
        outcome = reader.inspect(bundle)
        if node:
            other = json.loads(
                subprocess.run(
                    ["node", "read.mjs", str(bundle)],
                    cwd=R07,
                    capture_output=True,
                    timeout=15,
                    check=True,
                ).stdout
            )
            assert other == outcome
        correct_order = intervals["team"][1] < intervals["solo"][0]
        assert outcome["result"] == ("accept" if correct_order else "reject")
        if not correct_order:
            try:
                reader.Round(bundle).adjudicate()
            except reader.Rejected as err:
                frame = traceback.extract_tb(err.__traceback__)[-2]
                assert frame.name == "charge" and frame.lineno == 197 and "self.prev" in frame.line
            else:
                raise AssertionError("expected v1 serial charge check to reject")
        overlap = max(
            0, min(x[1] for x in intervals.values()) - max(x[0] for x in intervals.values())
        )
        return {
            "order": [arm + "-" + rev for arm, rev in order],
            "both_E_before_B": all(rev == "E" for _, rev in order[:2]),
            "filing_intervals_ms": intervals,
            "overlap_ms": overlap,
            "v1": outcome["result"],
            "first_failed_rule": None if correct_order else "serial charge order (read.py:197)",
        }


def run(node):
    assert Path(fixture.__file__).resolve() == R07 / "build_example.py"
    assert Path(reader.__file__).resolve() == R07 / "read.py"
    cases = [
        example(order, node)
        for order in permutations(VISITS)
        if all(order.index((a, "E")) < order.index((a, "B")) for a in ARMS)
    ]
    two = [x for x in cases if x["both_E_before_B"]]
    assert len(cases) == 6 and len(two) == 4
    assert all(r["v1"] == "reject" and r["overlap_ms"] > 0 for r in two)
    assert [r["order"] for r in cases if r["v1"] == "accept"] == [
        ["team-E", "team-B", "solo-E", "solo-B"]
    ]
    return {"type": "fictional Writer records", "synthetic_event_slots_ms": SLOTS, "cases": cases}


if __name__ == "__main__":
    os.umask(0o077)
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument(
        "--node", action="store_true", help="also require agreement with the JavaScript reader"
    )
    print(json.dumps(run(ap.parse_args().node), indent=2, sort_keys=True))
