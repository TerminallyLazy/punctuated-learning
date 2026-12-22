"""Produce one fictional Writer round. This generator cannot file, teach or score real work."""

import json
from copy import deepcopy
from datetime import UTC, datetime, timedelta
from hashlib import sha256
from pathlib import Path

NAMES = ["input_tokens", "output_tokens", "calls", "tests", "elapsed_ms", "operator_ms"]
GUARDS = [
    "formatted_input_check",
    "decoder_limit",
    "entry_gate",
    "execution_quota",
    "watchdog",
    "attended_limit",
]
RUN = "fiction-01"
MENU = ["implicit", "explicit", "decoy"]
ARMS = ["team", "solo", "none"]
ORDER = [arm for i in range(3) for arm in ARMS[i:] + ARMS[:i]]
PAIR = ARMS[:2]
PROPOSAL = "P17"
KEY = "writer_boundaries"
CHECK = "trm." + KEY
STAMP = datetime(2026, 1, 1, tzinfo=UTC)


def h(x):
    return sha256(x.encode() if isinstance(x, str) else x).hexdigest()


def subject(x):
    return {"commit": h(x)[:40], "tree": h(x + "-tree")[:40]}


def utc(at):
    return at.strftime("%Y-%m-%dT%H:%M:%S.%fZ")


def record(kind, **fields):
    return dict(kind=kind, v=1, run=RUN, **fields)


def encode(value):
    rows = value if isinstance(value, list) else [value]
    return "".join(
        json.dumps(x, ensure_ascii=False, separators=(",", ":")) + "\n" for x in rows
    ).encode()


def build(root, vary=lambda name, data: None):
    """The mutation callback runs before hashing so semantic tests can use consistent outer seals."""
    for folder in ("run", "held"):
        (root / folder).mkdir(mode=0o700, parents=True)
    hashes = {}
    stamps = {}
    clock = 0
    previous = None

    def tick(ms=1):
        nonlocal clock
        clock += ms
        return utc(STAMP + timedelta(milliseconds=clock))

    def put(file, data, folder="run"):
        frozen = deepcopy(data)
        raw = vary(file, frozen)
        octets = encode(frozen) if raw is None else raw
        with (root / folder / file).open("xb") as path:
            path.write(octets)
        hashes[file] = h(octets)
        stamps[file] = tick()
        return hashes[file]

    def seal(label, *files):
        nonlocal previous
        step = label[3:]
        members = [{"file": f, "digest": hashes[f], "closed": stamps[f]} for f in files]
        seal = record("seal", step=step, previous=previous, members=members, closed=tick())
        previous = put(label + ".seal.json", seal, "held")
        put(
            label + ".json",
            record("anchor", step=step, digest=previous, closed=seal["closed"]),
            "held",
        )

    def cost(name, inputs=0, outputs=0, calls=0, tests=0, state="complete", permit=None):
        return dict(
            id=name,
            start=tick(),
            finish=tick(10),
            permit=permit,
            state=state,
            **dict(zip(NAMES, [inputs, outputs, calls, tests, 10, 1])),
        )

    base, edit, target = map(subject, ("B", "E", "candidate"))
    probe = h("synthetic probe")
    hosts = {"reader": h("reader")[:40], "old": None, "new": None}
    types = [
        "reports",
        "drafts",
        "proofs",
        "filings",
        "lookup",
        "cases",
        "logs",
        "pins",
        "seals",
        "results",
        "exports",
        "copies",
    ]
    plan = record(
        "plan",
        base=base,
        edit=edit,
        restoration=base,
        parent=base["commit"],
        family="writer",
        key=KEY,
        check=CHECK,
        probe=probe,
        dependencies=h("dependencies"),
        hosts=hosts,
        model=h("synthetic model"),
        controller=h("guard and meter"),
        enforcement=h("checked synthetic ceiling"),
        menu=MENU,
        scripts={k: h(k) for k in ("decide", "measure", "score", "provenance")},
        problem=h("fictional writer problem"),
        prompt_templates=h("templates"),
        interleaving=ORDER,
        review="operator_b_only",
        cause="sole_distinguishing_match",
        evidence="current_observed_tried_then_historical_observed",
        attribution="role_revision_time_host_reference",
        missing_pair="withhold_both",
        context_tokens=2048,
        reply_tokens=1,
        packet_bytes=6000,
        prepare={"tokens": 100, "tests": 12, "elapsed_ms": 160, "operator_ms": 16},
        prediction_pool={"tokens": 100, "tests": 0, "elapsed_ms": 20, "operator_ms": 2},
        use={"tokens": 105, "tests": 4, "elapsed_ms": 77, "operator_ms": 8},
        retention={
            k: {
                "owner": "operator",
                "location": "private/" + k,
                "readers": ["operator"],
                "delete_at": "2026-02-28T00:00:00.000000Z",
                "method": "destroy_volume",
            }
            for k in types
        },
    )
    plan_hash = put("plan.json", plan)
    seal("01-plan", "plan.json")
    stages = ["base", "edit", "restored"]
    predictions = []
    for arm in PAIR:
        for p in (1, 2):
            c = cost(f"{arm}-p{p}", 45, 5, 1)
            predictions.append(
                record(
                    "prediction",
                    plan=plan_hash,
                    arm=arm,
                    pass_no=p,
                    at=c["finish"],
                    claim="Project labels remain visible.",
                    test="explicit",
                    refutes="The matching note is absent.",
                    forecasts=[
                        {"stage": s, "test": t, "result": "pass"} for s in stages for t in MENU
                    ],
                    cost=c,
                )
            )
    pred_hash = put("predictions.jsonl", predictions)
    seal("02-teach", "predictions.jsonl")

    def trials(stages):
        out = []
        for stage in stages:
            subj = {"candidate": target, "edit": edit}.get(stage, base)
            for test in MENU:
                visible = test != "decoy" and not (
                    test == "explicit" and stage in ("edit", "candidate")
                )
                raw = {
                    "family": "writer",
                    "stored_label": "Other-B" if test == "decoy" else "Willow-A",
                    "visible": visible,
                }
                for r in (1, 2):
                    prefix = "probe" if len(stages) == 4 else "measure"
                    out.append(
                        {
                            "stage": stage,
                            "expected": subj,
                            "observed": subj,
                            "binary": h(subj["tree"]),
                            "hosts": hosts,
                            "probe": probe,
                            "test": test,
                            "repeat": r,
                            "raw": raw.copy(),
                            "verdict": "pass" if visible == (test != "decoy") else "fail",
                            "cost": cost(f"{prefix}-{stage}-{test}-{r}", tests=1),
                        }
                    )
        return out

    proof_types = ["report", "proof", "draft"]
    originals = {k: h("edit/" + k) for k in proof_types}
    controls = record(
        "controls",
        plan=plan_hash,
        predictions=pred_hash,
        contrast=originals,
        key=KEY,
        menu=MENU,
        check=CHECK,
        probe=probe,
        complete=True,
        reason=None,
        setup=[cost("teach-setup")],
        trials=trials(stages + ["approval"]),
    )
    controls_hash = put("controls.json", controls)

    def source(arm, role):
        present = role == "current"
        stage = "approval" if present else "edit"
        observed = [x["cost"]["finish"] for x in controls["trials"] if x["stage"] == stage][-1]
        start = datetime.fromisoformat(observed)
        prefix = arm if present else "edit"

        def file(k):
            path = arm + "/contrast" if not present and k == "filing" else prefix
            return {"file": path + "/" + k + ".json", "digest": h(path + "/" + k)}

        return dict(
            role="current" if present else "historical_contrast_only",
            trial=h(arm + "." + stage),
            reference="fixture/" + stage,
            stage=stage,
            subject=base if present else edit,
            host=None,
            observed=observed,
            review_days=7,
            retain_days=30,
            due=utc(start + timedelta(days=7)),
            expires=utc(start + timedelta(days=30)),
            inputs=h("manifest/" + stage),
            controls={"file": "controls.json", "digest": controls_hash},
            **{k: file(k) for k in proof_types + ["filing", "stage_file"]},
        )

    stores = {
        a: {
            "store": "private-" + a,
            "key": KEY,
            "check": CHECK,
            "probe": probe,
            "current": source(a, "current"),
            "contrast": source(a, "contrast"),
        }
        for a in PAIR
    }

    def lesson_source(src, verdict):
        return dict(
            **{k: src[k] for k in ("trial", "due", "expires", "subject", "host", "reference")},
            **{k: src[k]["digest"] for k in proof_types + ["filing"]},
            verdict=verdict,
            derived_from=MENU,
        )

    pairs = {
        a: {
            "store": stores[a]["store"],
            "current": lesson_source(stores[a]["current"], "pass"),
            "contrast": lesson_source(stores[a]["contrast"], "fail"),
            "packet": h(a + " packet"),
            "facts": h("identical facts"),
            "basis": "unknown",
            "cause_pass": None,
            "filing_cost": cost(a + "-filing"),
        }
        for a in PAIR
    }
    common = [cost("common-review")]
    sources_hash = put("sources.json", record("sources", **stores), "held")
    lessons_hash = put(
        "lessons.json",
        record(
            "lessons",
            plan=plan_hash,
            predictions=pred_hash,
            controls=controls_hash,
            sources=sources_hash,
            key=KEY,
            check=CHECK,
            probe=probe,
            menu=MENU,
            **pairs,
            shared=common,
        ),
    )
    seal("03-lessons", "controls.json", "sources.json", "lessons.json")
    case_setup = [cost("case-setup")]
    input_hash = put(
        "input.json",
        record(
            "input",
            plan=plan_hash,
            lessons=lessons_hash,
            proposal=PROPOSAL,
            description="A proposed change adjusts how notes are assigned to projects.",
            key=KEY,
            menu=MENU,
            order=ORDER,
        ),
    )
    case = record(
        "case",
        input=input_hash,
        proposal=PROPOSAL,
        base=base,
        candidate=target,
        excluded=[{"proposal": "P16", "reason": "known_replay"}],
        frozen=tick(),
        setup=case_setup,
    )
    case_hash = put("case.json", case)
    seal("04-case", "input.json", "case.json")

    rows = []
    for i, arm in enumerate(ORDER):
        rotation = i // 3
        attempt = f"{arm}-r{rotation}"
        expected = (
            None
            if arm == "none"
            else {
                "head": pairs[arm]["current"]["trial"],
                "contrast": pairs[arm]["contrast"]["trial"],
                "context": pairs[arm]["packet"],
            }
        )
        unknown = i == 0
        failed = unknown or attempt == "none-r2"
        permit = None
        if unknown:
            caps = [34, 1, 1, None, None, None]
            permit = put(
                attempt + ".permit.json",
                record(
                    "permit",
                    attempt=attempt,
                    parent=previous,
                    issued=tick(),
                    controller=plan["controller"],
                    control=h("checked synthetic ceiling"),
                    ceilings=dict(zip(NAMES, caps)),
                    guards={k: g if c is not None else None for k, c, g in zip(NAMES, caps, GUARDS)},
                ),
                "held",
            )
        # At 104 tokens both measured peers fit. Only the missing meter's
        # worst-case contribution can make the example fail this limit.
        prompt = 26 if arm == "none" else 33 if rotation == 0 else 34
        charge = cost(
            attempt,
            None if unknown else prompt,
            None if unknown else 1,
            1,
            state="suppressed" if failed else "complete",
            permit=permit,
        )
        rows.append(
            record(
                "decision",
                input=input_hash,
                proposal=PROPOSAL,
                arm=arm,
                rotation=rotation,
                order=MENU[rotation:] + MENU[:rotation],
                expected=expected,
                observed=expected,
                status="suppressed" if failed else "selected",
                reason="usage_lost" if unknown else ("after_usage" if failed else None),
                selected=None if failed else ("implicit" if arm == "none" else "explicit"),
                dispatch=True,
                receipt="confirmed",
                evidence_bytes=0 if arm == "none" else 48,
                released=not failed,
                cost=charge,
            )
        )
    decisions_hash = put("decisions.jsonl", rows)
    seal("05-decisions", "decisions.jsonl")
    prep = cost("candidate-setup")
    repeats = trials(["base", "candidate"])
    measured = record(
        "measurements",
        case=case_hash,
        decisions=decisions_hash,
        start=prep["start"],
        finish=repeats[-1]["cost"]["finish"],
        key=KEY,
        check=CHECK,
        probe=probe,
        complete=True,
        reason=None,
        setup=[prep],
        trials=repeats,
    )
    measured_hash = put("measurements.json", measured)
    seal("06-measured", "measurements.json")

    # Hand-counted expected answer, independent of the two readers.
    def summary(numbers):
        return {k: {"known": x, "actual": x, "upper": x} for k, x in zip(NAMES, numbers)}

    team = summary([68, 2, 3, 0, 30, 3])
    team["input_tokens"].update(actual=None, upper=102)
    team["output_tokens"].update(actual=None, upper=3)
    costs = {
        "preparation": {
            "team": summary([90, 10, 2, 0, 30, 3]),
            "solo": summary([90, 10, 2, 0, 30, 3]),
            "shared": summary([0, 0, 0, 24, 260, 26]),
        },
        "use": {
            "team": team,
            "solo": summary([101, 3, 3, 0, 30, 3]),
            "none": summary([78, 3, 3, 0, 30, 3]),
            "shared": summary([0, 0, 0, 12, 140, 14]),
        },
    }

    def ms(a, b):
        return (datetime.fromisoformat(b) - datetime.fromisoformat(a)) // timedelta(milliseconds=1)

    score = record(
        "score",
        proposal=PROPOSAL,
        case=case_hash,
        decisions=decisions_hash,
        measurements=measured_hash,
        prior=previous,
        status="detectable",
        budget="bounded",
        reason=None,
        excluded=case["excluded"],
        slots=[{"id": r["cost"]["id"], "status": r["status"]} for r in rows],
        failures=["explicit"],
        catches={"team": False, "solo": True, "none": False},
        costs=costs,
        comparisons={"team_solo": "loss", "team_none": "tie", "solo_none": "gain"},
        timing={
            "first_failure_ms": ms(case["frozen"], repeats[9]["cost"]["finish"]),
            "measurement_ms": ms(prep["start"], measured["finish"]),
        },
    )
    put("score.json", score)
    seal("07-score", "score.json")


if __name__ == "__main__":
    from argparse import ArgumentParser

    cli = ArgumentParser(description=__doc__)
    cli.add_argument("destination", type=Path)
    build(cli.parse_args().destination)
