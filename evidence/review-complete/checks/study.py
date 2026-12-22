"""Small counterexamples using a fictional R07 round and a synthetic quote packet."""

import argparse
import json
import os
import subprocess
import sys
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

if not __debug__:
    raise RuntimeError("Run without -O.")
ROOT = Path(__file__).resolve().parents[2]
R07 = ROOT / "review-r07/checks"
EXP = ROOT / "lessons/experiments"
sys.path[:0] = [str(R07), str(EXP)]
import build_example as fixture
import quote_reader as q


def quote():
    def item(k):
        return {
            "revision": k * 40,
            "id": k * 64,
            "observed": "result " + k,
            "tried": "step " + k,
            "host_revision": None,
            "observed_at": "2026-01-01T00:00:00Z",
            "source": "fixture",
            "basis": "hypothesis",
            "why": "explanation " + k,
        }

    packet = {"current": item("c"), "historical_contrast_only": item("b")}
    cases = {}
    for t in ("current", "past", "both"):
        sources = q.eligible(packet, t)
        rendered, _ = q.prompt_data(sources, "Which procedure?")
        visible = "explanation c" in rendered
        assert "explanation b" not in rendered
        fields = {k: len(q.extract(sources, k)) for k in "ABCD"}
        assert fields == {"A": len(sources), "B": len(sources), "C": int(t == "current"), "D": 0}
        assert visible == (t != "past")
        cases[t] = {"current_explanation_shown": visible, "quotes_by_selection": fields}
    return cases


def run_reader(cmd, path):
    return json.loads(
        subprocess.run(
            [*cmd, str(path)], cwd=R07, timeout=15, capture_output=True, check=True
        ).stdout
    )


def enrollment(node):
    # Two equally unfamiliar fictional proposals. Source order differs from the time the operator receives them.
    candidates = [
        {"proposal": "P17", "created": 1, "arrived": 2},
        {"proposal": "P18", "created": 2, "arrived": 1},
    ]
    roots = []
    cases = []
    make = fixture.subject
    for sort_key in ("created", "arrived"):
        chosen = min(candidates, key=lambda c: c[sort_key])["proposal"]

        def subject(label, chosen=chosen):
            return make(chosen if label == "candidate" else label)

        with TemporaryDirectory(prefix="enrollment-") as tmp:
            path = Path(tmp)
            with (
                patch.object(fixture, "PROPOSAL", chosen),
                patch.object(fixture, "subject", subject),
            ):
                fixture.build(path)
            prior = (path / "held/03-lessons.seal.json").read_bytes()
            case = json.loads((path / "run/case.json").read_bytes())
            roots.append((prior, case["excluded"]))
            assert case["proposal"] == chosen and case["candidate"] == make(chosen)
            answer = run_reader([sys.executable, "-I", "-B", "read.py"], path)
            assert answer["result"] == "accept"
            if node:
                assert run_reader(["node", "read.mjs"], path) == answer
            cases.append({"order": sort_key, "first": chosen, "r07": answer["result"]})
    assert roots[0] == roots[1] and cases[0]["first"] != cases[1]["first"]
    return {
        "candidates": candidates,
        "teaching_closure": sha256(roots[0][0]).hexdigest(),
        "same_prior_exclusions": roots[0][1],
        "fictional_selections": cases,
    }


def charging():
    # Count assertions and host operations separately. Neither plan is a measurement.
    stages = {"teach": 4, "candidate": 2}
    plans = {"one_turn_per_host": 2, "separate_reply_and_activation_turns": 4}
    return {
        phase: {
            "assertions": n * 2 * 3,
            "hypothetical_host_turns": {label: n * 2 * turns for label, turns in plans.items()},
        }
        for phase, n in stages.items()
    }


def run(node):
    assert Path(fixture.__file__).resolve() == R07 / "build_example.py"
    assert Path(q.__file__).resolve() == EXP / "quote_reader.py"
    return {"selector": quote(), "enrollment": enrollment(node), "accounting": charging()}


if __name__ == "__main__":
    os.umask(0o077)
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument(
        "--node", action="store_true", help="also require agreement with the JavaScript reader"
    )
    print(json.dumps(run(p.parse_args().node), indent=2, sort_keys=True))
