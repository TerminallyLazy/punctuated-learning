"""Build a single, offline, inspectable HTML document from aggregate experiment files."""

import json
from pathlib import Path

here = Path(__file__).resolve().parent


def load(path):
    return json.loads((here / path).read_text())


def build():
    raw = load("results/peers.json")
    evidence = {
        "schedules": {
            scheme: r["timelines"] for scheme, r in load("results/shadow_trial.json").items()
        },
        "lesson": load("results/lesson_lab.json"),
        "economics": load("results/economics.json"),
        "models": raw["models"],
        "instances": load("instance_outcomes.json"),
        "replay": load("results/replay.json"),
    }
    assert len(evidence["instances"]) == 500
    script = json.dumps(evidence, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")
    template = (here / "explorer.template.html").read_text()
    assert template.count("__MEASUREMENTS__") == 1
    (here.parent / "peer_explorer.html").write_text(template.replace("__MEASUREMENTS__", script))


if __name__ == "__main__":
    build()
