"""Finite-state exact probability of a first investigation under illustrative assumptions.
Every round has two checks. No simulation sampling error. Marginal failure p for each check.
"""

import json
from collections import defaultdict
from math import comb
from pathlib import Path


def alarm(probs, *, draft, correlation=0.0):
    """correlation is a mixture weight for a shared outcome within each pair."""
    if not 0 <= correlation <= 1:
        raise ValueError("correlation must be between zero and one")
    live = {(): 1.0}
    first = []
    for p in probs:
        if not 0 <= p <= 1:
            raise ValueError("invalid failure probability")
        counts = [
            (1 - correlation) * comb(2, x) * p**x * (1 - p) ** (2 - x) + correlation * q
            for x, q in enumerate((1 - p, 0, p))
        ]
        nxt = defaultdict(float)
        hit = 0.0
        for state, mass in live.items():
            for fails, prob in enumerate(counts):
                w = mass * prob
                if draft:
                    values = state + (fails,)
                    # 6/8 = .75 < .85. 7/8 = .875 >= .85.
                    fire = len(values) == 4 and sum(values) >= 2
                    after = values[-3:]
                else:
                    length, errors = state or (0, 0)
                    fire = length == 9 and errors + fails >= 5
                    after = () if length == 9 else (length + 1, errors + fails)
                if fire:
                    hit += w
                else:
                    nxt[after] += w
        live = nxt
        first.append(hit)
        assert abs(sum(live.values()) + sum(first) - 1.0) < 1e-10
    return sum(first)


def report():
    scenarios = {
        "stable_4": [0.05] * 4,
        "stable_100": [0.05] * 100,
        "persistent_10": [0.25] * 10,
        "persistent_20": [0.25] * 20,
        "short_incident_20": [0.25] * 2 + [0.05] * 18,
    }
    return {
        str(rho): {
            name: {
                method: alarm(ps, draft=(method == "draft"), correlation=rho)
                for method in ("draft", "blocks")
            }
            for name, ps in scenarios.items()
        }
        for rho in (0.0, 0.5, 1.0)
    }


if __name__ == "__main__":
    out = Path(__file__).resolve().parent / "results"
    out.mkdir(exist_ok=True)
    findings = json.dumps(report(), indent=2) + "\n"
    (out / "alarms.json").write_text(findings)
    print(findings)
