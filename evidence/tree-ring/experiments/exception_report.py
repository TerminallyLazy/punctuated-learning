"""Independent arithmetic on the paired exception trials. No inference."""

import json
import sys
from collections import defaultdict
from pathlib import Path

from exceptions import DISPLAYS, MODELS, REV, correct, fingerprint, prompts


def summarize(log, model, checks=None):
    rows = [json.loads(line) for line in log.read_text().splitlines()]
    assert len(rows) == len({(r["case"], r["arm"]) for r in rows}) == 120
    responses = defaultdict(set)
    by_arm = {}
    successful = {}
    for row in rows:
        assert row["model"] == model and row["host"] == REV
        assert row["correct"] == correct(row["response"], row["expected"])
        responses[row["prompt_sha256"]].add(row["response"])
        if checks:
            record = checks[row["case"]]
            for k in ("expected", "kind", "order", "domain", "pair"):
                assert row[k] == record[k]
            assert fingerprint(record["prompts"][row["arm"]]) == row["prompt_sha256"]
    assert len(responses) == 104
    for arm in DISPLAYS:
        group = [r for r in rows if r["arm"] == arm]
        pairs = defaultdict(dict)
        for r in group:
            if r["kind"] != "gap":
                pairs[r["pair"]][r["kind"]] = r
        assert len(pairs) == 16 and all(set(x) == {"default", "exception"} for x in pairs.values())
        hit = {k: all(x["correct"] for x in v.values()) for k, v in pairs.items()}
        successful[arm] = {k for k, v in hit.items() if v}
        both = sum(hit.values())
        stats = dict(
            pairs=both,
            default=sum(v["default"]["correct"] for v in pairs.values()),
            exception=sum(v["exception"]["correct"] for v in pairs.values()),
            neither=sum(all(not t["correct"] for t in v.values()) for v in pairs.values()),
            fixed_reply=sum(
                v["default"]["response"] == v["exception"]["response"] for v in pairs.values()
            ),
            gap=sum(r["correct"] for r in group if r["kind"] == "gap"),
            input=sum(x["prompt"] for x in group),
            output=sum(x["generated"] for x in group),
            by_order={
                o: sum(hit[k] and v["default"]["order"] == o for k, v in pairs.items())
                for o in ("default_first", "exception_first")
            },
            by_domain={
                d: sum(hit[k] and v["default"]["domain"] == d for k, v in pairs.items())
                for d in sorted({r["domain"] for r in group})
            },
        )
        assert (
            stats["pairs"] + stats["neither"] + stats["default"] + stats["exception"]
            == 16 + 2 * stats["pairs"]
        )
        by_arm[arm] = stats

    def change(a, b):
        x = successful[a]
        y = successful[b]
        return dict(gains=len(x - y), losses=len(y - x), ties=16 - len(x ^ y))

    return dict(
        arms=by_arm,
        compact_vs_full=change("compact", "full"),
        first_vs_compact=change("first", "compact"),
        repeated_prompt_conflicts=sum(len(v) > 1 for v in responses.values()),
        unique_inputs=len(responses),
    )


def all_trials(directory, binary=None):
    cases = {entry["case"]: entry for entry, _ in prompts(binary)} if binary else None
    results = {
        k: summarize(directory / f"exception_{k}.jsonl", v, cases) for k, v in MODELS.items()
    }
    index = [
        [
            json.loads(line)["prompt_sha256"]
            for line in (directory / f"exception_{k}.jsonl").read_text().splitlines()
        ]
        for k in MODELS
    ]
    assert index[0] == index[1]
    return results


if __name__ == "__main__":
    directory = Path(sys.argv[1])
    result = all_trials(directory, Path(sys.argv[2]).resolve() if len(sys.argv) > 2 else None)
    (directory / "exceptions.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=2))
