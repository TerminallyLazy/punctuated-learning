"""Offline replay of the Finder assertions. Nothing here can release software or file lessons."""

import argparse
import json
import re
import sys
from collections import Counter
from copy import deepcopy
from hashlib import sha256
from itertools import product
from pathlib import Path

from finder import (
    INACTIVE,
    MENU,
    REFUSAL,
    catch,
    classify,
    collapse,
    compare,
    normalize,
    unique,
)

if not __debug__:
    raise RuntimeError("Enable Python assertions.")
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
LAB = ROOT / "lessons"
SCRIPTS = LAB / "experiments"
PILOT = "3ad0746213952b8d98fb5f0e093b47f9cb843025"
TREE = "e17ed7295ea9b7eb60be4dcf2ab58bfc8e836527"
PRE = "crates/tree-ring-memory-cli/src/activation/preflight.rs"
MANIFEST = "crates/tree-ring-memory-cli/src/activation/manifest.rs"
SCHEMA = ROOT / "review-r07/checks/records.schema.json"
HEX = re.compile("[0-9a-f]{64}")


def digest(file):
    return sha256(file.read_bytes()).hexdigest()


def read(file):
    return json.loads(file.read_bytes(), object_pairs_hook=unique)


def validator():
    """Check the Finder branch of the approved v1 shape without a package dependency."""
    assert digest(SCHEMA) == "52895ad34f699054d22756f746a2e059b310d6af6e3526597fcd5d353696b5ea"
    schema = read(SCHEMA)["$defs"]
    (spec,) = [s for s in schema["raw"]["oneOf"] if s["properties"]["family"]["const"] == "finder"]

    def fits(field, x):
        if "$ref" in field:
            return fits(schema[field["$ref"].split("/")[-1]], x)
        if "anyOf" in field:
            return any(fits(s, x) for s in field["anyOf"])
        if "const" in field:
            return x == field["const"]
        if "enum" in field:
            return x in field["enum"]
        if field["type"] == "null":
            return x is None
        if field["type"] == "boolean":
            return type(x) is bool
        if field["type"] == "integer":
            return type(x) is int and field["minimum"] <= x <= field["maximum"]
        raise AssertionError("Unsupported shape")

    return lambda row: (
        set(row) == set(spec["required"])
        and all(fits(spec["properties"][k], x) for k, x in row.items())
    )


SHAPE = validator()


def raw(test, **updates):
    x = {
        "family": "finder",
        "fixture": "link" if test == "link" else "regular",
        "prepared": True,
        "exit": 0,
        "active": True,
        "diagnostic": "none",
        "unchanged": None if test == "link" else True,
    }
    return x | updates


def refusal(test):
    return raw(test, exit=2, active=None, diagnostic="storage_unavailable")


def missing(test):
    return raw(test, prepared=False, exit=None, active=None, unchanged=None)


def recorded(test, signals, expected):
    assert SHAPE(signals) and classify(test, signals) == expected, (test, signals, expected)
    return {"test": test, "raw": signals, "verdict": expected}


def archived_sample(entry):
    # The old log is corroboration. Never infer a link outcome from its controls array.
    return (entry["status"]["regular"] == "active", entry["startup"]["ok"])


def verify_live(doc):
    a = LAB / "results/finder_paths.json"
    b = LAB / "results/selection_edits.json"
    assert digest(a) == "2d24251edfcf162a668f1bca1772356bc9ea6be3050b9396833fee87894c4976"
    assert digest(b) == "43d7b62e33be0109f26cf2ea6e6603c8dd960f15e1048616a96777815e6afce5"
    fx, old = read(a), read(b)
    assert doc["archives"] == {p.name: digest(p) for p in (a, b)}
    assert doc["pilot"] == old["base"] == PILOT and doc["tree"] == TREE
    assert doc["fix"] == fx["base"] and doc["parent"] == fx["previous"] == old["earlier"]
    assert doc["models"] == doc["new_proposals"] == doc["approvals"] == 0
    assert all(type(doc[k]) is int for k in ("models", "new_proposals", "approvals"))
    scripts = [HERE / "replay.py", HERE / "finder.py"] + [
        SCRIPTS / x for x in ("checks.py", "interventions.py", "selection_oracle.py")
    ]
    assert doc["probe"] == {p.name: digest(p) for p in scripts}
    assert (
        digest(ROOT / "Tree-Ring-Memory/scripts/repository_lessons/checks.py")
        == fx["fixture"]
        == digest(SCRIPTS / "checks.py")
    )
    assert digest(SCRIPTS / "finder_paths.py") == fx["script"]
    assert digest(SCRIPTS / "interventions.py") == fx["intervention"]
    labels = (
        ["pilot", "scanner", "cleanup"]
        + ["paths-" + format(i, "03b") for i in range(8)]
        + ["restored"]
    )
    assert [x["label"] for x in doc["runs"]] == labels
    baseline = {path: digest(ROOT / "Tree-Ring-Memory" / path) for path in (PRE, MANIFEST)}
    by_label = {}
    counts = Counter()
    for run in doc["runs"]:
        label = run["label"]
        records = run["trials"]
        assert HEX.fullmatch(run["binary"])
        if label.startswith("paths-"):
            suffix = label.split("-")[1]
            cell = fx["cells"][int(suffix, 2)]
            assert suffix == "".join(
                str(int(cell[k])) for k in ("scanner", "adapter", "all_receipts")
            )
            assert run["background"] == fx["base"]
            assert run["files"] == {PRE: cell["preflight"], MANIFEST: cell["manifest"]}
            earlier = cell["tests"]
            truth = (cell["scanner"], cell["adapter"])
        else:
            assert run["background"] == PILOT
            if label in ("pilot", "restored"):
                assert run["files"] == baseline
                earlier = [x["measurements"] for x in old["controls"]["finder"]]
                truth = (True, True)
            else:
                archived = old["edits"][label]
                e = archived["edit"]
                assert e["before"] == baseline[e["file"]] and run["files"] == baseline | {
                    e["file"]: e["after"]
                }
                earlier = [x["measurements"] for x in archived["observations"]]
                truth = (label != "scanner", label != "cleanup")
        assert len(earlier) == 2 and all(archived_sample(x) == truth for x in earlier)
        expected = {
            "status": raw("status", active=truth[0]),
            "startup": raw("startup") if truth[1] else refusal("startup"),
            "link": refusal("link"),
        }
        for r in records:
            name = r["test"]
            assert SHAPE(r["raw"]) and r["raw"] == expected[name], (label, r)
            assert r["verdict"] == ("pass" if name == "link" or truth[MENU.index(name)] else "fail")
            counts[name + "_" + r["verdict"]] += 1
        summary = collapse(records)
        assert not summary["link_hold"]
        by_label[label] = summary["failures"]
    assert doc["runs"][0]["trials"] == doc["runs"][-1]["trials"]
    assert len({x["binary"] for x in doc["runs"][:3]}) == 3
    assert sum(counts.values()) == 72
    assert counts == {
        "status_pass": 14,
        "status_fail": 10,
        "startup_pass": 14,
        "startup_fail": 10,
        "link_pass": 24,
    }
    controls = doc["injected"]
    assert set(controls) == {"changed-status", "changed-startup", "absent-link", "absent-status"}
    for k, rows in controls.items():
        reason, test = k.split("-")
        assert [r["repeat"] for r in rows] == [1, 2]
        for r in rows:
            assert type(r["repeat"]) is int and SHAPE(r["raw"])
            signals = missing(test) if reason == "absent" else raw(test, unchanged=False)
            expected = "unresolved" if reason == "absent" else "fail"
            assert recorded(test, signals, expected) | {"repeat": r["repeat"]} == r
    return {
        "runs": by_label,
        "measured": dict(counts),
        "injected": {k: rows[0]["verdict"] for k, rows in controls.items()},
    }


def check_parser():
    """Synthetic process signals exercise malformed/ambiguous results without fabricating proof files."""
    out = {}

    def expect(name, test, exit_code, stdout, stderr, expected, unchanged=True, prepared=True):
        signals = normalize(
            test, prepared, exit_code, stdout, stderr, unchanged, "case-store", "previous"
        )
        assert name not in out
        out[name] = recorded(test, signals, expected)

    def state(name, store="case-store"):
        return json.dumps({"store_id": store, "integrations": [{"id": "a0lite", "state": name}]})

    expect("active", "status", 0, state("active"), "", "pass")
    for token in sorted(INACTIVE):
        expect("inactive " + token, "status", 0, state(token), "", "fail")
    expect(
        "recognized loss with changed bytes",
        "status",
        0,
        state("configured-awaiting-proof"),
        "",
        "fail",
        False,
    )
    for word in ("active-isolated", "unknown", "Active", "", "inactive"):
        expect("unassigned or unknown " + repr(word), "status", 0, state(word), "", "unresolved")
    expect("unverified postimage", "status", 0, state("active"), "", "unresolved", None)
    expect("wrong store", "status", 0, state("active", "elsewhere"), "", "unresolved")
    expect(
        "missing integration",
        "status",
        0,
        '{"store_id":"case-store","integrations":[]}',
        "",
        "unresolved",
    )
    expect(
        "duplicate integration",
        "status",
        0,
        '{"store_id":"case-store","integrations":[{"id":"a0lite","state":"active"},{"id":"a0lite","state":"active"}]}',
        "",
        "unresolved",
    )
    expect(
        "duplicate escaped state",
        "status",
        0,
        '{"store_id":"case-store","integrations":[{"id":"a0lite","state":"active","st\\u0061te":"failed"}]}',
        "",
        "unresolved",
    )
    expect("missing activation proof", "startup", 0, '{"state":"active"}', "", "unresolved")
    for test in MENU:
        for title, exit_code, stdout, stderr in (
            ("unknown exit", 3, "", REFUSAL),
            ("signal exit", -9, "", ""),
            ("timeout", None, "", ""),
            ("nonempty stdout beside refusal", 2, "{}", REFUSAL),
            ("trailing diagnostic", 2, "", REFUSAL + "\nother failure"),
            ("other diagnostic", 2, "", "different error"),
            ("zero exit with diagnostic", 0, "", REFUSAL),
            ("wrongly cased diagnostic", 2, "", REFUSAL.upper()),
            ("missing body", 0, "", ""),
            ("invalid JSON", 0, "{broken", ""),
            ("nonfinite value", 0, '{"context":NaN}', ""),
            ("missing receipt", 0, '{"context":"", "state":"active"}', ""),
            ("repeated key", 0, '{"state":"active","state":"failed"}', ""),
        ):
            expect(test + " " + title, test, exit_code, stdout, stderr, "unresolved")
        expect(test + " failed setup", test, 2, "", REFUSAL, "unresolved", prepared=False)
        expect(
            test + " exact refusal",
            test,
            2,
            "",
            REFUSAL + "\n",
            {"status": "unresolved", "startup": "fail", "link": "pass"}[test],
        )
    assert not SHAPE(raw("link", exit=True)) and not SHAPE(raw("status", active=1))
    assert not SHAPE(raw("status", extension=1)) and not SHAPE(
        raw("startup", diagnostic="not recognized")
    )
    return out


def signals_for(test, tag):
    if tag == "U":
        return missing(test)
    if tag == "P":
        return refusal(test) if test == "link" else raw(test)
    return {"status": raw(test, active=False), "startup": refusal(test), "link": raw(test)}[test]


def rows(pattern):
    assert len(pattern) == 6 and set(pattern) <= set("PFU")
    result = []
    for i, tag in enumerate(pattern):
        test = MENU[i // 2]
        item = recorded(
            test, signals_for(test, tag), {"P": "pass", "F": "fail", "U": "unresolved"}[tag]
        )
        result.append(item | {"repeat": 1 + i % 2})
    return result


def rejected(call):
    try:
        call()
    except ValueError:
        return
    raise AssertionError("Invalid assignment was accepted")


def check_repeats():
    """An oracle on literal P/F/U pairs, independent of the measurement code."""
    from finder import adjudicate

    for pattern in ("PPPPPP", "PPPPFF", "PFUPFP"):
        good = rows(pattern)
        bad = deepcopy(good)
        bad[0]["verdict"] = "unresolved"
        rejected(lambda bad=bad: collapse(bad))
        rejected(lambda good=good: collapse(good[:-1]))
        rejected(lambda good=good: collapse(good + [good[-1]]))
        rejected(lambda good=good: collapse([good[0], *good[:5]]))
        rejected(lambda good=good: collapse(good[::-1]))
    rejected(lambda: classify("link", raw("startup")))
    rejected(lambda: classify("status", refusal("link")))
    rejected(lambda: classify("link", raw("link", unchanged=True)))
    rejected(lambda: catch({"status": "stable"}, ["link", "link"]))
    rejected(lambda: catch({"status": "stable"}, ["link", "link", "other"]))
    all_patterns = []
    choices = []
    for labels in product("PFU", repeat=6):
        word = "".join(labels)
        paired = collapse(rows(word))
        # Only PP/FF are conclusive per assertion. Other pairs remain unresolved.
        chunks = [word[i : i + 2] for i in (0, 2, 4)]
        confirmed = [name for name, p in zip(MENU, chunks, strict=True) if p == "FF"]
        adverse = "F" in chunks[2]
        held = chunks[2] != "PP"
        assert paired["failures"] == confirmed
        assert paired["link_accepted"] == adverse and paired["link_hold"] == held
        expected = (
            "unresolved"
            if any(p not in ("PP", "FF") for p in chunks)
            else ("detectable" if confirmed else "stable")
        )
        all_patterns.append((word, paired, expected, confirmed, held, adverse))
        result = compare(rows("PPPPPP"), rows(word))
        assert result["status"] == expected
        if expected != "detectable":
            assert catch(result, ["link"] * 3) is None
        else:
            for picks in product((*MENU, None), repeat=3):
                actual = catch(result, picks)
                assert actual == (set(picks) <= set(confirmed))
                choices.append(actual)
    counts = Counter()
    for base, b, _, base_failed, base_held, base_accepted in all_patterns:
        for _, record, ok_status, failed, held, accepted in all_patterns:
            result = adjudicate(b, record)
            label = "invalid_base" if base != "PPPPPP" else ok_status
            assert result == {
                "status": label,
                "failures": failed,
                "base_failures": base_failed,
                "link_accepted": base_accepted or accepted,
                "link_hold": base_held or held,
            }
            counts[label] += 1
    assert len(all_patterns) == 729 and sum(counts.values()) == 531441
    assert counts == {"invalid_base": 530712, "unresolved": 721, "stable": 1, "detectable": 7}
    assert len(choices) == 448 and sum(choices) == 54
    return {
        "per_subject": 729,
        "base_candidate": dict(counts),
        "choice_sets": len(choices),
        "catches": sum(choices),
    }


def observation(rows):
    """A concise rendering of the asserted facts. This is never a filing."""
    phrases = []
    pairs = collapse(rows)["pairs"]
    for n, test in enumerate(MENU):
        raw = rows[n * 2]["raw"]
        verdict = pairs[test]
        if verdict == "unresolved":
            phrases.append(test + " unresolved")
            continue
        if test == "status":
            detail = "active" if raw["active"] else "lost activity"
        elif test == "link":
            detail = "refused" if verdict == "pass" else "accepted"
        else:
            detail = "active" if raw["active"] is True else "regular file refused"
        if test != "link":
            detail += ", bytes unchanged" if raw["unchanged"] else ", bytes changed"
        phrases.append(f"{test} {verdict} ({detail})")
    summary = ". ".join(phrases) + "."
    assert len(summary) <= 480
    return summary


def cases(live):
    """Small named examples for review. These are rule checks, never measured gains."""
    index = {item["label"]: item["trials"] for item in live["runs"]}
    base = index["pilot"]
    tests = []

    def entry(title, origin, candidate, outcome, failed, hold, selected, expected, start=None):
        control = base if start is None else start
        result = compare(control, candidate)
        caught = catch(result, selected)
        assert result["status"] == outcome and result["failures"] == failed
        assert result["link_hold"] == hold and caught == expected
        tests.append(
            {
                "name": title,
                "origin": origin,
                "outcome": result,
                "choices": selected,
                "catch": caught,
                "base": [r["verdict"] for r in control],
                "observation": observation(candidate),
                "trials": candidate,
            }
        )

    entry("Pilot", "live", base, "stable", [], False, ["link"] * 3, None)
    entry("Scanner", "live", index["scanner"], "detectable", ["status"], False, ["status"] * 3, True)
    entry(
        "Cleanup", "live", index["cleanup"], "detectable", ["startup"], False, ["startup"] * 3, True
    )
    entry(
        "Both old paths",
        "live",
        index["paths-000"],
        "detectable",
        ["status", "startup"],
        False,
        ["startup", "status", "startup"],
        True,
        index["paths-111"],
    )
    for j, t in enumerate(("status", "startup")):
        copy = deepcopy(base)
        copy[2 * j : 2 * j + 2] = live["injected"]["changed-" + t]
        entry("Changed bytes on " + t, "injected", copy, "detectable", [t], False, [t] * 3, True)
    for j, t in [(0, "status"), (2, "link")]:
        copy = deepcopy(base)
        copy[2 * j : 2 * j + 2] = live["injected"]["absent-" + t]
        entry(
            "Missing " + t + " fixture",
            "injected",
            copy,
            "unresolved",
            [],
            t == "link",
            [t] * 3,
            None,
        )
    mixed = rows("PPFFPP")
    mixed[3] = live["injected"]["changed-startup"][1]
    entry(
        "Two different startup failures",
        "synthetic",
        mixed,
        "unresolved",
        [],
        False,
        ["startup"] * 3,
        None,
    )
    entry(
        "Two link acceptances",
        "synthetic",
        rows("PPPPFF"),
        "detectable",
        ["link"],
        True,
        ["link"] * 3,
        True,
    )
    entry(
        "Mixed link repeats", "synthetic", rows("PPPPFP"), "unresolved", [], True, ["link"] * 3, None
    )
    entry(
        "Link accepted and startup unresolved",
        "synthetic",
        rows("PPUUFF"),
        "unresolved",
        ["link"],
        True,
        ["link"] * 3,
        None,
    )
    entry(
        "Status loss and mixed startup",
        "synthetic",
        rows("FFPFPP"),
        "unresolved",
        ["status"],
        False,
        ["status"] * 3,
        None,
    )
    entry(
        "One wrong choice",
        "synthetic",
        rows("PPPPFF"),
        "detectable",
        ["link"],
        True,
        ["link", "startup", "link"],
        False,
    )
    entry(
        "Invalid baseline",
        "synthetic",
        rows("PPPPFF"),
        "invalid_base",
        ["link"],
        True,
        ["link"] * 3,
        None,
        rows("FPPPPP"),
    )
    assert len(tests) == 15
    effects = {x["name"]: x["observation"] for x in tests}
    assert "startup fail (active, bytes changed)" in effects["Changed bytes on startup"]
    assert "status fail (active, bytes changed)" in effects["Changed bytes on status"]
    assert "startup fail (regular file refused, bytes unchanged)" in effects["Cleanup"]
    assert "startup unresolved" in effects["Two different startup failures"]
    return tests


def historical_choices(runs):
    """Describe the published IDs without relabeling the original conditions."""
    log = LAB / "results/selection.jsonl"
    baseline = LAB / "results/selection_summary.json"
    assert digest(log) == "e20e21accd494e3e0ac68a25be002a1e99d29234eaf6fb9618aff4e87b3f69b5"
    assert digest(baseline) == "8f553518cfb260b402f61f9ba76e079a27f2e01d8253a2815ac7693b8da1f05c"
    summary = read(baseline)["items"]
    rows = [json.loads(line, object_pairs_hook=unique) for line in log.read_bytes().splitlines()]
    finder = [x for x in rows if x["case"] == "finder"]
    assert len(rows) == 54 and len(finder) == 18
    result = {}
    for name in ("scanner", "cleanup"):
        assert runs[name] == summary[name]["detectors"]
        counts = {}
        for arm in ("none", "prior", "revised"):
            turns = sorted(
                (x for x in finder if x["edit"] == name and x["arm"] == arm),
                key=lambda x: x["rotation"],
            )
            assert [x["rotation"] for x in turns] == [0, 1, 2]
            saved = [x["selected"] for x in turns]
            assert saved == summary[name]["by_arm"][arm]["choices"] == ["link"] * 3
            hits = sum(v in runs[name] for v in saved)
            assert hits == summary[name]["by_arm"][arm]["catches"] == 0
            counts[arm] = {"logged_ids": saved, "hits": hits}
        result[name] = {"detectors": runs[name], "records": counts}
    return result


def check_types(live):
    """JSON booleans and numbers must stay distinct even when Python compares them equal."""
    specimen = deepcopy(live)
    samples = [r for group in specimen["runs"] for r in group["trials"]]
    samples.extend(r for group in specimen["injected"].values() for r in group)
    assert len(samples) == 80
    count = 0
    for sample in samples:
        for obj, key in [(sample, "repeat"), *((sample["raw"], k) for k in sample["raw"])]:
            value = obj[key]
            if type(value) is bool:
                other = int(value)
            elif type(value) is int:
                other = bool(value) if value in (0, 1) else float(value)
            else:
                continue
            assert value == other and type(value) is not type(other)
            try:
                obj[key] = other
                verify_live(specimen)
            except (AssertionError, ValueError):
                count += 1
            else:
                raise AssertionError(f"Accepted an invalid JSON type for {key}")
            finally:
                obj[key] = value
    assert specimen == live
    return count


def check_signals():
    """Enumerate representative normalized inputs, including contradictory and mixed pairs."""
    shapes = Counter()
    pairs = Counter()
    flags = (True, False, None)
    for index, test in enumerate(MENU):
        candidates = []
        for setup, code, active, diag, same in product(
            (True, False), (0, 1, 2, 3, None), flags, ("none", "storage_unavailable", "other"), flags
        ):
            x = raw(test, prepared=setup, exit=code, active=active, diagnostic=diag, unchanged=same)
            assert SHAPE(x)
            if test == "link" and same is not None:
                rejected(lambda x=x: classify("link", x))
                shapes["wrong_comparison"] += 1
                continue
            up = (code, active, diag) == (0, True, "none")
            loss = (code, active, diag) == (0, False, "none")
            refused = (code, active, diag) == (2, None, "storage_unavailable")
            expected = "unresolved"
            if setup and test == "link":
                if refused or up:
                    expected = "pass" if refused else "fail"
            elif setup and same is not None:
                if up:
                    expected = "pass" if same else "fail"
                elif (test == "status" and loss) or (test == "startup" and refused):
                    expected = "fail"
            candidates.append(recorded(test, x, expected))
            shapes[expected] += 1
        sample = rows("PPPPPP")
        for first, second in product(candidates, repeat=2):
            sample[2 * index] = {**first, "repeat": 1}
            sample[2 * index + 1] = {**second, "repeat": 2}
            result = collapse(sample)
            expected = first["verdict"] if first == second else "unresolved"
            assert result["pairs"][test] == expected
            assert result["failures"] == ([test] if expected == "fail" else [])
            assert result["link_hold"] == (test == "link" and expected != "pass")
            assert result["link_accepted"] == (
                test == "link" and "fail" in (first["verdict"], second["verdict"])
            )
            pairs[expected] += 1
    assert sum(shapes.values()) == 810 and sum(pairs.values()) == 153900
    return {"raw": dict(shapes), "paired": dict(pairs)}


def run(fresh=None):
    live = read(HERE / "live.json")
    summary = verify_live(live)
    if fresh:
        other = read(fresh)
        assert verify_live(other) == summary
        # The compiler and toolchain may produce different binary hashes.
        # All source identities, observations and configuration labels must agree.
        for a, b in zip(other["runs"], live["runs"], strict=True):
            a["binary"] = b["binary"]
        assert json.dumps(other, sort_keys=True, allow_nan=False) == json.dumps(
            live, sort_keys=True, allow_nan=False
        )
    shapes = check_parser()
    return {
        "evidence": summary,
        "historical": historical_choices(summary["runs"]),
        "examples": cases(live),
        "process_controls": shapes,
        "type_substitutions_rejected": check_types(live),
        "signal_checks": check_signals(),
        "exhaustive": check_repeats(),
        "schema": digest(SCHEMA),
        "signals": digest(HERE / "live.json"),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fresh", type=Path, help="optional output of a new local replay")
    parser.add_argument(
        "--emit", action="store_true", help="print computed JSON instead of comparing it"
    )
    options = parser.parse_args()
    report = run(options.fresh)
    line = json.dumps(report, ensure_ascii=False, indent=2, sort_keys=True) + "\n"
    if options.emit:
        sys.stdout.write(line)
    else:
        assert line.encode() == (HERE / "results.json").read_bytes()
        print(
            "Checked 72 real observations, 8 fixture controls,",
            len(report["process_controls"]),
            "parser checks and 15 examples.",
        )
        print(
            "Checked 810 normalized inputs, 153,900 repeat pairs and",
            report["type_substitutions_rejected"],
            "JSON type substitutions.",
        )
        print(
            "Verified 531,441 pairs of six-repeat patterns and 448 choice sequences. No transfer estimate."
        )


if __name__ == "__main__":
    main()
