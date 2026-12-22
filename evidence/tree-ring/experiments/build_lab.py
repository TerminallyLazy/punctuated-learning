"""Embed only checked synthetic results and aggregate measurements in the offline lab."""

import json
from pathlib import Path

BASE = Path(__file__).resolve().parents[1]


def collect():
    return {
        k: json.loads((BASE / "results" / f"{k}.json").read_text())
        for k in (
            "demo",
            "retention",
            "reader",
            "retrieval",
            "transfer",
            "storage",
            "exceptions",
            "neighbors",
            "adjacency",
            "withdrawal",
            "lessons",
            "copy",
        )
    }


def page(data):
    template = (BASE / "experiments" / "lab.template.html").read_text()
    assert template.count("@@DATA@@") == 1
    return template.replace(
        "@@DATA@@",
        json.dumps(data, ensure_ascii=True, separators=(",", ":")).replace("<", "\\u003c"),
    )


if __name__ == "__main__":
    (BASE / "memory_lab.html").write_text(page(collect()))
