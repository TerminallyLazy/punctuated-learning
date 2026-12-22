"""Short-lived, unverified observations. There is no path from a note to a verdict."""
from collections import defaultdict
from datetime import timedelta

from .contracts import fingerprint, identifier, prose, require, stamp


def capture(view, text, *, source, outcome, tags, why, keep_days):
    view.check_scope()
    require(type(text) is str, "Expected a text observation")
    text = prose(" ".join(text.split()), 1000)
    why = prose(why, 300) if why is not None else None
    require(outcome in ("worked", "failed", "mixed", "unknown"), "Invalid reported outcome")
    require(type(tags) in (list, tuple) and len(tags) <= 12, "Use up to 12 short tags")
    tags = sorted({identifier(tag).casefold() for tag in tags})
    limit = view.cfg["retain_days"]
    days = min(7, limit) if keep_days is None else keep_days
    require(type(days) is int and 1 <= days <= limit, f"Choose 1 to {limit} days")
    observation = dict(text=text, source=identifier(source), reported=outcome, tags=tags, why=why)
    key = fingerprint(observation)
    require(key not in view.notes and key not in view.predicted, "Already recorded. Retention unchanged")
    expires = stamp(view.tx.time + timedelta(days=days))
    body = view.tx.put(observation, expires)
    view.tx.add("note", id=key, body=body, epoch=view.epoch, expires=expires)
    return dict(id=key, use="unverified_history", expires=expires)


def visible(view, through):
    now = stamp(view.tx.time)
    for key, event in view.notes.items():
        if key in view.revoked or event["expires"] <= now or event["time"] > through:
            continue
        data = view.tx.get(event["body"])
        require(fingerprint(data) == key, "Changed note")
        yield dict(id=key, utc=event["time"], expires=event["expires"], **data)


def questions(view):
    """Group distinct reports by operator tag. Repetition is a reason to measure only."""
    view.check_scope()
    groups = defaultdict(lambda: {"failed": {}, "worked": {}})
    for item in visible(view, stamp(view.tx.time)):
        label = item["reported"]
        if label not in ("worked", "failed") or view.notes[item["id"]]["epoch"] != view.epoch:
            continue
        for tag in item["tags"]:
            groups[tag][label].setdefault(item["text"].casefold(), item["id"])
    items = []
    for tag, group in sorted(groups.items()):
        if len(group["failed"]) < 2:
            continue
        items.append(dict(tag=tag, failures=list(group["failed"].values()),
                          successes=list(group["worked"].values()),
                          question=f"Can we reproduce the reported {tag} failures and preserve what worked?"))
    return dict(use="investigation_only", items=items)
