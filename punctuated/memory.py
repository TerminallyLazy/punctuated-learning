"""Short, attributable memory for the next agent. No hosted embeddings or vector store."""
from __future__ import annotations

from datetime import datetime
import math
from pathlib import Path
import re

from .contracts import encode, file_hash, prose, require, stamp
from .notes import visible

MODELS = {
    "mini.onnx": "b941bf19f1f1283680f449fa6a7336bb5600bdcd5f84d10ddc5cd72218a0fd21",
    "tokenizer.json": "be50c3628f2bf5bb5e3a7f17b1f74611b2561a3a27eeab05e5aa30f411572037"
}


class MiniLM:
    """Optional pinned, local all-MiniLM-L6-v2 encoder. Embeddings live for this query only."""
    def __init__(self, folder):
        import onnxruntime as ort
        from tokenizers import Tokenizer
        root = Path(folder)
        for name, expected in MODELS.items():
            require(file_hash(root / name) == expected, "Unexpected encoder file")
        self.tokenizer = Tokenizer.from_file(str(root / "tokenizer.json"))
        self.tokenizer.no_padding()
        self.tokenizer.no_truncation()
        settings = ort.SessionOptions()
        settings.intra_op_num_threads = 1
        settings.inter_op_num_threads = 1
        self.model = ort.InferenceSession(str(root / "mini.onnx"), settings,
                                          providers=["CPUExecutionProvider"])

    def __call__(self, text):
        import numpy as np
        ids = self.tokenizer.encode(text, add_special_tokens=False).ids[:254]
        x = np.asarray([[101, *ids, 102]], dtype=np.int64)
        vector = self.model.run(["last_hidden_state"], dict(
            input_ids=x, attention_mask=np.ones_like(x), token_type_ids=np.zeros_like(x)
        ))[0][0].mean(axis=0)
        return vector / max(float(np.linalg.norm(vector)), 1e-8)


def terms(text, concepts):
    parts = set(re.findall(r"[^\W_]+", text.casefold()))
    parts -= set("a an to and was of in the my when why did is do this with which for".split())
    for concept, names in concepts.items():
        if parts & set([concept, *names]):
            parts.add(concept)
    return parts


def observations(view, cut, bound, history):
    for name, event in view.observed.items():
        if name in view.revoked or event["expires"] <= cut or event["time"] > bound:
            continue
        if not history and (view.predicted[name]["epoch"] != view.epoch or event["due"] <= cut):
            continue
        row = view.row(name, history=history)
        context = " ".join((row["task"]["summary"], *row["task"]["signals"], row["why"]))
        item = dict(id=row["id"], utc=row["time"], trial=row["proof"], subject=row["subject"],
                    task=row["task"]["summary"], first=row["pick"],
                    worked=[k for k, result in row["outcomes"].items() if result],
                    failed=[k for k, result in row["outcomes"].items() if not result],
                    explanation=row["why"], source=row["verifier"], version=row["version"])
        voices = view.voices(row, bound)
        if voices:
            item["contributors"] = voices
        yield event["seq"], context, item


def reports(view, bound):
    for item in visible(view, bound):
        context = " ".join((item["text"], *item["tags"], item["why"] or "", item["source"]))
        yield view.notes[item["id"]]["seq"], context, item


def retrieve(view, query, *, before=None, budget=1800, encoder=None, notes=False):
    prose(query)
    require(type(budget) is int and 128 <= budget <= 6000, "Use 128 to 6000 UTF-8 bytes")
    require(type(notes) is bool, "Invalid note flag")
    notes = notes or "actions" not in view.cfg
    cut = stamp(view.tx.time)
    if before is not None:
        require(type(before) is str and before.strip(), "Expected a UTC cutoff")
        bound = stamp(datetime.fromisoformat(before))
        require(bound <= cut, "Requested time is in the future")
    else:
        if notes:
            view.check_scope()
        else:
            view.ready()
        bound = cut
    concepts = view.cfg["concepts"]
    wanted = terms(query, concepts)
    query_vector = encoder(query) if encoder else None
    ranked = []
    records = reports(view, bound) if notes else observations(view, cut, bound, before is not None)
    for seq, text, item in records:
        bag = terms(text, concepts)
        overlap = len(bag & wanted) / math.sqrt(max(1, len(bag) * len(wanted)))
        relevance = overlap
        if encoder:
            similarity = float(query_vector @ encoder(text))
            if not overlap and similarity < 0.40:
                continue
            relevance = 0.55 * overlap + 0.45 * max(0, similarity)
        if relevance > 0:
            ranked.append((relevance, seq, item))

    packet = dict(use="unverified_history" if notes else "history_only" if before else "observations_only",
                  method="hybrid" if encoder else "terms", items=[], omitted=len(ranked))
    require(len(encode(packet)) <= budget, "Budget insufficient for the header")
    for _, _, item in sorted(ranked, reverse=True):
        proposed = dict(packet, items=packet["items"] + [item], omitted=packet["omitted"] - 1)
        if len(encode(proposed)) > budget:
            break  # No partial records. Never replace the best match with a shorter near miss.
        packet = proposed
    if not before:
        view.check_scope()
    return packet
