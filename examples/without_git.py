"""One complete, model-free use of the Python API. No Git, training service or shell commands."""
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from punctuated.contracts import fingerprint, require
from punctuated.live import ACTIONS, CONFIG, TEST, TRAIN, card
from punctuated.pilot import Pilot
from punctuated.worker import Worker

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
        # Feedback-only comparison with the same actions and inputs as the live team demo.
        settings = dict(CONFIG, require_peer=False, require_antt=False)
        pilot = Pilot.init(Path(tmp) / "importer", settings)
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
