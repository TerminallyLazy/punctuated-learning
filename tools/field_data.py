"""One model for the public figures and the offline, per-case walkthrough."""
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from examples.coding.demo import CHANGES, HERE, TESTS  # noqa: E402
from punctuated import learning  # noqa: E402
from punctuated.contracts import config, file_hash, fingerprint, read_json, require, sha  # noqa: E402
from punctuated.demo import exercise, sample  # noqa: E402

# The two Tree Ring rounds are sequential. They retain separate parents and denominators.
LABELS = [
    ("tree_ring", 0, "Supplied project names", "Test the exact name when a caller supplies it.",
     "Changing the saved label can hide a note from the next workflow. The directory check can still pass."),
    ("tree_ring", 1, "Destination precedence", "Check isolation when destinations compete.",
     "A writer that always prefers the current folder can leak a note from another project. This round starts with the first rule already active."),
    ("antt", 0, "Equality under a map", "Reverse the proof when the endpoints switch.",
     "AnTT checked the goal and both proof terms. Each accepted proof also passed a fresh kernel check. The input signals explicitly encode endpoint order."),
    ("coding", 0, "JSON reader", "A streaming rule still misses a Unicode fault.",
     "The learned rule chose the stream check on two new chunking faults and kept the whole-document check on a spacing change. Only the encoding test caught C08. All five policies missed it."),
]
POLICIES = ("parent", "candidate", "solo", "feedback", "copy")
ROLES = ("builder", "challenger", "solo", "retry")


def coding():
    """Adapt the two repeated pytest observations per stage to the ordinary replay."""
    run = read_json(HERE / "results.json")
    cfg = dict(read_json(HERE / "pilot.json"), require_peer=True)
    require(run["instrument"] == file_hash(HERE / "demo.py") and run["origin"] == "peer"
            and fingerprint(run["cards"]) == run["teaching"]["cards"], "Coding inputs changed")
    cases = []
    for key, summary, signal, expr in CHANGES:
        source = run["reports"][key]
        require(source["test_contract"] == sha(TESTS.encode()) and source["subject"] == sha(expr.encode()),
                "Changed coding fixture")
        for phase in ("base", "changed", "restored"):
            a, b = source["runs"][phase]
            require(set(a) == set(cfg["actions"]) and fingerprint(a) == fingerprint(b)
                    and all(type(v) is bool for v in a.values()) and sum(a.values()) == int(phase == "changed"),
                    "Inconsistent detector measurements")
        outcomes = source["runs"]["changed"][0]
        require(outcomes[run["measured"][key]], "Detector mismatch")
        cases.append(dict(task=dict(id=key, summary=summary, signals=["reader", signal]),
                          outcomes=outcomes, subject=source["subject"], verifier="pytest-junit",
                          why="The detector failed twice on this change and passed all four control runs.",
                          evidence=dict(row_sha256=fingerprint(source))))
    batch = dict(train=cases[:4], validation=cases[4:], comparison=run["comparison"],
                 certificate=run["certificate"],
                 teaching=dict(session=run["teaching"], version=run["cards"]["version"]))
    data = exercise(dict(name="coding", config=cfg, rounds=[batch]))
    replay = data["rounds"][0]
    require(replay["program"] == run["program"] and replay["rule"] == run["rule"]
            and replay["selected"]["taught_by"] == run["teachers"], "Replay differs from release")
    require(run["restarted"] == {r["task"]["id"]: learning.choose(cfg, data["rules"], r["task"])
                                  for r in cases[4:]}, "Coding restart diverged")
    return data


def reports():
    data = {name: exercise(sample(name)) for name in ("tree_ring", "antt")}
    data["coding"] = coding()
    for name, report in data.items():
        folder = ROOT / "examples" / name
        if name == "coding":
            records = read_json(folder / "results.json")["reports"]
        else:
            raw = read_json(folder / "measurements.json")
            records = {item["id"]: item for item in raw["cases"]}
            require(len(records) == len(raw["cases"]), "Repeated observation")
        seen = set()
        for index, batch in enumerate(report["rounds"]):
            for item in batch["train"] + batch["validation"]:
                key = item["task"]["id"]
                require(key not in seen and item["evidence"]["row_sha256"] == fingerprint(records[key]),
                        f"Repeated or changed case {key}")
                seen.add(key)
                item["observation"] = records[key]
            batch["choices"] = compare(report["config"], report["rules"][:index], batch)
        require(seen == records.keys(), "An observation is missing from the walkthrough")
    return data


def compare(settings, rules, batch):
    """Rebuild all five first choices without using validation outcomes to select the rule."""
    cfg = config(settings)
    teachers = batch["teaching"]["session"]["answers"]

    def row(case):
        t = case["task"]
        require(sum(case["outcomes"].values()) == 1, "Expected a single verified action")
        return dict(id=t["id"], pick=learning.choose(cfg, rules, t), task=t, outcomes=case["outcomes"])

    training = []
    for case in batch["train"]:
        r = row(case)
        votes = teachers[r["id"]]
        require(set(votes) == set(ROLES), "Missing teaching calls")
        training.append(dict(r, votes={role: votes[role]["choice"] for role in ROLES}))
    plan = learning.burst(cfg, rules, training)
    require(plan["selected"] == batch["selected"] and plan["selected"]["origin"] == "peer",
            "Expected the recorded peer rule")
    rows = [row(case) for case in batch["validation"]]
    decisions = {r["id"]: dict(parent=r["pick"], **learning.predictions(cfg, rules, plan, r["task"]))
                 for r in rows}
    for tag in POLICIES[1:]:
        tally = learning.score(rows, [decisions[r["id"]][tag] for r in rows])
        require(tally == batch["comparison"][tag], f"Score mismatch for {tag}")
    return decisions
