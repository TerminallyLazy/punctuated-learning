"""Post-hoc check of the association between evidence labels and speaker."""

import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

from inputs import load


def analyze(data):
    counts = defaultdict(Counter)
    for task in data:
        if task["question_id"].endswith("_abs"):
            continue
        roles = set()
        for name in [task["question_type"], "all"]:
            item = counts[name]
            item["questions"] += 1
            for s in task["haystack_sessions"]:
                for t in s:
                    item[t["role"] + "_messages"] += 1
                    if t.get("has_answer") is True:
                        item[t["role"] + "_marked"] += 1
                        roles.add(t["role"])
            assert roles
            item["only_" + next(iter(roles)) if len(roles) == 1 else "both_roles"] += 1
    return {k: dict(counts[k]) for k in sorted(counts)}


if __name__ == "__main__":
    result = analyze(load(Path(sys.argv[1])))
    Path(sys.argv[2]).write_text(json.dumps(result, indent=2) + "\n")
    print(result["all"])
