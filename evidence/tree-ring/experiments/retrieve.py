"""Controlled retrieval study, per question. The ranker never receives answer metadata."""

import csv
import math
import re
import sys
from collections import Counter
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

from embed import matrix
from inputs import load, vocabulary
from retention import audit
from tokenizers import Tokenizer

BUDGETS = (512, 2048, 8192)
ARMS = ("recent", "bm25", "dense", "hybrid", "short", "short_hybrid", "diverse")
WORD = re.compile(r"[^\W_]+", re.UNICODE)


@dataclass(frozen=True)
class Message:
    sid: int
    date: str
    role: str
    text: str


def unlabel(d):
    return d["question"], [
        Message(sid, timestamp[:10], m["role"], m["content"])
        for sid, (timestamp, session) in enumerate(zip(d["haystack_dates"], d["haystack_sessions"]))
        for m in session
    ]


def words(s):
    return WORD.findall(s.lower())


def bm25(question, docs):
    q = set(words(question))
    wanted = []
    lengths = []
    df = Counter()
    for d in docs:
        tokens = words(d.text)
        f = Counter(t for t in tokens if t in q)
        df.update(f.keys())
        wanted.append(f)
        lengths.append(len(tokens))
    n = len(wanted)
    if not n:
        return []
    avg = max(1e-8, sum(lengths) / n)
    weight = {t: math.log1p((n - v + 0.5) / (v + 0.5)) for t, v in df.items()}
    return [
        math.fsum(
            weight[t] * tf * 2.2 / (tf + 1.2 * (0.25 + 0.75 * length / avg))
            for t, tf in row.items()
        )
        for row, length in zip(wanted, lengths)
    ]


def ranks(scores, dates, positive=False):
    return sorted(
        (i for i, v in enumerate(scores) if not positive or v > 0),
        key=lambda i: (float(scores[i]), dates[i], i),
        reverse=True,
    )


def rrf(a, b, dates):
    scores = [0.0] * len(dates)
    for ranking in (a, b):
        for r, i in enumerate(ranking, 1):
            scores[i] += 1 / (60 + r)
    return ranks(scores, dates)


def diversify(ranking, docs):
    seen = set()
    first = []
    rest = []
    for i in ranking:
        k = docs[i].sid
        (rest if k in seen else first).append(i)
        seen.add(k)
    return first + rest


def rank(question, docs, doc_vectors, query_vector):
    dates = [m.date for m in docs]
    recency = sorted(range(len(docs)), key=lambda i: (dates[i], i), reverse=True)
    lexical = ranks(bm25(question, docs), dates, positive=True)
    dense = ranks(doc_vectors[:, 0, :] @ query_vector, dates)
    short = ranks(doc_vectors[:, 1, :] @ query_vector, dates)
    hybrid = rrf(lexical, dense, dates)
    result = dict(
        recent=recency,
        bm25=lexical,
        dense=dense,
        hybrid=hybrid,
        short=short,
        short_hybrid=rrf(lexical, short, dates),
        diverse=diversify(hybrid, docs),
    )
    for arm, items in result.items():
        assert len(set(items)) == len(items)
        if arm != "bm25":
            assert len(items) == len(docs)
    return result


def pack(order, costs, budget):
    used = 0
    chosen = []
    for i in order:
        if used + costs[i] <= budget:
            chosen.append(i)
            used += costs[i]
    return chosen, used


def diagnostic(d):
    # Position distinguishes repeated messages. Session labels are supplied as a set.
    positions = [
        (d["haystack_session_ids"][i], t.get("has_answer") is True)
        for i, s in enumerate(d["haystack_sessions"])
        for t in s
    ]
    marked = {i for i, (_, g) in enumerate(positions) if g}
    sids = [k for k, _ in positions]
    gold = set(d["answer_session_ids"])
    return sids, marked, gold


def run(root, out):
    data = load(root)
    index = vocabulary(data)
    vectors, lengths = matrix(root, index)
    token = Tokenizer.from_file(str(root / "models/tokenizer.json"))
    token.no_padding()
    token.no_truncation()

    @lru_cache(maxsize=20000)
    def header(date, role):
        return len(token.encode(f"[{date}] {role}\n", add_special_tokens=False).ids)

    _, age_rows = audit(data)
    oldest = {x["row"]: x["oldest"] for x in age_rows}
    statistics = Counter()
    rows = []
    for i, d in enumerate(data):
        question, docs = unlabel(d)
        ids = [index[m.text] for m in docs]
        body = [int(lengths[k]) for k in ids]
        costs = [k + header(m.date, m.role) for k, m in zip(body, docs)]
        statistics.update(
            dict(
                body_pieces=sum(body),
                reading_pieces=sum(costs),
                turns=len(docs),
                dense_key_pieces=sum(min(k, 254) for k in body),
                short_key_pieces=sum(min(k, 46) for k in body),
            )
        )
        if i % 40 == 0:
            for j in range(0, len(docs), 31):
                m = docs[j]
                expected = len(
                    token.encode(f"[{m.date}] {m.role}\n{m.text}\n", add_special_tokens=False).ids
                )
                assert expected == costs[j]
        orders = rank(question, docs, vectors[ids], vectors[index[question], 0])
        # Freeze all selections before looking at answer labels.
        selections = [
            (name, b, *pack(order, costs, b)) for name, order in orders.items() for b in BUDGETS
        ]
        abstain = d["question_id"].endswith("_abs")
        sids, marked, gold = diagnostic(d)
        agree = {sids[p] for p in marked} == gold
        for arm, b, selected, spent in selections:
            assert spent <= b and spent == sum(costs[j] for j in selected)
            hits = len(set(selected) & marked)
            shits = len({sids[j] for j in selected} & gold)
            rows.append(
                dict(
                    row=i,
                    kind=d["question_type"],
                    unanswerable=int(abstain),
                    aligned=int(agree) if not abstain else "",
                    oldest_days=oldest.get(i, ""),
                    arm=arm,
                    budget=b,
                    used=spent,
                    picked=len(selected),
                    total_cost=sum(costs),
                    marked_cost=sum(costs[j] for j in marked) if not abstain else "",
                    turns_hit=hits if not abstain else "",
                    turns=len(marked) if not abstain else "",
                    sessions_hit=shits if not abstain else "",
                    sessions=len(gold) if not abstain else "",
                )
            )
        if i % 100 == 99:
            print("questions", i + 1, flush=True)
    with (out / "retrieval.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    import json

    (out / "corpus.json").write_text(
        json.dumps(dict(**statistics, unique_texts_with_questions=len(index)), indent=2) + "\n"
    )


if __name__ == "__main__":
    run(Path(sys.argv[1]), Path(sys.argv[2]))
