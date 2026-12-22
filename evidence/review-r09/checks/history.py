"""Rescore old choices without rewriting the logs. Build two independent fictional v1 rounds."""

import json
import subprocess
import sys
from collections import defaultdict
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[2]
LEGACY = ROOT / "review-r07/checks"
ARCHIVE = ROOT / "lessons/results"
sys.path[:0] = [str(LEGACY), str(ROOT / "lessons/experiments")]
import build_example
import read as v1
from score_selection import score
from selection import ARMS, ITEMS, check, plan


def replay():
    files = ("selection.jsonl", "selection_edits.json", "selection_summary.json")
    hashes = {name: sha256((ARCHIVE / name).read_bytes()).hexdigest() for name in files}
    assert list(hashes.values()) == [
        "e20e21accd494e3e0ac68a25be002a1e99d29234eaf6fb9618aff4e87b3f69b5",
        "43d7b62e33be0109f26cf2ea6e6603c8dd960f15e1048616a96777815e6afce5",
        "8f553518cfb260b402f61f9ba76e079a27f2e01d8253a2815ac7693b8da1f05c",
    ]
    # Historical format used system + LF + user and retained the original letters.
    # These old digests do not prove dispatch and must never become v2 receipts.
    log = ARCHIVE / files[0]
    data = [json.loads(x) for x in log.read_bytes().splitlines()]
    check(data)
    measured = score(log, ARCHIVE / files[1])
    assert measured == json.loads((ARCHIVE / files[2]).read_bytes())
    planned = plan()
    assert len(data) == len(planned) == 54
    slots = {}
    for row, (expected, _) in zip(data, planned, strict=True):
        assert row["generated"] == 1 and row["prompt_sha256"] == expected["prompt_sha256"]
        position = "ABC".index(row["response"].strip())
        assert expected["options"][position] == row["selected"]
        key = (expected["edit"], expected["arm"], expected["rotation"])
        assert key not in slots
        slots[key] = (position, expected["options"])
    summary = []
    for offset in (0, 1, 2):
        right = set()
        caught = defaultdict(int)
        misses = 0
        for key, (index, order) in slots.items():
            mapped = order[(index + offset) % 3]
            misses += mapped != order[index]
            assert mapped in order
            if mapped in measured["items"][key[0]]["detectors"]:
                right.add(key)
                caught[key[:2]] += 1
        if offset == 0:
            actual = right
        robust = sorted([list(k) for k, v in caught.items() if v == 3])
        summary.append(
            {
                "shift": offset,
                "menu_members": len(slots),
                "wrong_ids": misses,
                "turn_hits": len(right),
                "lost_hits": len(actual - right),
                "false_hits": len(right - actual),
                "three_rotation_catches": robust,
            }
        )
    assert [s["wrong_ids"] for s in summary] == [0, 54, 54]
    assert [s["turn_hits"] for s in summary] == [14, 18, 22]
    assert [s["lost_hits"] for s in summary] == [0, 14, 14]
    assert [s["false_hits"] for s in summary] == [0, 18, 22]
    assert summary[0]["three_rotation_catches"] == []
    for j, edit in enumerate(("scanner", "cleanup"), 1):
        assert summary[j]["three_rotation_catches"] == sorted([[edit, k] for k in ARMS])
    examples = []
    for edit in ITEMS:
        for arm in ARMS:
            turns = []
            for rot in range(3):
                index, order = slots[edit, arm, rot]
                turns.append({"rotation": rot, "order": order, "position": index})
            examples.append(
                {
                    "edit": edit,
                    "condition": arm,
                    "failures": measured["items"][edit]["detectors"],
                    "turns": turns,
                }
            )
    assert len(examples) == 18
    return {"files": hashes, "historical_rows": len(data), "shifts": summary, "groups": examples}


def writer(node=False):
    """Both v1 documents are valid on their own. Neither stores the actual chosen position."""
    results = []
    with TemporaryDirectory(prefix="review-writer-") as temp:
        for idx in (0, 1):

            def choose(name, records, idx=idx):
                if name == "decisions.jsonl":
                    row = records[3]
                    assert row["arm"] == "solo" and row["rotation"] == 1
                    assert row["order"] == ["explicit", "decoy", "implicit"]
                    row["selected"] = row["order"][idx]
                if idx and name == "score.json":
                    records["catches"]["solo"] = False
                    records["comparisons"].update(team_solo="tie", solo_none="tie")

            path = Path(temp) / str(idx)
            build_example.build(path, choose)
            check1 = v1.inspect(path)
            if node:
                check2 = json.loads(
                    subprocess.check_output(
                        ["node", str(LEGACY / "read.mjs"), str(path)], timeout=20
                    )
                )
                assert check1 == check2
            assert check1["result"] == "accept" and check1["catches"]["solo"] == (idx == 0)
            rows = (path / "run/decisions.jsonl").read_bytes().splitlines()
            if idx == 0:
                assert (path / "run/decisions.jsonl").read_bytes() == (
                    LEGACY / "example/run/decisions.jsonl"
                ).read_bytes()
                original = rows
            else:
                assert [
                    i for i, (a, b) in enumerate(zip(original, rows, strict=True)) if a != b
                ] == [3]
                assert {**json.loads(original[3]), "selected": "decoy"} == json.loads(rows[3])
            results.append(
                {
                    "slot": "solo-r1",
                    "mapped": json.loads(rows[3])["selected"],
                    "v1_result": check1["result"],
                    "solo_catch": check1["catches"]["solo"],
                }
            )
    return results
