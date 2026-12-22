"""One complete, model-free use of the Python API. No Git, training service or shell commands."""
import csv
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from punctuated.contracts import fingerprint, require
from punctuated.pilot import Pilot
from punctuated.worker import Worker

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
    "require_antt": False,  # Explicit empirical-only sandbox. The default requires the kernel.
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


def feed(pilot, records):
    for channel, line, expected in records:
        key = fingerprint([channel, line])
        pilot.predict(card(key, channel))
        outcomes = {name: fn(line) == expected for name, fn in ACTIONS.items()}
        pilot.feedback(key, outcomes, subject=key, verifier="expected-fields",
                       why="Compared every returned field against the supplied reference.",
                       evidence={"expected_digest": fingerprint(expected)})


def run():
    with TemporaryDirectory() as tmp:
        pilot = Pilot.init(Path(tmp) / "importer", CONFIG)
        request = card("later", "quoted")
        raw = '"Nevada, US",9'
        print("Before learning", Worker(pilot, ACTIONS).run(request, raw)["output"])
        feed(pilot, TRAIN)
        require(pilot.status()["phase"] == "burst", "No threshold event")
        proposed = pilot.freeze()["candidate"]
        feed(pilot, TEST)
        review = pilot.review(proposed)
        print("Unseen rows in this exercise", review["comparison"]["candidate"])
        # This is deliberately confined to the temporary rehearsal. A real operator
        # inspects the comparison and separately decides whether to approve it.
        pilot.approve(proposed, review["review_id"], by="sandbox")
        restarted = Worker(Pilot(pilot.store.root), ACTIONS)
        answer = restarted.run(request, raw)
        require(answer["output"] == ["Nevada, US", "9"], "Failed to transfer the rule")
        print("After restart", answer["action"], answer["output"])
        require(restarted.run(card("protect", "raw"), raw)["action"] == "literal", "Overgeneralized")
        pilot.rollback(proposed, by="sandbox")
        require(restarted.run(request, raw)["action"] == "literal", "Rollback failed")
        print("Rollback restored the original action. Temporary state removed.")


if __name__ == "__main__":
    run()
