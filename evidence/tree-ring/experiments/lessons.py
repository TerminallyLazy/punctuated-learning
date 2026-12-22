"""External lesson memory from confirmed earlier responses, with the donor absent."""

import argparse
import json
import random
import re
from pathlib import Path

from exceptions import MODELS, REV, correct, experiment, fixtures

DOMAINS = (
    (
        "festival.gate",
        "entry gate",
        ("Lotus", "River", "Cloud", "Garden"),
        "festival weekends",
        "a quiet weekday",
        "a festival weekend",
    ),
    (
        "parcel.packaging",
        "packaging material",
        ("paper", "foam", "cloth", "cork"),
        "fragile parcels",
        "a standard parcel",
        "a fragile parcel",
    ),
    (
        "reception.desk",
        "welcome desk",
        ("Harbor", "Lake", "Plaza", "Hill"),
        "visiting artists",
        "a local resident",
        "a visiting artist",
    ),
    (
        "print.typeface",
        "typeface",
        ("Arial", "Impact", "Georgia", "Verdana"),
        "poster titles",
        "a body paragraph",
        "a poster title",
    ),
)
RULE = "If the condition matches, give the exception value. Otherwise give the usual value. If no record is provided, answer UNKNOWN."
WARNING = "The earlier error was repeating the same value for a routine case and an exceptional case. Check which condition holds before choosing."
COLORS = re.compile(r"\b(red|yellow|blue|green)\b", re.I)
ARMS = ("bare", "own", "peer", "rule", "diagnosis")


def load_prior(root):
    rows = {}
    for size, digest in MODELS.items():
        data = [
            json.loads(line) for line in (root / f"exception_{size}.jsonl").read_text().splitlines()
        ]
        choices = [
            r
            for r in data
            if r["arm"] == "compact" and r["domain"] == "label.color" and r["kind"] != "gap"
        ]
        assert len(choices) == 8
        for r in choices:
            assert (
                r["model"] == digest
                and r["host"] == REV
                and r["correct"] == correct(r["response"], r["expected"])
            )
            rows[size, r["case"]] = r
    assert len(rows) == 16
    return rows


def cards(root):
    rows = load_prior(root)
    matched = {}
    costs = {}
    for arm, size, ix in [("own", "0.5B", (2, 3)), ("peer", "1.5B", (0, 1))]:
        examples = []
        inp = out = 0
        for i in ix:
            ids = [f"pair-2-{i}-{k}" for k in ("default", "exception")]
            by_size = {k: [rows[k, c] for c in ids] for k in MODELS}
            assert all(r["correct"] for r in by_size["1.5B"])
            assert all(r["correct"] for r in by_size["0.5B"]) == (arm == "own")
            small = [r["response"] for r in by_size["0.5B"]]
            if arm == "peer":
                assert small[0] == small[1]
            assert all(r["correct"] for r in by_size[size])
            normal, special = [r["response"].strip().removesuffix(".") for r in by_size[size]]
            assert normal != special and COLORS.fullmatch(normal) and COLORS.fullmatch(special)
            assert normal == ("red", "blue", "yellow", "green")[i]
            assert special == ("blue", "yellow", "green", "red")[i]
            inp += sum(r["prompt"] for r in by_size[size])
            out += sum(r["generated"] for r in by_size[size])
            parts = [
                f"The usual label color is {normal}.",
                f"For urgent shipments, the label color is {special}.",
            ]
            if i % 2:
                parts.reverse()
            examples.append(
                " ".join(parts) + f"\nRoutine shipment? {normal}\nUrgent shipment? {special}"
            )
        matched[arm] = "Verified examples from an earlier task\n" + "\n".join(examples)
        costs[arm] = dict(model=size, prior_calls=4, input=inp, output=out)
    assert COLORS.sub("COLOR", matched["peer"]) == COLORS.sub("COLOR", matched["own"])
    assert matched["peer"] != matched["own"]
    mapped = {"bare": "", **matched, "rule": RULE, "diagnosis": WARNING + "\n" + matched["peer"]}
    return mapped, costs


def changed(i, field, normal, condition, alt, plain, special):
    if i <= 1:
        return plain, special
    if i == 2:
        return (
            f"Most guests should go to the {normal} desk.",
            f"Only {condition} should use the {alt} desk.",
        )
    return f"Use {normal} as the standard typeface.", f"Switch to {alt} when printing {condition}."


def prepare(root, binary, size):
    prefixes, _ = cards(root)
    arms = ARMS if size == "0.5B" else ("bare",)
    cases = list(fixtures(binary, domains=DOMAINS, reword=changed, series="new"))
    assert len(cases) == 40 and len({c["case"] for c in cases}) == 40
    for c in cases:
        plain = c["prompts"]["compact"]
        assert not COLORS.search(plain) and not COLORS.search(c["expected"])
        c["prompts"] = {
            k: (prefixes[k] + "\n\nNew task\n" if prefixes[k] else "") + plain for k in arms
        }
        assert all(t.endswith(plain) for t in c["prompts"].values())
    trials = [(c, k) for c in cases for k in arms]
    random.Random(20261223).shuffle(trials)
    return trials


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("host", type=Path)
    ap.add_argument("binary", type=Path)
    ap.add_argument("gguf", type=Path)
    ap.add_argument("size", choices=list(MODELS))
    ap.add_argument("log", type=Path)
    ap.add_argument("--earlier", type=Path, default=Path(__file__).resolve().parents[1] / "results")
    ap.add_argument("--threads", type=int, default=2)
    args = ap.parse_args()
    experiment(args, prepare(args.earlier, args.binary.resolve(), args.size))
