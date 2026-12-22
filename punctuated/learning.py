"""Bounded policy synthesis. Training and evaluation never share a case."""
from collections import Counter
from itertools import combinations

from .contracts import require


def matches(rule, task):
    return set(rule["all"]) <= set(task["signals"])


def choose(cfg, rules, task):
    decisions = {rule["action"] for rule in rules if matches(rule, task)}
    if len(decisions) > 1:
        return None  # Conflicting lessons require a person, never a silent tie-break.
    return next(iter(decisions), cfg["default"])


def caught(row, pick):
    return pick is not None and row["outcomes"].get(pick) is True


def opportunity(cfg, rows):
    recent = rows[-cfg["trigger"]["window"]:]
    misses = Counter()
    for row in recent:
        if not caught(row, row["pick"]):
            misses.update(k for k, passed in row["outcomes"].items() if passed)
    needed = cfg["trigger"]["misses"]
    return sorted(k for k, n in misses.items() if n >= needed)


def score(rows, decisions):
    require(len(rows) == len(decisions), "Missing decision")
    wins, losses, protected, misses, conflicts = [], [], [], [], []
    for row, pick in zip(rows, decisions, strict=True):
        name = row["id"]
        if pick is None:
            conflicts.append(name)
        old, new = caught(row, row["pick"]), caught(row, pick)
        (protected if old and new else losses if old else wins if new else misses).append(name)
    return dict(wins=wins, losses=losses, preserved=protected, missed=misses,
                conflicts=conflicts, parent=len(protected) + len(losses),
                correct=len(protected) + len(wins), total=len(rows))


def propose(cfg, current, rows, actions, teachers=None):
    """Search conjunctions of up to two visible signals. No labels from future tasks."""
    candidates = []
    for action in actions:
        supports = [r for r in rows if not caught(r, r["pick"]) and caught(r, action)]
        guards = {terms for r in supports for n in (1, 2)
                  for terms in combinations(r["task"]["signals"], n)}
        for terms in sorted(guards):
            rule = dict(all=list(terms), action=action)
            tested = [choose(cfg, current + [rule], r["task"]) for r in rows]
            results = score(rows, tested)
            if results["losses"] or results["conflicts"] or len(results["wins"]) < cfg["trigger"]["misses"]:
                continue
            examples = [r for r in supports if matches(rule, r["task"])]
            donors = sorted({who for r in examples for who, choice in r["votes"].items()
                             if teachers and who in teachers and choice == action})
            if teachers and not donors:
                continue
            rank = (-len(results["wins"]), len(terms), action, terms)
            candidates.append((rank, dict(rule=rule, taught_by=donors, training=results)))
    return min(candidates, key=lambda c: c[0])[1] if candidates else None


def burst(cfg, current, rows):
    actions = opportunity(cfg, rows)
    require(actions, "Stay in stasis until the miss threshold is met")
    require(any(caught(r, r["pick"]) for r in rows), "Keep a successful boundary case for review")
    team = propose(cfg, current, rows, actions, {"builder", "challenger"})
    solo = propose(cfg, current, rows, actions, {"solo", "retry"})
    direct = propose(cfg, current, rows, actions)
    selected = team or (None if cfg["require_peer"] else direct)
    require(selected is not None, "No supported, non-regressing lesson. Keep the parent")
    selected = dict(selected, origin="peer" if team else "feedback")
    copied = selected["rule"]["action"]
    return dict(selected=selected, solo=solo, feedback=direct, copy=copied,
                copy_training=score(rows, [copied] * len(rows)))


def predictions(cfg, rules, plan, task):
    def run(lesson):
        return choose(cfg, rules + ([lesson["rule"]] if lesson else []), task)
    return dict(candidate=run(plan["selected"]), solo=run(plan["solo"]),
                feedback=run(plan["feedback"]), copy=plan["copy"])
