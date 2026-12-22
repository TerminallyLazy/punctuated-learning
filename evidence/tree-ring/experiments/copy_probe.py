"""Controlled follow-up on two selected missing-source errors."""

import argparse
import json
import random
from pathlib import Path

from exceptions import MODELS, REV, correct, experiment, fingerprint
from lessons import cards, prepare

VALUES = ("black", "pink", "white")
POSITIONS = {"first": "red", "last": "yellow"}


def variants(folder):
    fixed = cards(folder)[0]["peer"]
    out = {"control": fixed}
    for position, word in POSITIONS.items():
        assert fixed.count(word) == 2
        for sub in VALUES:
            assert sub not in fixed
            out[f"{position}-{sub}"] = fixed.replace(word, sub)
    return out


def trials(folder, binary):
    labels = variants(folder)
    result = []
    for t, k in prepare(folder, binary, "0.5B"):
        if k != "peer" or t["pair"] != "new-1-0":
            continue
        card = dict(t)
        part = card["prompts"]["peer"].removeprefix(labels["control"])
        assert part.startswith("\n\nNew task\n")
        card["prompts"] = {s: p + part for s, p in labels.items()}
        assert card["prompts"]["control"] == t["prompts"]["peer"]
        for tag in labels:
            result.append((card, tag))
    assert len(result) == 28
    random.Random(20261224).shuffle(result)
    return result


def report(folder, binary=None):
    rows = [json.loads(r) for r in (folder / "copy.jsonl").read_text().splitlines()]
    assert len(rows) == len({(r["case"], r["arm"]) for r in rows}) == 28
    if binary:
        for r, (c, arm) in zip(rows, trials(folder, binary), strict=True):
            assert r["case"] == c["case"] and r["arm"] == arm and r["expected"] == c["expected"]
            assert r["prompt_sha256"] == fingerprint(c["prompts"][arm])
    for r in rows:
        assert r["model"] == MODELS["0.5B"] and r["host"] == REV
        assert r["correct"] == correct(r["response"], r["expected"])
        assert r.get("pipe_response", r["response"]).strip() == r["response"].strip()
    earlier = [json.loads(r) for r in (folder / "lesson_0.5B.jsonl").read_text().splitlines()]
    reference = {r["case"]: r for r in earlier if r["pair"] == "new-1-0" and r["arm"] == "peer"}
    control = {r["case"]: r for r in rows if r["arm"] == "control"}
    assert len(reference) == len(control) == 4 and set(reference) == set(control)
    assert all(control[k]["prompt_sha256"] == v["prompt_sha256"] for k, v in reference.items())
    output = {}
    for k in variants(folder):
        display = {r["case"]: r["response"].strip() for r in rows if r["arm"] == k}
        assert set(display) == set(control)
        output[k] = {x.removeprefix("new-1-0-"): display[x] for x in sorted(display)}
    scores = {}
    for position in POSITIONS:
        for subset in ["gap", "ready"]:
            group = [
                r
                for r in rows
                if r["arm"].startswith(position + "-") and (r["kind"] == "gap") == (subset == "gap")
            ]
            assert len(group) == 6
            scores[position + "_" + subset] = dict(
                changed=sum(
                    r["response"].strip() != control[r["case"]]["response"].strip() for r in group
                ),
                copied=sum(correct(r["response"], r["arm"].split("-")[-1]) for r in group),
                correct=sum(r["correct"] for r in group),
                same_length=sum(r["prompt"] == control[r["case"]]["prompt"] for r in group),
            )
    return dict(
        repeated=sum(r["response"] == reference[k]["response"] for k, r in control.items()),
        responses=output,
        scores=scores,
        input=sum(r["prompt"] for r in rows),
        output=sum(r["generated"] for r in rows),
    )


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("folder", type=Path)
    ap.add_argument("--binary", type=Path)
    ap.add_argument("--host", type=Path)
    ap.add_argument("--gguf", type=Path)
    args = ap.parse_args()
    args.size = "0.5B"
    args.threads = 2
    if args.binary:
        args.binary = args.binary.resolve()
    if args.host or args.gguf:
        assert args.host and args.gguf and args.binary
        args.log = args.folder / "copy.jsonl"
        experiment(args, trials(args.folder, args.binary))
    summary = report(args.folder, args.binary)
    (args.folder / "copy.json").write_text(json.dumps(summary, indent=2) + "\n")
    print(summary)
