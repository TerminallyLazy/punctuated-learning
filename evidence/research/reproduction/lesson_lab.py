"""A small executable transfer experiment with two finite proof actions.

The only learned object is a four-bit policy. It sees checker outcomes on
four examples, locks its choice, then uses public goal features on twelve
related examples. This is a sandbox exercise. No model is trained.
"""

import argparse
import hashlib
import json
import subprocess
import tempfile
from dataclasses import dataclass
from itertools import product
from pathlib import Path

from proof_exercise import HERE, REV, check, fixture


@dataclass(frozen=True)
class Goal:
    depth: int
    source_order: int
    target_order: int

    def __post_init__(self):
        if type(self.depth) is not int or not 0 <= self.depth <= 3:
            raise ValueError("outside the exercise grammar")
        if any(
            type(x) is not int or x not in (0, 1) for x in (self.source_order, self.target_order)
        ):
            raise ValueError("unknown order")

    @property
    def features(self):
        return 2 * self.source_order + self.target_order

    def render(self, action):
        if action not in ("preserve", "invert", "cc"):
            raise ValueError("unknown action")
        a, b, w = "xyp" if not self.depth else "uvh"
        functions = "fgk"[: self.depth]
        args = " ".join([*functions, a, b, w])
        params = "".join(f"({fn} : A → A) " for fn in functions)
        src = [a, b][:: 1 - 2 * self.source_order]
        tgt = [a, b][:: 1 - 2 * self.target_order]
        body = w
        for fn in functions:
            tgt = [f"({fn} {v})" for v in tgt]
            body = f"(ap {fn} {body})"
        ty = f"{{A : Type 0}} {params}({a} {b} : A) → {src[0]} ≡ {src[1]} → {tgt[0]} ≡ {tgt[1]}"
        if action == "invert":
            body = "sym " + body
        if action == "cc":
            body = "cc"
        return fixture(ty, args, body)


def digest(text):
    return hashlib.sha256(text.encode()).hexdigest()


def infer(observations):
    """All 16 maps. Missing evidence leads to abstention, conflicts to rejection."""
    possible = {"".join(p) for p in product("01", repeat=4)}
    counts = [len(possible)]
    for i, bit in observations:
        if type(i) is not int or i not in range(4) or bit not in ("0", "1"):
            raise ValueError("invalid evidence")
        possible = {p for p in possible if p[i] == bit}
        counts.append(len(possible))
    if not possible:
        raise ValueError("conflicting evidence")
    return (next(iter(possible)) if len(possible) == 1 else None), counts


def selected(policy, g):
    if policy is None or type(g) is not Goal:
        return "abstain"
    if type(policy) is not str or len(policy) != 4 or set(policy) - set("01"):
        raise ValueError("invalid routing table")
    return ["preserve", "invert"][int(policy[g.features])]


def solved(row):
    if row["verdict"] == "accepted" and row["reported_exit"] == 0 and row.get("core_exit") == 0:
        return True
    if row["verdict"] == "rejected:user" and row["reported_exit"] == 1 and "core_exit" not in row:
        return False
    raise ValueError("quarantine incomplete or ambiguous checker result")


def create_table(root):
    actual = subprocess.check_output(
        ["git", "-C", str(root), "rev-parse", "HEAD"], text=True
    ).strip()
    if actual != REV:
        raise ValueError("unexpected rattle revision")
    records = {}
    with tempfile.TemporaryDirectory(dir=HERE) as td:
        for depth in range(4):
            for s, t in product((0, 1), repeat=2):
                g = Goal(depth, s, t)
                for action in ["preserve", "invert", "cc"]:
                    source = g.render(action)
                    key = digest(source)
                    records[key] = check(root, Path(td) / str(len(records)), source)
    assert len(records) == 48
    return {"revision": REV, "outcomes": records}


def experiment(table):
    if table["revision"] != REV:
        raise ValueError("unexpected checker revision")

    def verdict(g, a):
        return solved(table["outcomes"][digest(g.render(a))])

    train = []
    paired = []
    solo = []
    solo_checks = 0
    # Each peer can independently propose one of the two possible proof bodies.
    # The example with opposite endpoints comes first, then the nearby non-use case.
    for s, t in [(0, 1), (0, 0), (1, 0), (1, 1)]:
        g = Goal(0, s, t)
        first = verdict(g, "preserve")
        second = verdict(g, "invert")
        if first == second:
            raise ValueError("not a discriminating example")
        paired.append((g.features, "1" if second else "0"))
        # A solitary retry has exactly the same action library.
        solo_checks += 1
        if first:
            solo.append((g.features, "0"))
        else:
            solo_checks += 1
            if verdict(g, "invert"):
                solo.append((g.features, "1"))
        train.append({"features": [s, t], "preserve": first, "invert": second})
    peer_policy, counts = infer(paired)
    solo_policy, _ = infer(solo)
    if not peer_policy or not solo_policy:
        raise ValueError("insufficient evidence")
    # No later labels enter either fit. No donor is queried at deployment.
    lock = digest(json.dumps([peer_policy, solo_policy, train, REV], sort_keys=True))
    rows = []
    for depth, s, t in product((1, 2, 3), (0, 1), (0, 1)):
        g = Goal(depth, s, t)
        actions = {
            "local": "preserve",
            "copy": "invert",
            "learned": selected(peer_policy, g),
            "self_retry_then_freeze": selected(solo_policy, g),
            "static": "cc",
            "ablated": "preserve",
        }
        checked = {a: verdict(g, a) for a in set(actions.values())}
        rows.append(
            {
                "depth": depth,
                "features": [s, t],
                "actions": actions,
                "passes": {p: checked[a] for p, a in actions.items()},
            }
        )
    total = {p: sum(r["passes"][p] for r in rows) for p in actions}
    # Success parity on this small exercise is a reason to retain the static baseline.
    return {
        "training": train,
        "learner": "finite table of four choices, ordered 00 01 10 11",
        "compatible_rules": counts,
        "peer_policy": peer_policy,
        "solo_policy": solo_policy,
        "training_proof_proposals": {"paired": 2 * len(train), "solo": solo_checks, "static": 0},
        "frozen_digest": lock,
        "followup_total": len(rows),
        "passes": total,
        "followup": rows,
    }


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--refresh", type=Path, help="run pinned AnTT against 48 sources")
    args = cli.parse_args()
    out = HERE / "results"
    out.mkdir(exist_ok=True)
    f = out / "lesson_checks.json"
    if args.refresh:
        data = create_table(args.refresh.resolve())
        f.write_text(json.dumps(data, indent=2) + "\n")
    summary = experiment(json.loads(f.read_text()))
    print(json.dumps({k: v for k, v in summary.items() if k != "followup"}, indent=2))
    (out / "lesson_lab.json").write_text(json.dumps(summary, indent=2) + "\n")
