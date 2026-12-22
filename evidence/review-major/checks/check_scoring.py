"""Offline review of A07 and A12. Run from the packet root, with assertions enabled."""

import json
import sys
from itertools import product
from pathlib import Path

if not __debug__:
    raise RuntimeError("Re-run with assertions enabled")
ROOT = Path.cwd()
sys.path.insert(0, str(ROOT / "lessons/experiments"))
from score_selection import score

results = ROOT / "lessons/results"


def read(name):
    return json.loads((results / f"{name}.json").read_text())


def margin(left, right):
    assert len(left) == len(right)
    return [
        sum(a and not b for a, b in zip(left, right, strict=True)),
        sum(b and not a for a, b in zip(left, right, strict=True)),
    ]


def archive():
    result = score(results / "selection.jsonl", results / "selection_edits.json")
    assert result == read("selection_summary")
    arms = ("none", "prior", "revised")
    cases = list(result["items"].values())
    assert len(cases) == 6
    choices = {a: [e["by_arm"][a]["choices"] for e in cases] for a in arms}
    caught = {
        a: [
            [c in e["detectors"] for c in rotation]
            for e, rotation in zip(cases, choices[a], strict=True)
        ]
        for a in arms
    }
    flat = {a: [z for q in caught[a] for z in q] for a in arms}
    votes = {a: list(map(all, caught[a])) for a in arms}
    changed = sum(
        x != y
        for earlier, later in zip(choices["none"], choices["revised"], strict=True)
        for x, y in zip(earlier, later, strict=True)
    )
    assert all(len(v) == 18 for v in flat.values())
    assert [sum(flat[a]) for a in arms] == [5, 4, 5]
    assert [sum(votes[a]) for a in arms] == [0, 0, 0]
    assert changed == 6 and margin(flat["revised"], flat["none"]) == [2, 2]
    assert all(margin(votes[a], votes[b]) == [0, 0] for a, b in product(arms, repeat=2))
    return {
        "choices": 54,
        "order": arms,
        "catches_of_18": [sum(flat[a]) for a in arms],
        "proposal_catches_of_6": [sum(votes[a]) for a in arms],
        "revised_vs_none": {
            "changed_selections": changed,
            "rotation_gains_losses": margin(flat["revised"], flat["none"]),
            "proposal_gains_losses": margin(votes["revised"], votes["none"]),
        },
    }


# A small reference calculation for the proposed rule. It does not implement or
# validate the future experiment's sealed logs, model, timing or evidence gates.
ids = ("implicit", "explicit", "decoy")
nonchoices = {"abstain", "invalid", "withheld", "suppressed"}


def decode(rotation, value):
    if value == "D":
        return "abstain"
    if value not in ("A", "B", "C"):
        return "invalid"
    return ids[(rotation + "ABC".index(value)) % 3]


def classify(base, candidate):
    if set(base) != set(ids) or any(x != ("pass", "pass") for x in base.values()):
        return "invalid_base", None
    if set(candidate) != set(ids) or any(
        x not in (("pass", "pass"), ("fail", "fail")) for x in candidate.values()
    ):
        return "unresolved", None
    failures = {k for k, x in candidate.items() if x[0] == "fail"}
    return ("detectable" if failures else "stable"), failures


def vote(slots, failures, comparable=True):
    if not comparable or len(slots) != 3 or sorted(r for r, _ in slots) != [0, 1, 2]:
        return None
    if not failures or any(x not in set(ids) | nonchoices for _, x in slots):
        return None
    return all(x in failures for _, x in slots)


def examples():
    ok = {k: ("pass", "pass") for k in ids}
    bad = dict(ok, implicit=("fail", "fail"), explicit=("fail", "fail"))
    stable = classify(ok, ok)
    assert stable == ("stable", set())
    assert classify(bad, ok) == ("invalid_base", None)
    for uncertain in [
        ("setup", "setup"),
        ("pass", "fail"),
        ("fail", "pass"),
        ("fail", None),
    ]:
        assert classify(ok, dict(bad, decoy=uncertain)) == ("unresolved", None)
    assert classify(ok, {"decoy": ("pass", "pass")}) == ("unresolved", None)
    state, failures = classify(ok, bad)
    assert state == "detectable" and failures == {"implicit", "explicit"}
    good = [(i, decode(i, code)) for i, code in enumerate("AAB")]
    assert [t for i, t in good] == ["implicit", "explicit", "implicit"]
    assert vote(good, failures) is True
    assert vote(good, stable[1]) is None
    for x in nonchoices:
        assert vote([*good[:2], (2, x)], failures) is False
    assert all(
        decode(i, "D") == "abstain" and decode(i, "?") == "invalid" for i in range(3)
    )
    assert vote(good[:-1], failures) is None
    assert vote(good[:2] + [good[0]], failures) is None
    assert vote(good, failures, comparable=False) is None
    assert margin([True, False, False, True], [False, True, False, True]) == [1, 1]
    assert margin([all([True, True, False])], [all([True, False, False])]) == [0, 0]
    # Independently count all possible three-slot vectors for every non-empty
    # failure subset. With k failing tests, exactly k^3 vectors are catches.
    vectors = 0
    for mask in range(1, 8):
        f = {t for i, t in enumerate(ids) if (1 << i) & mask}
        catches = 0
        for triple in product((*ids, *sorted(nonchoices)), repeat=3):
            vectors += 1
            catches += int(vote(list(enumerate(triple)), f))
        assert catches == len(f) ** 3
    return {
        "synthetic_vectors": vectors,
        "detector_sets": 7,
        "example": {
            "menu": ids,
            "rotated_letters": "AAB",
            "decoded": [t for i, t in good],
            "failures": sorted(failures),
            "catch": vote(good, failures),
        },
    }


def evidence():
    route = read("routing-ten")
    questions = [q for q in route["individual"] if q["expected"]]
    assert len(questions) == 40 and len({q["expected"] for q in questions}) == 10
    counts = [
        sum(q["modes"][m]["suggested"] == q["expected"] for q in questions)
        for m in ("words", "semantic", "combined")
    ]
    assert counts == [29, 21, 27]
    answers = read("comparison")
    modes = ["no_record", "current_only", "compact_pair"]
    assert all(answers[m]["letters"] == 96 for m in modes)
    answer_counts = [answers[m]["correct"] for m in modes]
    assert answer_counts == [57, 76, 80]
    replay = read("replay")
    assert (
        len(replay["edges"]) == 120 and sum(e["changed"] for e in replay["edges"]) == 9
    )
    policy = replay["scores"]["files_host"]
    assert [
        policy[k]
        for k in ["paused_changes", "paused_stable", "reused_stable", "stale_reuse"]
    ] == [9, 44, 67, 0]
    cadence = read("cadence")
    assert len(cadence["changes"]) == 8 and cadence["orders"] == 256
    primary = cadence["primary"]
    assert all(
        d["used"]["low"] == d["used"]["high"] == 20
        and d["eventually"]["low"] == d["eventually"]["high"] == 5
        for d in primary.values()
    )
    same = {k: round(d["same_revision"]["mean"], 2) for k, d in primary.items()}
    assert sorted(same.values()) == [1.78, 2.42, 3.86]
    q = read("quotation_summary")
    quote = [q[k] for k in ["requested", "wrong_field", "missed"]]
    assert quote == [22, 3, 11] and sum(quote) == q["answerable"] == 36
    return {
        "routed_of_40": counts,
        "answered_of_96": answer_counts,
        "field_correct_wrong_abstained": quote,
        "historical_file_host_rule": policy,
        "at_twenty_rechecks": {"eventually_of_eight": 5, "same_revision_means": same},
    }


if __name__ == "__main__":
    print(
        json.dumps(
            {
                "archived": archive(),
                "rule_examples": examples(),
                "evidence": evidence(),
            },
            indent=2,
        )
    )
