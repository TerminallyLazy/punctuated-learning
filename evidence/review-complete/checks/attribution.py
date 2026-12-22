"""Replay matched recorded host signals and exhaust the small, declared state space."""

import json
from itertools import product
from pathlib import Path

if not __debug__:
    raise RuntimeError("Run without -O.")

ROOT = Path(__file__).resolve().parents[2]
# Each pair contains the completed reply and the active Global layer with its receipt.
SIGNALS = {
    "pre_contact": (False, False),
    "reply_only": (True, False),
    "reply_and_global": (True, True),
}


def facts(o, n):
    old, new = SIGNALS[o], SIGNALS[n]
    return {
        "0.10.1": o,
        "0.19.0": n,
        "score_menu": {"reply": old[0] and new[0], "old": old[1], "new": new[1]},
        "new_host_evidence": {"reply": new[0], "proof": new[1]},
    }


def decode(row):
    a, b = row["results"]
    assert a == b and a["host"] == row["host"]
    assert type(a["model_calls"]) is int and a["model_calls"] in (0, 1)
    assert type(a["receipt"]) is bool and a["receipt"] is a["global_active"]
    seen = (a["model_calls"] == 1, a["receipt"] and a["global_active"])
    (tag,) = [k for k, v in SIGNALS.items() if v == seen]
    assert (
        a["observed"]
        == {
            "pre_contact": "readonly_missing",
            "reply_only": "turn_without_global_receipt",
            "reply_and_global": "turn_and_global_receipt",
        }[tag]
    )
    return tag


def run():
    source = json.loads((ROOT / "lessons/results/interventions.json").read_bytes())
    baseline = (ROOT / "lessons/experiments/boundary.py").read_text()
    scoring = (ROOT / "lessons/experiments/selection_oracle.py").read_text()
    menu = json.loads((ROOT / "review-r09/checks/profile.json").read_bytes())["menus"][
        "plugin_0190"
    ]
    assert [k for k, _ in menu] == ["reply", "old", "new"]
    assert (
        '"reply": detail["model_calls"] == 1' in baseline
        and '"proof": detail["receipt"] and detail["global_active"]' in baseline
    )
    assert '"reply": all(x["model_calls"] == 1 for x in detail.values())' in scoring
    assert 'x["receipt"] and x["global_active"]' in scoring
    groups = {}
    for i, row in enumerate(source["host"]):
        if row["host"] not in ("0.10.1", "0.19.0"):
            continue
        key = tuple(row[k] for k in ("revision", "binary", "broad_handler", "compatibility"))
        group = groups.setdefault(key, {})
        assert row["host"] not in group
        group[row["host"]] = (i, decode(row))
    assert len(groups) == 8
    paired = []
    for pair in groups.values():
        (i, o), (j, n) = pair["0.10.1"], pair["0.19.0"]
        paired.append({"indices": [i, j], **facts(o, n)})
    assert all(r["0.10.1"] == "reply_and_global" for r in paired)
    assert sum(r["0.19.0"] == "pre_contact" for r in paired) == 2
    assert sum(r["0.19.0"] == "reply_only" for r in paired) == 2
    assert all(r["score_menu"]["reply"] == r["new_host_evidence"]["reply"] for r in paired)
    matrix = [facts(o, n) for o, n in product(SIGNALS, repeat=2)]
    mismatches = [r for r in matrix if r["score_menu"]["reply"] != r["new_host_evidence"]["reply"]]
    assert [(r["0.10.1"], r["0.19.0"]) for r in mismatches] == [
        ("pre_contact", "reply_only"),
        ("pre_contact", "reply_and_global"),
    ]
    # Opposite local reply verdicts can produce exactly the same three menu verdicts.
    left, right = matrix[:2]
    assert (
        left["score_menu"] == right["score_menu"]
        and left["new_host_evidence"] != right["new_host_evidence"]
    )
    return {
        "matched_archive_pairs": paired,
        "hypothetical_combinations": matrix,
        "hypothetical_reply_disagreements": len(mismatches),
        "same_menu_different_new_reply": [0, 1],
    }


if __name__ == "__main__":
    print(json.dumps(run(), indent=2, sort_keys=True))
