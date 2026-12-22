"""Rebuild synthetic records in private temporary folders and run both readers in separate processes."""

import json
import subprocess
import sys
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory

from build_example import build, encode, h

if not __debug__:
    raise RuntimeError("Use Python without -O.")
HERE = Path(__file__).resolve().parent
DEC = "decisions.jsonl"
PLAN = "plan.json"
PRED = "predictions.jsonl"
SCORE = "score.json"
MEAS = "measurements.json"
PERMIT = "team-r0.permit.json"
HELD = "held/"
RUN = "run/"


def snapshot(path):
    return {p.relative_to(path): p.read_bytes() for p in path.rglob("*") if p.is_file()}


def read(folder):
    def answer(cmd):
        output = subprocess.run(
            [*cmd, str(folder)], cwd=HERE, capture_output=True, timeout=10, check=True
        )
        return json.loads(output.stdout)

    left = answer([sys.executable, "-I", "-B", "read.py"])
    right = answer(["node", "read.mjs"])
    assert left == right, (folder.name, left, right)
    return left


def at(obj, where):
    for k in where.split("."):
        obj = obj[int(k) if k.isdigit() else k]
    return obj


def change(file, path, val):
    def apply(key, data):
        if key == file:
            stem, _, field = path.rpartition(".")
            parent = at(data, stem) if stem else data
            key = int(field) if isinstance(parent, list) else field
            if val is ...:
                del parent[key]
            else:
                parent[key] = val

    return apply


def wire(file, fn):
    def apply(key, data):
        if key == file:
            before = encode(data)
            after = fn(before)
            assert before != after
            return after

    return apply


def after(file, fn):
    def edit(folder):
        p = folder / file
        before = p.read_bytes()
        blob = fn(before)
        assert before != blob
        p.write_bytes(blob)

    return edit


def record_cases():
    # Each rejection with modified content is sealed over the changed bytes unless marked otherwise.
    yield "complete", "bounded", [], None
    yield (
        "exact meter kept despite suppression",
        "exact",
        [
            change(DEC, "0.cost.input_tokens", 34),
            change(DEC, "0.cost.output_tokens", 1),
            change(DEC, "0.reason", "final_read_failed"),
            change(SCORE, "budget", "exact"),
            change(SCORE, "costs.use.team.input_tokens", {"known": 102, "actual": 102, "upper": 102}),
            change(SCORE, "costs.use.team.output_tokens", {"known": 3, "actual": 3, "upper": 3}),
        ],
        None,
    )
    yield (
        "unknown delivery stays unknown",
        "bounded",
        [
            change(DEC, "0.receipt", "unknown"),
            change(DEC, "0.evidence_bytes", None),
            change(DEC, "0.observed", None),
        ],
        None,
    )
    yield (
        "early hold stays in assigned slot",
        "bounded",
        [
            change(DEC, "6.status", "withheld"),
            change(DEC, "6.reason", "source_held"),
            change(DEC, "6.receipt", "none"),
            change(DEC, "6.dispatch", False),
            change(DEC, "6.cost.state", "withheld"),
            change(DEC, "6.observed", None),
            change(DEC, "6.cost.input_tokens", 0),
            change(DEC, "6.cost.output_tokens", 0),
            change(DEC, "6.cost.calls", 0),
            change(SCORE, "slots.6.status", "withheld"),
            change(SCORE, "costs.use.none.input_tokens", {"known": 52, "actual": 52, "upper": 52}),
            change(SCORE, "costs.use.none.output_tokens", {"known": 2, "actual": 2, "upper": 2}),
            change(SCORE, "costs.use.none.calls", {"known": 2, "actual": 2, "upper": 2}),
        ],
        None,
    )
    for metric, guard, limit in (
        ("operator_ms", "attended_limit", 1),
        ("elapsed_ms", "watchdog", 10),
        ("calls", "entry_gate", 1),
    ):
        yield (
            metric + " with guard",
            "bounded",
            [
                change(DEC, "0.cost." + metric, None),
                change(PERMIT, "ceilings." + metric, limit),
                change(PERMIT, "guards." + metric, guard),
                change(
                    SCORE,
                    "costs.use.team." + metric,
                    {"known": 2 * limit, "actual": None, "upper": 3 * limit},
                ),
            ],
            None,
        )

    def no_comparison(status):
        return [
            change(SCORE, "status", status),
            change(SCORE, "reason", status),
            change(SCORE, "catches", {k: None for k in ("team", "solo", "none")}),
            change(SCORE, "comparisons", {k: None for k in ("team_solo", "team_none", "solo_none")}),
        ]

    yield (
        "stable proposal",
        "stable",
        no_comparison("stable")
        + [
            *[change(MEAS, f"trials.{i}.raw.visible", True) for i in (8, 9)],
            *[change(MEAS, f"trials.{i}.verdict", "pass") for i in (8, 9)],
            change(SCORE, "failures", []),
            change(SCORE, "timing.first_failure_ms", None),
        ],
        None,
    )
    yield (
        "failure plus mixed repeats",
        "unresolved",
        no_comparison("unresolved")
        + [change(MEAS, "trials.11.raw.visible", True), change(MEAS, "trials.11.verdict", "fail")],
        None,
    )
    yield (
        "invalid base still reports failure",
        "invalid_base",
        no_comparison("invalid_base")
        + [change(MEAS, "trials.0.raw.visible", False), change(MEAS, "trials.0.verdict", "fail")],
        None,
    )
    yield (
        "one order alone cannot catch",
        "bounded",
        [
            change(DEC, "3.selected", "decoy"),
            change(SCORE, "catches.solo", False),
            change(SCORE, "comparisons.team_solo", "tie"),
            change(SCORE, "comparisons.solo_none", "tie"),
        ],
        None,
    )
    yield "unicode scalar text", "bounded", [change(PRED, "0.claim", "Vérification 🪵")], None
    # Budget failures omit every comparative result, including the two untroubled arms.
    for name, where, cap in [
        ("105 needed but 104 allowed", "use.tokens", 104),
        ("too few shared use tests", "use.tests", 3),
        ("fractional use time cannot round down", "use.elapsed_ms", 76),
        ("fractional operator time cannot round down", "use.operator_ms", 7),
        ("preparation tests charged once", "prepare.tests", 11),
        ("filing included in preparation", "prepare.elapsed_ms", 159),
        ("shared preparation labor", "prepare.operator_ms", 15),
        ("no spare pass transfer", "prediction_pool.tokens", 99),
        ("odd pass time", "prediction_pool.elapsed_ms", 19),
    ]:
        yield name, "over", [change(PLAN, where, cap)], None
    yield "inadequate remaining headroom", "over", [change(PERMIT, "ceilings.input_tokens", 35)], None
    yield "known failure still consumes budget", "over", [change(DEC, "6.cost.input_tokens", 51)], None
    yield (
        "one pass borrows from other",
        "over",
        [change(PRED, "0.cost.input_tokens", 46), change(PRED, "1.cost.input_tokens", 44)],
        None,
    )
    yield (
        "shared token indivisible",
        "over",
        [change("case.json", "setup.0.input_tokens", 1), change("case.json", "setup.0.calls", 1)],
        None,
    )
    yield "absent held proof", "unbounded", [], lambda folder: (folder / HELD / PERMIT).unlink()
    yield (
        "both token guards absent",
        "unbounded",
        [change(DEC, "0.cost.permit", None)],
        lambda folder: (folder / HELD / PERMIT).unlink(),
    )
    yield (
        "only input bounded",
        "unbounded",
        [change(PERMIT, "ceilings.output_tokens", None), change(PERMIT, "guards.output_tokens", None)],
        None,
    )
    for field in ["tests", "elapsed_ms", "operator_ms", "calls"]:
        yield "unbounded shared " + field, "unbounded", [change(MEAS, "setup.0." + field, None)], None
    yield (
        "unbounded preparation",
        "unbounded",
        [change("lessons.json", "shared.0.operator_ms", None)],
        None,
    )
    yield (
        "unbounded suppressed failure",
        "unbounded",
        [change(DEC, "6.cost.output_tokens", None)],
        None,
    )
    # Out-of-band corruption and broken links.
    yield (
        "altered seal bytes",
        "reject",
        [],
        after(HELD + "05-decisions.seal.json", lambda b: b" " + b),
    )
    yield "new score bytes without new pin", "reject", [], after(RUN + SCORE, lambda b: b" " + b)
    yield "absent anchor", "reject", [], lambda folder: (folder / HELD / "04-case.json").unlink()
    yield "missing member", "reject", [], lambda folder: (folder / RUN / "input.json").unlink()
    yield (
        "unlisted file",
        "reject",
        [],
        lambda folder: (folder / RUN / "another.json").write_bytes(b"{}\n"),
    )
    yield (
        "alias of a sealed file",
        "reject",
        [],
        lambda folder: (folder / "alias").hardlink_to(folder / RUN / PLAN),
    )
    yield "changed control file", "reject", [], after(HELD + PERMIT, lambda b: b" " + b)
    for name, file, fn in [
        ("duplicate top key", PLAN, lambda b: b.replace(b'"v":1', b'"v":1,"v":1', 1)),
        (
            "escaped duplicate key",
            DEC,
            lambda b: b.replace(b'"calls":1', b'"c\\u0061lls":1,"calls":1', 1),
        ),
        (
            "duplicate nested key",
            PRED,
            lambda b: b.replace(b'"pass_no":1', b'"pass_no":1,"pass_no":1', 1),
        ),
        ("unsupported decimal token", DEC, lambda b: b.replace(b'"calls":1', b'"calls":1.0', 1)),
        ("exponent", PLAN, lambda b: b.replace(b'"v":1', b'"v":1e0', 1)),
        ("minus zero", DEC, lambda b: b.replace(b'"tests":0', b'"tests":-0', 1)),
        ("unpaired surrogate", PRED, lambda b: b.replace(b"Project", b"\\ud802", 1)),
        ("bad UTF-8", PLAN, lambda b: b"\xff" + b),
        ("BOM", DEC, lambda b: b"\xef\xbb\xbf" + b),
        ("missing final LF", SCORE, lambda b: b[:-1]),
        ("blank JSONL row", DEC, lambda b: b.replace(b"\n", b"\n\n", 1)),
        ("CRLF", MEAS, lambda b: b.replace(b"\n", b"\r\n")),
        ("two JSON values", SCORE, lambda b: b + b"{}\n"),
        ("invalid syntax", PRED, lambda b: b[:-3] + b"\n"),
    ]:
        yield name, "reject", [wire(file, fn)], None

    wrong = h("wrong")
    for name, file, loc, bad in [
        ("reissued seal drops parent", "06-measured.seal.json", "previous", None),
        ("wrong previous seal", "07-score.seal.json", "previous", wrong),
        ("backward closure", "05-decisions.seal.json", "closed", "2025-12-25T00:00:00.000000Z"),
        ("missing bound member", "03-lessons.seal.json", "members.2", ...),
        ("noncanonical path", "01-plan.seal.json", "members.0.file", "../plan.json"),
        ("resubmitted digest", "01-plan.json", "digest", wrong),
        ("wrong version", DEC, "2.v", 2),
        ("invalid version type", PLAN, "v", True),
        ("nonexistent calendar day", PLAN, "retention.cases.delete_at", "2026-02-29T01:00:00.000000Z"),
        ("wrong timestamp zone", DEC, "0.cost.start", "2026-01-01T00:00:00.000001+00:00"),
        ("missing retention class", PLAN, "retention.lookup", ...),
        ("nonpositive cap", PLAN, "prepare.tokens", 0),
        ("separate per-arm budgets", PLAN, "use.solo", {}),
        ("alias commit", PLAN, "edit.commit", h("B")[:40]),
        ("unsupported menu", PLAN, "menu.1", "implicit"),
        ("wrong field type", PLAN, "packet_bytes", "6000"),
        ("unknown amount encoded as string", DEC, "0.cost.input_tokens", "unknown"),
        ("boolean is not a count", PRED, "0.cost.calls", True),
        ("negative counter", PRED, "0.cost.input_tokens", -1),
        ("out of range", PLAN, "use.tokens", 2147483648),
        ("wrong forecast ordering", PRED, "0.forecasts.2.test", "explicit"),
        ("no second pass", PRED, "1.pass_no", 1),
        ("previous study reused", PRED, "0.run", "older"),
        ("unverified pass", PRED, "0.plan", wrong),
        ("unknown signal field", "controls.json", "trials.0.raw.note", "other"),
        ("same attempt twice", "controls.json", "setup.0.id", "team-p1"),
        ("different binary in one stage", MEAS, "trials.2.binary", wrong),
        ("wrong probe", MEAS, "trials.1.probe", wrong),
        ("incomplete controls", "controls.json", "complete", False),
        ("historical switch", "sources.json", "solo.contrast.trial", wrong),
        ("broken report binding", "sources.json", "team.current.report.digest", wrong),
        ("wrong ledger", "lessons.json", "solo.store", "private-team"),
        ("different facts", "lessons.json", "solo.facts", wrong),
        ("false cause", "lessons.json", "team.basis", "controlled_test"),
        ("date drift", "sources.json", "team.current.due", "2026-04-01T00:00:00.000000Z"),
        ("target in blinded input", "input.json", "candidate", "hidden"),
        ("excluded and included", "case.json", "excluded.0.proposal", "P17"),
        ("wrong base", "case.json", "base.tree", h("new")[:40]),
        ("eight decisions", DEC, "8", ...),
        ("different rotation", DEC, "4.rotation", 0),
        ("wrong condition", DEC, "1.arm", "none"),
        ("late log", DEC, "8.cost.finish", "2026-01-02T00:00:00.000000Z"),
        ("same attempt id", DEC, "4.cost.id", "team-r0"),
        ("different expected lesson", DEC, "1.expected.head", wrong),
        ("different delivered lesson", DEC, "1.observed.contrast", wrong),
        ("evidence on no-record turn", DEC, "2.evidence_bytes", 12),
        ("unconfirmed selection", DEC, "1.receipt", "unknown"),
        ("released after suppression", DEC, "0.released", True),
        ("choice after failure", DEC, "0.selected", "explicit"),
        ("missing failure reason", DEC, "0.reason", None),
        ("inference without dispatch", DEC, "0.dispatch", False),
        ("unmatched parent permit", PERMIT, "parent", wrong),
        ("permit for another turn", PERMIT, "attempt", "solo-r1"),
        ("permit from unplanned controller", PERMIT, "controller", wrong),
        ("ceiling from a different enforcement policy", PERMIT, "control", wrong),
        (
            "same charge counted as both personal and shared",
            "lessons.json",
            "shared.0.id",
            "solo-filing",
        ),
        ("missing upper bound on a required field", PERMIT, "ceilings.input_tokens", ...),
        ("control labels swapped", PERMIT, "guards.output_tokens", "entry_gate"),
        ("suppression does not erase a known call", DEC, "0.cost.calls", 0),
        ("post hoc permit", PERMIT, "issued", "2026-01-01T12:00:00.000000Z"),
        ("unbacked guard", PERMIT, "guards.input_tokens", None),
        ("invalid enforced zero input", PERMIT, "ceilings.input_tokens", 0),
        ("guard below known calls", PERMIT, "ceilings.calls", 0),
        ("altered raw outcome", MEAS, "trials.9.verdict", "pass"),
        ("missing repeat", MEAS, "trials.11", ...),
        ("late measurement", MEAS, "trials.0.cost.start", "2025-12-31T23:00:00.000000Z"),
        ("uncertain actual forged as zero", SCORE, "costs.use.team.input_tokens.actual", 0),
        ("ceiling passed as actual", SCORE, "costs.use.team.input_tokens.actual", 102),
        ("shared expense double counted", SCORE, "costs.use.team.tests.known", 4),
        ("failed attempt dropped", SCORE, "costs.use.none.calls.actual", 2),
        ("missing exclusion", SCORE, "excluded", []),
        ("reported nonexistent gain", SCORE, "comparisons.team_solo", "gain"),
        ("wrong catch", SCORE, "catches.team", True),
        ("invented confirmation time", SCORE, "timing.first_failure_ms", 0),
        ("stale measured seal", SCORE, "prior", wrong),
    ]:
        yield name, "reject", [change(file, loc, bad)], None


def run():
    results = []
    demo = read(HERE / "example")
    assert (
        demo["result"] == "accept" and demo["budget"] == "bounded" and demo["failures"] == ["explicit"]
    )
    assert demo["catches"] == {"team": False, "solo": True, "none": False}
    use = demo["costs"]["use"]
    for arm, limit in {"solo": 104, "none": 81, "shared": 0}.items():
        assert sum(use[arm][k]["actual"] for k in ("input_tokens", "output_tokens")) == limit
    assert sum(use["team"][k]["upper"] for k in ("input_tokens", "output_tokens")) == 105
    with TemporaryDirectory(prefix="r07-") as tmp:
        for i, (name, expected, mutations, post) in enumerate(record_cases()):
            path = Path(tmp) / str(i)

            def vary(file, data, mutations=mutations):
                for edit in mutations:
                    replacement = edit(file, data)
                    if replacement is not None:
                        return replacement

            build(path, vary)
            if post:
                post(path)
            if not i:
                assert snapshot(path) == snapshot(HERE / "example")
            received = read(path)
            label = received["result"]
            if expected == "reject":
                assert label == "reject" and received["catches"] is None, (name, label)
            elif expected in ("over", "unbounded"):
                assert (
                    label == "exclude"
                    and received["budget"] == expected
                    and received["catches"] is None
                ), (name, label)
            elif expected in ("exact", "bounded"):
                assert (
                    label == "accept"
                    and received["status"] == "detectable"
                    and received["budget"] == expected
                ), (name, label)
            else:
                assert (
                    label == "accept"
                    and received["status"] == expected
                    and set(received["catches"].values()) == {None}
                ), (name, label)
            results.append({"test": name, "result": label, "detail": expected})
    assert len({r["test"] for r in results}) == len(results)
    return {
        "schema": sha256((HERE / "records.schema.json").read_bytes()).hexdigest(),
        "scope": "synthetic Writer records only",
        "readers": ["Python", "Node"],
        "total": len(results),
        "counts": {
            x: sum(1 for r in results if r["result"] == x) for x in ["accept", "exclude", "reject"]
        },
        "example": demo,
        "tests": results,
    }


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--emit", action="store_true", help="write the complete matrix to stdout")
    args = parser.parse_args()
    result = run()
    printed = json.dumps(result, indent=2, sort_keys=True, ensure_ascii=False) + "\n"
    if args.emit:
        sys.stdout.write(printed)
    else:
        assert printed.encode() == (HERE / "results.json").read_bytes()
        print("Both readers agree on", result["total"], "checks", result["counts"])
