"""Query-blind, equal-capacity cache simulations. Run after retrieve.py."""

import csv
import json
import sys
from collections import deque
from functools import lru_cache
from pathlib import Path
from statistics import mean

from embed import matrix
from inputs import load, vocabulary
from report import compare
from retention import day
from retrieve import diagnostic, pack, rank, unlabel
from tokenizers import Tokenizer

CAPS = (8192, 32768, 65536)
PRIORITIES = ("newest", "sessions", "bands", "speaker", "both")
LIMIT = 2048


def rotate(queues):
    """One item per nonempty queue per round, in the supplied order."""
    remaining = deque(deque(v) for v in queues if v)
    result = []
    while remaining:
        q = remaining.popleft()
        result.append(q.popleft())
        if q:
            remaining.append(q)
    return result


def priorities(docs, today):
    order = sorted(range(len(docs)), key=lambda i: (docs[i].date, i), reverse=True)
    sessions = {}
    bands = [[], [], []]
    for i in order:
        m = docs[i]
        age = (today - day(m.date)).days
        if age < 0:
            raise ValueError("cannot retain a future input")
        sessions.setdefault(m.sid, []).append(i)
        bands[int(age >= 7) + int(age >= 35)].append(i)

    def by_speaker(sequence):
        return sorted(sequence, key=lambda j: docs[j].role != "user")

    out = dict(
        newest=order,
        sessions=rotate(sessions.values()),
        bands=rotate(bands),
        speaker=by_speaker(order),
        both=rotate([by_speaker(g) for g in bands]),
    )
    for choice in out.values():
        assert sorted(choice) == list(range(len(docs)))
    return out


def run(root, out):
    data = load(root)
    index = vocabulary(data)
    vectors, lengths = matrix(root, index)
    tokenizer = Tokenizer.from_file(str(root / "models/tokenizer.json"))
    tokenizer.no_padding()
    tokenizer.no_truncation()

    @lru_cache(maxsize=20000)
    def header(date, role):
        return len(tokenizer.encode(f"[{date}] {role}\n", add_special_tokens=False).ids)

    with (out / "retrieval.csv").open() as f:
        reference = {
            int(r["row"]): r
            for r in csv.DictReader(f)
            if r["arm"] == "hybrid" and r["budget"] == str(LIMIT) and r["unanswerable"] == "0"
        }
    assert len(reference) == 470
    rows = []
    for row, item in enumerate(data):
        if row not in reference:
            continue
        question, docs = unlabel(item)
        ids = [index[m.text] for m in docs]
        costs = [int(lengths[k]) + header(m.date, m.role) for k, m in zip(ids, docs)]
        orders = priorities(docs, day(item["question_date"]))
        plans = [(b, k, *pack(orders[k], costs, b)) for b in CAPS for k in PRIORITIES]
        # Rank and read after the cache contents have been fixed.
        cache = {}

        def read(positions):
            idx = tuple(sorted(positions))
            if idx not in cache:
                hit = rank(
                    question,
                    [docs[p] for p in idx],
                    vectors[[ids[p] for p in idx]],
                    vectors[index[question], 0],
                )["hybrid"]
                chosen, count = pack([idx[i] for i in hit], costs, LIMIT)
                cache[idx] = set(chosen), count
            return cache[idx]

        all_read, all_cost = read(range(len(docs)))
        results = [(b, k, r, sz, *read(r)) for b, k, r, sz in plans]
        sids, marked, gold = diagnostic(item)
        ref = reference[row]
        assert (
            len(marked),
            len(marked & all_read),
            len(all_read),
            all_cost,
            len(gold & {sids[n] for n in all_read}),
            sum(costs),
        ) == tuple(
            int(ref[k])
            for k in ("turns", "turns_hit", "picked", "used", "sessions_hit", "total_cost")
        )
        for cap, rule, kept, used, picked, spent in results:
            assert used <= cap and spent <= LIMIT and picked.issubset(kept)
            rows.append(
                dict(
                    row=row,
                    kind=item["question_type"],
                    cap=cap,
                    policy=rule,
                    used=used,
                    available=sum(costs),
                    picked=len(kept),
                    read_cost=spent,
                    turns=len(marked),
                    surviving=len(marked.intersection(kept)),
                    read=len(marked & picked),
                )
            )
        if len(rows) % (50 * len(CAPS) * len(PRIORITIES)) == 0:
            print("histories", len(rows) // 15, flush=True)
    with (out / "storage.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def describe(out):
    with (out / "storage.csv").open() as f:
        rows = [{k: int(v) if v.isdigit() else v for k, v in r.items()} for r in csv.DictReader(f)]
    assert len(rows) == 470 * len(CAPS) * len(PRIORITIES)
    for r in rows:
        assert 0 <= r["read"] <= r["surviving"] <= r["turns"] and r["turns"] > 0
        assert 0 <= r["read_cost"] <= min(r["used"], LIMIT) and r["used"] <= min(
            r["available"], r["cap"]
        )

    def metrics(subset):
        return dict(
            n=len(subset),
            surviving=sum(x["surviving"] == x["turns"] for x in subset),
            read=sum(x["read"] == x["turns"] for x in subset),
            mean_kept=round(mean(x["picked"] for x in subset), 2),
            mean_used=round(mean(x["used"] for x in subset), 2),
            proportion=round(
                sum(x["used"] for x in subset) / sum(x["available"] for x in subset), 6
            ),
            mean_read=round(mean(x["read_cost"] for x in subset), 2),
        )

    data = {"sizes": {}, "primary_paired": {}}
    for b in CAPS:
        groups = {}
        summary = {}
        for k in PRIORITIES:
            v = sorted(
                [r for r in rows if r["cap"] == b and r["policy"] == k], key=lambda r: r["row"]
            )
            assert len(v) == len(set(t["row"] for t in v)) == 470
            groups[k] = v
            summary[k] = dict(
                **metrics(v),
                by_type={
                    kind: metrics([t for t in v if t["kind"] == kind])
                    for kind in sorted(set(t["kind"] for t in v))
                },
            )
        data["sizes"][str(b)] = summary
        if b == 32768:
            for a, c in [("bands", "newest"), ("both", "speaker")]:
                assert [x["row"] for x in groups[a]] == [x["row"] for x in groups[c]]
                comp = {}
                for measure in ("surviving", "read"):

                    def ok(y):
                        return [t[measure] == t["turns"] for t in groups[y]]

                    comp[measure] = compare(ok(a), ok(c))
                data["primary_paired"][a + " minus " + c] = comp
    (out / "storage.json").write_text(json.dumps(data, indent=2) + "\n")
    return data


if __name__ == "__main__":
    if len(sys.argv) > 2:
        run(Path(sys.argv[1]), Path(sys.argv[2]))
    print(describe(Path(sys.argv[-1]))["primary_paired"])
