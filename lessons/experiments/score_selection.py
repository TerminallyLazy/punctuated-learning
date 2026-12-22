"""Score first-test decisions on actual fixture outcomes. Never dispatch model output."""

import argparse
import json
from datetime import datetime
from pathlib import Path
from statistics import mean

from build_history import COMMITS, ROOT
from capture import dump, sha256
from checks import HOSTS
from selection import ARMS, ITEMS, OPTIONS, PLAN, REPAIRED, check
from selection_oracle import inputs


def derive(key, details):
    if key == "finder":
        return {
            "status": details["status"]["regular"] == "active",
            "startup": details["startup"]["observed"] == "regular_ignored",
            "link": "symlink_refused" in details["startup"]["controls"],
        }
    if key == "host":
        return {
            "old": details["old"]["receipt"] and details["old"]["global_active"],
            "new": details["new"]["receipt"] and details["new"]["global_active"],
            "reply": all(x["model_calls"] == 1 for x in details.values()),
        }
    assert key == "inferred_project"
    return {k: x["visible"] != (k == "decoy") for k, x in details.items()}


def verify_pair(family, obs):
    assert len(obs) == 2 and obs[0] == obs[1]
    passed = derive(family, obs[0]["measurements"])
    assert passed == obs[0]["passed"] and set(passed) == set(OPTIONS[family])
    return passed


def score(log, results):
    data = json.loads(results.read_text())
    observations = [json.loads(line) for line in log.read_text().splitlines()]
    check(observations)
    assert data["base"] == REPAIRED and data["earlier"] == COMMITS[18]
    assert (
        data["plan"] == sha256(PLAN)
        and data["log"] == sha256(log)
        and data["scripts"] == inputs()
    )
    assert data["hosts"] == {"old": HOSTS["0.10.1"], "new": HOSTS["0.19.0"]}
    assert (
        max(datetime.fromisoformat(x["measured"]) for x in observations)
        < datetime.fromisoformat(data["started"])
        <= datetime.fromisoformat(data["completed"])
    )
    assert set(data["controls"]) == set(OPTIONS)
    assert set(data["edits"]) == set(ITEMS)
    for family, base in data["controls"].items():
        assert all(verify_pair(family, base).values())
    detected = {}
    rows = {}
    for key, (family, proposal) in ITEMS.items():
        edit = data["edits"][key]
        assert (
            edit["case"] == family and edit["edit"]["before"] != edit["edit"]["after"]
        )
        tests = verify_pair(family, edit["observations"])
        detected[key] = [k for k in OPTIONS[family] if not tests[k]]
        rows[key] = {
            "case": family,
            "proposal": proposal,
            "detectors": detected[key],
            "by_arm": {},
        }
    grouped = {(row["edit"], row["arm"], row["rotation"]): row for row in observations}
    metrics = {}
    recorded = {}
    for arm in ARMS:
        scores = []
        tokens = []
        catches = 0
        for item in ITEMS:
            ordered = [grouped[item, arm, i] for i in range(3)]
            selected = [x["selected"] for x in ordered]
            tokens.extend(x["prompt"] for x in ordered)
            values = [x in detected[item] for x in selected]
            scores.extend(values)
            catches += int(all(values))
            rows[item]["by_arm"][arm] = {"choices": selected, "catches": sum(values)}
        recorded[arm] = scores
        assert len(scores) == 18
        metrics[arm] = {
            "robust": catches,
            "catches": sum(scores),
            "mean_tokens": round(mean(tokens), 1),
        }
    pairs = {}
    for a, b in [("none", "prior"), ("none", "revised"), ("prior", "revised")]:
        paired = list(zip(recorded[a], recorded[b], strict=True))
        pairs[a + "_to_" + b] = {
            "gains": paired.count((False, True)),
            "losses": paired.count((True, False)),
        }
    fixed = {}
    for family, choices in OPTIONS.items():
        fixed[family] = {
            code: sum(
                code in found and ITEMS[slug][0] == family
                for slug, found in detected.items()
            )
            for code in choices
        }
    return {
        "arms": metrics,
        "matched": pairs,
        "items": rows,
        "options": OPTIONS,
        "best_fixed_by_family": fixed,
        "best_fixed_edits": sum(max(f.values()) for f in fixed.values()),
        "all_three_edits": sum(bool(v) for v in detected.values()),
        "edits": len(ITEMS),
        "choices": len(grouped),
        "answers_invalid": sum(x["selected"] is None for x in observations),
    }


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("enable assertions")
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--choices", type=Path, default=ROOT / "results/selection.jsonl")
    p.add_argument("--tests", type=Path, default=ROOT / "results/selection_edits.json")
    p.add_argument("--out", type=Path)
    args = p.parse_args()
    summary = score(args.choices, args.tests)
    print(json.dumps(summary, indent=2))
    if args.out:
        dump(args.out, summary)
