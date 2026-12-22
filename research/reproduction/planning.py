"""Illustrative exact power for matched independent tasks. Assumptions, not measurements."""

import json
from math import exp, lgamma, log
from pathlib import Path


def binomial(n, p):
    if not 0 < p < 1:
        raise ValueError("choose a probability strictly between zero and one")
    return [
        exp(lgamma(n + 1) - lgamma(k + 1) - lgamma(n - k + 1) + k * log(p) + (n - k) * log(1 - p))
        for k in range(n + 1)
    ]


def power(n, wins=0.10, losses=0.05, alpha=0.025):
    # Exact positive-tail conditional sign test on discordant outcomes.
    # alpha=.025 gives the upper tail of a two-sided 5% test.
    answer = 0.0
    for m, probability in enumerate(binomial(n, wins + losses)):
        if probability < 1.0e-16:
            continue
        null = binomial(m, 0.5)
        alt = binomial(m, wins / (wins + losses))
        pval = 0.0
        for k in range(m, -1, -1):
            pval += null[k]
            if pval > alpha + 1e-14:
                break
            answer += probability * alt[k]
    return answer


def upper_zero(n):
    return 1 - 0.05 ** (1 / n)


if __name__ == "__main__":
    out = Path(__file__).resolve().parent / "results"
    out.mkdir(exist_ok=True)
    table = {
        n: {"power": power(n), "upper_zero_harm": upper_zero(n)}
        for n in [15, 30, 100, 250, 500, 600, 1000]
    }
    print(table)
    (out / "planning.json").write_text(json.dumps(table, indent=2) + "\n")
