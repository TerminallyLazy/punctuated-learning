"""Run two real parsers, learn a dispatch rule and test it in a private sandbox."""
from __future__ import annotations

import csv
from pathlib import Path
from tempfile import TemporaryDirectory

from .contracts import fingerprint, require
from .loop import LearningLoop
from .pilot import Pilot
from .worker import Worker

# Integrators own the implementations. No task, agent, lesson or peer supplies executable code.
ACTIONS = {
    "literal": lambda line: line.split(","),
    "csv": lambda line: next(csv.reader([line], strict=True)),
}
CONFIG = {
    "name": "importer",
    "description": "Choose how to split incoming rows into their expected fields.",
    "default": "literal",
    "actions": {"literal": "Split on every comma.", "csv": "Use an RFC-style CSV reader."},
    "trigger": {"misses": 3, "window": 5},
    "require_peer": True,
    "concepts": {"quoted": ["escaped", "embedded"]},
}

# The expected fields are independent of the implementations. The learner sees
# only channel metadata and a summary. The examples are deliberately small.
TRAIN = [
    ("raw", '"west",15', ['"west"', "15"]),
    ("quoted", '"Dublin, IE",21', ["Dublin, IE", "21"]),
    ("quoted", '"Ann ""Ace"" Lee",34', ['Ann "Ace" Lee', "34"]),
    ("quoted", '"May, June",18', ["May, June", "18"]),
]
TEST = [
    ("raw", '"2025",42', ['"2025"', "42"]),
    ("quoted", '"a,b",3', ["a,b", "3"]),
    ("quoted", '"x""y",4', ['x"y', "4"]),
]


def card(name, channel):
    return {"id": name, "summary": f"Parse a row from the {channel} channel.", "signals": [channel]}



def classroom(deck):
    """Fixed contrasting proposals. Neither teacher sees rows, outcomes or a hidden answer."""
    # Even the solo learner gets to try both choices. No model tokens were used.
    choices = dict(builder="literal", challenger="csv", solo="literal", retry="csv")
    return dict(cards=fingerprint(deck), source="fixed-proposals", answers={
        task["id"]: {role: dict(choice=pick, input=0, output=0, elapsed_ms=0)
                     for role, pick in choices.items()} for task in deck["tasks"]})


def test_row(loop, record):
    channel, line, expected = record
    key = fingerprint([channel, line])

    def measure(decision):
        require(decision["id"] == key, "Wrong row")
        outcomes = {name: fn(line) == expected for name, fn in ACTIONS.items()}
        return dict(outcomes=outcomes, subject=key, verifier="expected-fields",
                    why="Compared the parsed fields to the supplied reference.",
                    evidence={"expected_digest": fingerprint(expected)})

    return loop.step(card(key, channel), measure)


def run(*, cold=False):
    """No caller-provided state. Only this transient rehearsal approves its own rule."""
    with TemporaryDirectory(prefix="punctuated-live-") as tmp:
        root = Path(tmp)
        contract = root / "format.txt"
        contract.write_text("quoted rows use comma delimiters")
        cfg = dict(CONFIG, watch=[contract.name], require_antt=cold)
        pilot = Pilot.init(root / "store", cfg, folder=root)
        initial = pilot.status()["active"]
        calls = []

        def teach(deck):
            calls.append(len(deck["tasks"]))
            return classroom(deck)

        loop = LearningLoop(pilot, teach)
        request = card("later", "quoted")
        raw = '"Nevada, US",9'
        before = Worker(pilot, ACTIONS).run(request, raw)
        discovery = [test_row(loop, r) for r in TRAIN]
        require(calls == [4] and all(x["proposal"] is None for x in discovery[:-1]),
                "Unexpected teaching schedule")
        proposal = discovery[-1]["proposal"]
        candidate = proposal["candidate"]
        require(pilot.status()["phase"] == "shadow", "Missing candidate")
        checks = [test_row(loop, r) for r in TEST]
        require(calls == [4] and all(r["decision"]["version"] == initial and
                r["decision"]["state"] == "shadow" for r in checks), "Premature release")
        review = pilot.review(candidate)
        require(review["eligible"] and pilot.status()["active"] == initial, "Failed review")
        release = pilot.approve(candidate, review["review_id"], by="temporary-operator")
        reopened = Pilot(pilot.store.root)
        worker = Worker(reopened, ACTIONS)
        after = worker.run(request, raw)
        require(after["output"] == ["Nevada, US", "9"], "Failed to transfer the rule")
        require(worker.run(card("protect", "raw"), raw)["action"] == "literal", "Overgeneralized")
        contract.write_text("quoted rows now use tab delimiters")
        blocked = worker.run(request, raw)
        require(blocked["status"] == "withheld" and not blocked["dispatched"], "Stale lesson escaped")
        reopened.rollback(candidate, by="temporary-operator")
        require(reopened.status()["active"] == initial and reopened.status()["phase"] == "withheld",
                "Rollback bypassed dependency checks")
        return dict(before=before["output"], after=after["output"], input=raw,
                    source="fixed-proposals", teaching_rounds=len(calls), cards=calls[0],
                    training_successes=[r["feedback"]["worked"] for r in discovery],
                    teachers=proposal["selected"]["taught_by"], rule=release["rule"],
                    comparison=review["comparison"], verified_by=release["verified_by"],
                    shadow_kept_parent=True, protected_action="literal", restart=after["action"],
                    drift=blocked, rollback=True, after_rollback="withheld")


def summary(result):
    scores = result["comparison"]
    candidate = scores["candidate"]
    return "\n".join([
        "Local sandbox · live parser checks · fixed teacher proposals",
        f"Before learning    {result['before']}",
        f"Stasis             {result['training_successes'].count(False)} misses in {result['cards']} rows",
        f"Team review        {result['teachers'][0]} proposed csv. Learned rule {result['rule']}",
        f"Shadow checks      parent {candidate['parent']}/3   candidate {candidate['correct']}/3   "
        f"solo {scores['solo']['correct']}/3   feedback {scores['feedback']['correct']}/3",
        f"Sandbox release    {result['verified_by']} review. Raw input keeps the literal parser.",
        f"After restart {result['restart']} {result['after']}",
        "Contract changed   no action dispatched. Rollback restored the parent, still withheld.",
    ])
