"""Turn the observed choices into offline reader cards, retaining every rotation and prompt checksum."""

import hashlib
import json

from focus import quotation
from incidents import plan, ROOT, SPECS, BANK, FIELDS
from reading import pack, SYSTEM


def cards():
    folder = ROOT / "results"
    records = json.loads((folder / "current.json").read_text())["lessons"]
    indexes = {(c, k, i): (q, t) for c, k, i, _, q, t in plan()}
    forms = {}
    for name in ("incidents", "incident_focus"):
        for line in (folder / (name + ".jsonl")).read_text().splitlines():
            r = json.loads(line)
            c, k, i, a = [r[y] for y in ["case", "kind", "rotation", "arm"]]
            raw = json.dumps(records[c]["source"])
            question, correct = indexes[c, k, i]
            brief = quotation(raw, k) if a == "quote" else pack(raw, a)
            prompt = (
                f"Case: {SPECS[c]['title']}\nEvidence\n{brief}\n\nQuestion\n{question}"
            )
            assert (
                hashlib.sha256((SYSTEM + "\n" + prompt).encode()).hexdigest()
                == r["prompt_sha256"]
            )
            lines = question.splitlines()
            assert r["expected"] == correct and question.startswith(
                BANK[c][FIELDS.index(k)][0]
            )
            key = c + "/" + k
            if key not in forms:
                forms[key] = dict(
                    question=lines[0], answer=BANK[c][FIELDS.index(k)][1], conditions={}
                )
            view = forms[key]["conditions"].setdefault(
                a, dict(evidence=brief, rotations=[None] * 3)
            )
            assert view["rotations"][i] is None and view["evidence"] == brief
            choice = r["response"].strip()
            response = (
                lines[1 + "ABC".index(choice)][3:]
                if choice in ("A", "B", "C")
                else "No valid letter"
            )
            view["rotations"][i] = dict(
                correct=r["correct"],
                output=choice,
                target=correct,
                answer=response,
                tokens=r["prompt"],
            )
    assert len(forms) == 10
    for row in forms.values():
        assert all(
            all(condition["rotations"]) for condition in row["conditions"].values()
        )
    return forms
