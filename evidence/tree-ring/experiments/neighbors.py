"""Post-hoc test of nearby messages, with a strict session boundary."""

import csv
import json
import sys
from collections import Counter
from functools import lru_cache
from pathlib import Path

from embed import matrix
from inputs import load, vocabulary
from retrieve import diagnostic, pack, rank, unlabel
from tokenizers import Tokenizer


def neighbor(i, mode, docs):
    if mode == "base":
        return None
    if mode == "exchange":
        if docs[i].role not in ("assistant", "user"):
            return None
        backwards = docs[i].role == "assistant"
        j = i - 1 if backwards else i + 1
        expected = "user" if backwards else "assistant"
    elif mode in ("back", "forward"):
        j = i - 1 if mode == "back" else i + 1
        expected = None
    else:
        raise ValueError(mode)
    if j < 0 or j >= len(docs) or docs[i].sid != docs[j].sid:
        return None
    return j if expected is None or docs[j].role == expected else None


def expand(order, mode, docs):
    items = {}
    for i in order:
        items[i] = None
        j = neighbor(i, mode, docs)
        if j is not None:
            items[j] = None
    assert set(items) == set(order)
    return list(items)


def run(root, out):
    data = load(root)
    index = vocabulary(data)
    vectors, lengths = matrix(root, index)
    tok = Tokenizer.from_file(str(root / "models/tokenizer.json"))
    tok.no_padding()
    tok.no_truncation()

    @lru_cache(maxsize=20000)
    def header(date, role):
        return len(tok.encode(f"[{date}] {role}\n", add_special_tokens=False).ids)

    with (out / "retrieval.csv").open() as f:
        ref = {
            (int(x["row"]), x["arm"]): x
            for x in csv.DictReader(f)
            if x["unanswerable"] == "0"
            and x["arm"] in ("hybrid", "diverse")
            and x["budget"] == "2048"
        }
    assert len(ref) == 940
    rows = []
    notes = Counter()
    for i, item in enumerate(data):
        if (i, "hybrid") not in ref:
            continue
        q, docs = unlabel(item)
        ids = [index[d.text] for d in docs]
        costs = [int(lengths[k]) + header(m.date, m.role) for k, m in zip(ids, docs)]
        rankings = rank(q, docs, vectors[ids], vectors[index[q], 0])
        views = [
            (k, m, *pack(expand(rankings[k], m, docs), costs, 2048))
            for k in ("hybrid", "diverse")
            for m in ("base", "back", "forward", "exchange")
        ]
        sids, marked, gold = diagnostic(item)
        for k, m, positions, spent in views:
            miss = marked - set(positions)
            sessions = gold & {sids[j] for j in positions}
            check = ref[i, k]
            if m == "base":
                assert (len(positions), spent, len(marked) - len(miss), len(sessions)) == tuple(
                    int(check[col]) for col in ("picked", "used", "turns_hit", "sessions_hit")
                )
                if k == "diverse" and miss and sessions == gold:
                    notes["session_pass_message_fail"] += 1
                    notes["missing"] += len(miss)
                    notes.update("missing_" + docs[j].role for j in miss)
                    for mode in ("back", "forward", "adjacent"):
                        directions = ("back", "forward") if mode == "adjacent" else (mode,)
                        near = {neighbor(j, s, docs) for j in positions for s in directions}
                        notes[mode + "_all"] += int(miss <= near)
                        notes[mode + "_any"] += int(bool(miss & near))
            rows.append(
                dict(
                    row=i,
                    kind=item["question_type"],
                    control=k,
                    mode=m,
                    all_turns=int(not miss),
                    all_sessions=int(sessions == gold),
                    spent=spent,
                    picked=len(positions),
                )
            )
    with (out / "neighbors.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    (out / "adjacency.json").write_text(json.dumps(notes, indent=2) + "\n")


def report(out):
    with (out / "neighbors.csv").open() as f:
        rows = [{k: int(v) if v.isdigit() else v for k, v in r.items()} for r in csv.DictReader(f)]
    assert len(rows) == 470 * 8 and all(0 <= r["spent"] <= 2048 for r in rows)
    results = {}
    for k in ("hybrid", "diverse"):
        views = {}
        for m in ("base", "back", "forward", "exchange"):
            group = [x for x in rows if x["mode"] == m and x["control"] == k]
            assert len(group) == len(set(r["row"] for r in group)) == 470
            if m == "base":
                base = group
            assert [x["row"] for x in group] == [x["row"] for x in base]
            diff = [x["all_turns"] - y["all_turns"] for x, y in zip(group, base, strict=True)]
            views[m] = dict(
                all_turns=sum(x["all_turns"] for x in group),
                all_sessions=sum(x["all_sessions"] for x in group),
                gains=diff.count(1),
                losses=diff.count(-1),
                mean_used=round(sum(x["spent"] for x in group) / len(group), 2),
            )
        results[k] = views
    (out / "neighbors.json").write_text(json.dumps(results, indent=2) + "\n")
    return results


if __name__ == "__main__":
    paths = list(map(Path, sys.argv[1:]))
    if len(paths) > 1:
        run(*paths)
    print(report(paths[-1]))
