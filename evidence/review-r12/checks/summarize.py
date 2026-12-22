"""Derive the review tables from the five saved suite records. Writes JSON to stdout."""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from verify import HERE, SUITES, load, verify


def summarize(rows):
    verify(rows)
    writer = rows["handoff"]["result"]
    tests = writer["stages"] + [writer["final"]]
    stages = []
    for row in tests:
        trial = row["filing"]
        stages.append(
            {
                "stage": row["name"],
                "revision": row["report"]["revision"],
                "before": row["before"],
                "id": trial["id"],
                "review": trial["review"],
                "outcome": trial["body"]["outcome"],
                "citation": trial["body"]["source"],
                "quote": trial["body"]["observed"],
                "receipt": trial["body"]["receipt"],
                "measurements": row["report"]["tests"][0]["measurements"],
                "passed": row["report"]["tests"][0]["passed"],
                "contrast": trial["contrast"],
                "previous": trial["body"]["previous"],
            }
        )
    capture = rows["capture"]["result"]
    traces = []
    for run in capture["runs"]:
        if run["run"] not in {
            "traced-single",
            "traced-all",
            "invalid-wrong_key-1",
            "later-1",
            "later-2",
            "same-id-stop",
            "first-insertion",
        }:
            continue
        traces.append(
            {
                "run": run["run"],
                "published": run["published"],
                "case": run["case"],
                "reads": sum(e[0] == "read" for e in run["events"]),
                "measurements": sum(e[0] == "observe" for e in run["events"]),
                "drafts": sum(e[0] == "draft" for e in run["events"]),
                "trace": run["events"],
            }
        )
    display = writer["displays"]
    finder = {}
    for name in ("delivery", "timing"):
        turns = rows[name]["result"]["turns"]
        finder[name] = {
            "cases": len(turns),
            "requests": sum(t["requests"] for t in turns),
            "receipts": sum(t["receipts"] for t in turns),
            "calls": sum(t["calls"] for t in turns),
            "shown": sum(t["shown"] for t in turns),
            "sent": [t["stage"] for t in turns if t["requests"]],
        }
    compat = rows["compatibility"]
    return {
        "subject": compat["subject"],
        "tree": compat["tree"],
        "suites": {k: {"id": rows[k]["run"], "checks": len(rows[k]["events"])} for k in SUITES},
        "compatibility": {k: compat[k]["count"] for k in ("default", "feature")}
        | {"existing_warnings": len(compat["warnings"])},
        "limits": capture["limits"],
        "captures": len(capture["runs"]),
        "rejected": sum(not t["published"] for t in capture["runs"]),
        "traces": traces,
        "finder": finder,
        "boundaries": [
            {k: t[k] for k in ("stage", "calls", "status", "tokens", "needed")}
            for t in rows["timing"]["result"]["limits"]
        ],
        "writer": stages,
        "explanation": writer["explained"]["body"]["why"],
        "writer_calls": sum(v["calls"] for v in display),
        "writer_quotations": sum(v["action"] == "ask" and v["status"] == "ready" for v in display),
        "writer_abstentions": sum(v["status"] == "no_selection" for v in display),
        "stopped_calls": writer["stop"]["calls"],
    }


if __name__ == "__main__":
    print(
        json.dumps(summarize(load(HERE / "observed")), ensure_ascii=False, indent=2, sort_keys=True)
    )
