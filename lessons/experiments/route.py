"""Local case discovery. Never index observations, reasons, chats or recommendations.

Matching a title can suggest a check. Only the checked reader can return a brief.
"""

import argparse
from collections import Counter
import hashlib
import json
import math
from pathlib import Path
import re
import sys

from catalog import CASES, REGISTRY

ROOT = Path(__file__).resolve().parents[1]
MODELS = {
    "mini.onnx": "b941bf19f1f1283680f449fa6a7336bb5600bdcd5f84d10ddc5cd72218a0fd21",
    "tokenizer.json": "be50c3628f2bf5bb5e3a7f17b1f74611b2561a3a27eeab05e5aa30f411572037",
}
LABELS = list(CASES)
CARDS = [f"{x['title']}. {', '.join(x['terms'])}. {x['tried']}" for x in CASES.values()]
STOP = set(
    "what this that the a are when and will for about can in how was to my our may why which where who do is i with at on or of did were we be from one as by after before it has an if its new".split()
)


def expanded(all_cases=False):
    registry = dict(REGISTRY)
    if all_cases:
        from guide_version import KEY, DEFINITION
        from cutoff_probe import KEY as STOP, SPEC

        registry.update({KEY: DEFINITION, STOP: SPEC})
    LABELS[:] = list(registry)
    CARDS[:] = [
        f"{x['title']}. {', '.join(x['terms'])}. {x['tried']}"
        for x in registry.values()
    ]


def tokens(s):
    return set(re.findall(r"[a-z0-9_]+", s.casefold())) - STOP


def lexical(query):
    docs = [tokens(c) for c in CARDS]
    count = Counter(w for doc in docs for w in doc)

    def weight(w):
        return math.log((len(CARDS) + 1) / (count[w] + 1)) + 1

    def score(ws):
        return sum(weight(w) ** 2 for w in sorted(ws))

    q = tokens(query)
    return [score(q & doc) / max(1, math.sqrt(score(q) * score(doc))) for doc in docs]


class Encoder:
    def __init__(self, root):
        import onnxruntime as ort
        from tokenizers import Tokenizer

        for name, expected in MODELS.items():
            with (root / name).open("rb") as f:
                actual = hashlib.file_digest(f, "sha256").hexdigest()
            if actual != expected:
                raise ValueError("unexpected local encoder files")
        self.tokenizer = Tokenizer.from_file(str(root / "tokenizer.json"))
        self.tokenizer.no_padding()
        self.tokenizer.no_truncation()
        opts = ort.SessionOptions()
        opts.intra_op_num_threads = 1
        opts.inter_op_num_threads = 1
        self.model = ort.InferenceSession(
            str(root / "mini.onnx"), opts, providers=["CPUExecutionProvider"]
        )
        self.vectors = [self.encode(c) for c in CARDS]

    def encode(self, text):
        import numpy as np

        ids = self.tokenizer.encode(text, add_special_tokens=False).ids
        if len(ids) > 254:
            raise ValueError("use a short question")
        x = np.asarray([[101, *ids, 102]], dtype=np.int64)
        vector = self.model.run(
            ["last_hidden_state"],
            dict(
                input_ids=x,
                attention_mask=np.ones_like(x),
                token_type_ids=np.zeros_like(x),
            ),
        )[0][0].mean(axis=0)
        return vector / max(float(np.linalg.norm(vector)), 1e-8)


def rank(scores):
    return sorted(zip(LABELS, scores), key=lambda x: -x[1])


def propose(q, encoder=None):
    if not 0 < len(q.strip()) <= 600 or not q.isprintable():
        raise ValueError("use one short task description")
    sparse = lexical(q)
    groups = {"words": sparse}
    if encoder:
        vec = encoder.encode(q)
        dense = [float(d @ vec) for d in encoder.vectors]
        groups.update(
            semantic=dense, combined=[a + 0.55 * b for a, b in zip(dense, sparse)]
        )
    leaders = {}
    for name, values in groups.items():
        first, second = rank(values)[:2]
        minimum = {"words": 0.115, "semantic": 0.40, "combined": 0.44}[name]
        margin = {"words": 0.04, "semantic": 0.06, "combined": 0.065}[name]
        suggest = first[1] >= minimum and first[1] - second[1] >= margin
        leaders[name] = dict(
            best=first[0] if first[1] > 0 else None,
            score=round(first[1], 4),
            margin=round(first[1] - second[1], 4),
            suggested=first[0] if suggest else None,
        )
    return leaders


def evaluate(model, out):
    dataset = (
        "data/ten.json"
        if len(LABELS) == 10
        else (
            "data/expanded.json" if len(LABELS) > len(CASES) else "data/questions.json"
        )
    )
    questions = json.loads((ROOT / dataset).read_text())
    rows = [
        dict(query=q, expected=k if k != "none" else None, modes=propose(q, model))
        for k, qs in questions.items()
        for q in qs
    ]
    summary = {}
    for mode in rows[0]["modes"]:
        totals = Counter()
        for row in rows:
            expected = row["expected"]
            leader = row["modes"][mode]
            if expected:
                totals["in_scope"] += 1
                totals["top_correct"] += int(leader["best"] == expected)
                totals[
                    "right"
                    if leader["suggested"] == expected
                    else "wrong"
                    if leader["suggested"]
                    else "abstain"
                ] += 1
            else:
                totals["unrelated"] += 1
                totals["false_suggestion"] += int(leader["suggested"] is not None)
        summary[mode] = dict(totals)
    print(json.dumps(summary, indent=2))
    out.write_text(
        json.dumps(
            dict(encoder=MODELS, results=summary, individual=rows),
            indent=2,
            ensure_ascii=False,
        )
        + "\n"
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--models", type=Path)
    p.add_argument("--evaluate", type=Path, metavar="OUTPUT")
    p.add_argument(
        "--expanded", action="store_true", help="include the implicit project check"
    )
    p.add_argument(
        "--all-cases", action="store_true", help="also include the two local incidents"
    )
    a = p.parse_args()
    if a.expanded or a.all_cases:
        expanded(a.all_cases)
    enc = Encoder(a.models) if a.models else None
    if a.evaluate:
        evaluate(enc, a.evaluate)
    else:
        q = sys.stdin.read(602).strip()
        res = propose(q, enc)
        print(json.dumps({"advisory_only": True, "results": res}, indent=2))
