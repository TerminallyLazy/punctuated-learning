"""A second, diagnostic wave after retiring the first routing exam."""

import itertools
import json
import math
import sys
from pathlib import Path

import numpy as np
from routing import HERE, Router, count, predict, taskset


def main(root, results):
    data = json.loads((HERE / "topics.json").read_text())
    candidate = {k: [d["key"]] for k, d in data.items() if k != "none"}
    before = json.loads((results / "routing.json").read_text())["rows"]["baseline"]
    old = taskset(data, "check")
    pool = data["none"]["practice"] + data["none"]["check"]
    targeted = [
        pool.index(old[r["id"]][1]) for r in before if r["truth"] == "none" and r["pick"] != "none"
    ]
    assert len(targeted) == 6 and len(pool) == 20
    source = json.loads((HERE / "transfer.json").read_text())
    probes = [
        (k if k not in ("near", "new") else "none", q)
        for k, queries in source.items()
        for q in queries
    ]
    assert len(probes) == len(set(q for _, q in probes)) == 48
    assert not {q for _, q in probes} & {q for _, q in old + taskset(data, "practice")}
    r = Router(root)
    baseline = predict(r, candidate, probes)
    negatives = np.stack([r.vector(t) for t in pool])
    veto = np.zeros((len(probes), len(pool)), bool)
    for i, (row, (_, text)) in enumerate(zip(baseline, probes)):
        if row["pick"] == "none":
            continue
        lead = float(r.vector(text) @ r.vector(candidate[row["pick"]][0]))
        for j, v in enumerate(negatives):
            veto[i, j] = float(r.vector(text) @ v) >= max(0.50, lead - 0.06)

    def score(indices):
        rows = [
            {**item, "pick": "none" if veto[i, indices].any() else item["pick"]}
            for i, item in enumerate(baseline)
        ]
        return dict(
            **count(rows),
            near_false=count(rows[24:36])["false_match"],
            other_false=count(rows[36:])["false_match"],
        )

    assert [x[0] for x in probes[24:]] == ["none"] * 24
    combos = np.array(list(itertools.combinations(range(len(pool)), 6)), dtype=np.int32)
    assert len(combos) == math.comb(20, 6)
    retained = ~veto[:, combos].any(axis=2)

    def distribution(ids, indices):
        vals = (np.array(ids, dtype=bool)[:, None] & retained)[indices, :].sum(axis=0)
        return dict(
            mean=round(float(vals.mean()), 4), minimum=int(vals.min()), maximum=int(vals.max())
        )

    hit = [e["truth"] == e["pick"] and e["truth"] != "none" for e in baseline]
    wrong = [e["truth"] != e["pick"] and e["pick"] != "none" for e in baseline]
    distributions = dict(
        n=len(combos),
        hit=distribution(hit, slice(24)),
        wrong_topic=distribution(wrong, slice(24)),
        false_match=distribution(wrong, slice(24, 48)),
        near_false=distribution(wrong, slice(24, 36)),
        other_false=distribution(wrong, slice(36, 48)),
    )
    scores = dict(
        no_veto=score([]),
        targeted=score(targeted),
        all_examples=score(list(range(20))),
        random_six=distributions,
    )
    scores["allow_automatic_use"] = (
        scores["targeted"]["hit"] == scores["no_veto"]["hit"]
        and scores["targeted"]["false_match"] + scores["targeted"]["wrong_topic"] == 0
    )
    scores["example_ids"] = targeted
    print(scores)
    scores["rows"] = [
        {**x, "vetoed_by": np.where(veto[i])[0].tolist()} for i, x in enumerate(baseline)
    ]
    (results / "transfer.json").write_text(json.dumps(scores, indent=2) + "\n")


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))
