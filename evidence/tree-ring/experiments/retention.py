"""Diagnostic coverage ceilings for blanket deletion, measured in calendar days."""

import json
import sys
from collections import Counter
from datetime import date
from pathlib import Path

from inputs import load

DAYS = (1, 7, 30, 90, 180, None)


def day(ts):
    return date.fromisoformat(ts[:10].replace("/", "-"))


def audit(data):
    assert len(data) == len({d["question_id"] for d in data}) == 500
    rows = []
    checks = Counter()
    for i, d in enumerate(data):
        ids = d["haystack_session_ids"]
        times = d["haystack_dates"]
        turns = d["haystack_sessions"]
        n = len(ids)
        assert n == len(times) == len(turns)
        checks["sessions"] += n
        checks["turns"] += sum(map(len, turns))
        checks["questions_with_duplicate_session_id"] += int(len(set(ids)) != n)
        time = d["question_date"]
        checks["sessions_later_by_clock"] += sum(t > time for t in times)
        assert all(day(t) <= day(time) for t in times)
        if d["question_id"].endswith("_abs"):
            checks["unanswerable"] += 1
            continue
        checks["answerable"] += 1
        matched = [sum(t.get("has_answer") is True for t in s) for s in turns]
        gold = {s for s, k in zip(ids, matched) if k}
        agreed = gold == set(d["answer_session_ids"])
        checks["answerable_labels_agree"] += int(agreed)
        checks["answerable_marked_later_by_clock"] += int(
            any(k and t > time for k, t in zip(matched, times))
        )
        checks["marked_turns"] += sum(matched)
        ages = [(day(time) - day(t)).days for t in times]
        chars = [sum(len(t["content"]) for t in s) for s in turns]
        oldest = max(a for a, k in zip(ages, matched) if k)
        rows.append(
            dict(
                row=i,
                kind=d["question_type"],
                agreed=agreed,
                oldest=oldest,
                kept=[
                    sum(c for c, a in zip(chars, ages) if limit is None or a < limit)
                    for limit in DAYS
                ],
                marked_kept=[
                    sum(k for k, a in zip(matched, ages) if limit is None or a < limit)
                    for limit in DAYS
                ],
            )
        )

    def table(group):
        total_text = sum(q["kept"][-1] for q in group)
        return [
            dict(
                days=limit,
                questions=len(group),
                all_marked=sum(limit is None or q["oldest"] < limit for q in group),
                marked_kept=sum(q["marked_kept"][j] for q in group),
                fraction_characters=round(sum(q["kept"][j] for q in group) / total_text, 6),
            )
            for j, limit in enumerate(DAYS)
        ]

    return dict(
        audit=dict(checks),
        maximum_age=max(q["oldest"] for q in rows),
        all=table(rows),
        aligned=table([q for q in rows if q["agreed"]]),
        by_type={
            kind: table([q for q in rows if q["kind"] == kind])
            for kind in sorted(set(q["kind"] for q in rows))
        },
    ), rows


if __name__ == "__main__":
    stats, _ = audit(load(Path(sys.argv[1])))
    Path(sys.argv[2]).write_text(json.dumps(stats, indent=2) + "\n")
    print(stats["audit"])
    for result in stats["all"]:
        print(result)
