"""Recompute the published counts using only the Python standard library and these frozen files."""

import hashlib
import json
import runpy
from collections import Counter
from datetime import datetime, timedelta
from pathlib import Path
from statistics import median

from boundary import HOST_KEYS, fingerprint
from boundary import SPECS as BOUNDARIES
from build_explorer import build
from cadence import analyze as cadence
from cadence_focus import analyze as cadence_followup
from capture import WRITER, digest, probes, sha256
from catalog import CASES
from check_causes import verify as controls
from checks import HOSTS
from comparison import analyze
from coverage_trial import audit as audit_coverage
from cutoff_probe import FIRST, REPAIRED
from frozen_quotes import score as repeat_fields
from frozen_reader import GROUPS, material
from frozen_reader import audit as execution_repeat
from incident_focus import summarize
from incidents import score
from isolated import MODEL, REV
from proof_archive import as_saved
from proof_archive import verify as receipts
from quote_eval import audit as quote_audit
from quote_timing import audit as quote_timing
from reading import SYSTEM, jobs, pack
from replay import evaluate
from score import rows
from score_selection import score as selection
from seed import ROOT
from shortcut_probe import verify as check_shortcut
from timing_probe import audit as audit_timing

R = ROOT / "results"


def read(key):
    return json.loads((R / (key + ".json")).read_text())


def replay():
    d = read("replay")
    earlier = read("repeat")
    assert [x["revision"] for x in d["snapshots"]] == (
        ROOT / "data/history.txt"
    ).read_text().splitlines()
    assert (
        hashlib.sha256(json.dumps(d["checks"], sort_keys=True).encode()).hexdigest()
        == earlier["checks_sha256"]
    )
    index = {}
    for r in d["checks"]:
        assert r["digest"] == digest({k: v for k, v in r.items() if k != "digest"})
        assert r["probe"] == probes(r["case"]) and r["ok"] in (True, False)
        assert r["digest"] not in index
        index[r["digest"]] = r
    assert len(index) == earlier["checks_identical"] == 121
    pairs = []
    for edge in d["edges"]:
        a, b = index[edge["previous"]], index[edge["next"]]
        assert a["case"] == b["case"] == edge["case"]
        assert (a["observed"] != b["observed"]) == edge["changed"]
        assert (a["host_revision"] != b["host_revision"]) == edge["host"]
        assert set(edge["files"]) == {
            k for k in a["watch"] if a["watch"][k] != b["watch"][k]
        }
        assert (a["revision"] != b["revision"]) != edge["host"]
        pairs.append((a, b))
    assert len(pairs) == earlier["edges_identical"] == 120
    modes = {
        "repeat": lambda a, b: False,
        "commit": lambda a, b: a["revision"] != b["revision"],
        "files": lambda a, b: a["watch"] != b["watch"],
        "files_host": lambda a, b: (
            a["watch"] != b["watch"] or a["host_revision"] != b["host_revision"]
        ),
        "replay_all": lambda a, b: True,
    }
    assert d["scores"] == {k: evaluate(pairs, fn) for k, fn in modes.items()}
    assert d["scores"]["repeat"]["changed"] == 9
    grid = read("identity")
    explicit = implied = flips = 0
    for r, s in zip(grid["rows"], d["snapshots"], strict=True):
        obs = r["inferred"]
        assert obs["digest"] == digest({k: v for k, v in obs.items() if k != "digest"})
        assert obs["revision"] == s["revision"] and obs["probe"] == probes(obs["case"])
        for x, y in zip(r["explicit"], obs["details"], strict=True):
            assert x["name"] == y["name"] and x["explicit"] and not y["explicit"]
            assert x["decoy_hidden"] and y["decoy_hidden"]
            explicit += x["found"]
            implied += y["found"]
            flips += x["found"] != y["found"]
    assert grid["counts"] == dict(
        explicit=explicit, inferred=implied, changed_with_flag=flips
    )
    assert (explicit, implied, flips) == (60, 18, 42)
    s = read("stress")["steps"]
    assert all(
        not r["dirty"]["used_bytes"] and not r["strict"]["used_bytes"] for r in s
    )
    assert (
        s[2]["opt_in"]["used_bytes"] > 0
        and not s[2]["check"]["ok"]
        and not s[2]["confirmation"]["ok"]
    )
    assert (
        s[2]["investigation"]["suggested_watch"] == [WRITER]
        and not s[2]["investigation"]["applied"]
    )
    assert s[3]["check"]["ok"] and WRITER in s[3]["watch_after"]
    print(
        "Replay checks",
        len(index),
        "adjacent comparisons",
        len(pairs),
        "flag-sensitive pairs",
        flips,
    )


def history(latest=False):
    index = read("latest_index" if latest else "episode_index")
    fresh = read("latest" if latest else "current")
    assert index["checkout"] == fresh["revision"] == REPAIRED
    assert len(index["series"]) == len(fresh["lessons"]) == 10
    unique = {}
    times = read("stops")
    for key, seq in index["series"].items():
        assert len(seq) == fresh["lessons"][key]["records"]
        prior = None
        for r in seq:
            assert r["id"] not in unique and r["previous"] == prior
            assert datetime.fromisoformat(r["observed_at"]) <= datetime.fromisoformat(
                r["recorded_at"]
            )
            if r["contrast"]:
                historic = unique[r["contrast"]]
                assert (
                    historic["probe"] == r["probe"]
                    and historic["outcome"] != r["outcome"]
                )
                assert historic in seq and historic["stopped_at"] is None
            if r["stopped_at"]:
                assert (
                    r["stopped_at"] == times[key]["suspended_at"]
                    and r["id"] == times[key]["id"]
                )
            prior = r["id"]
            unique[prior] = r
        last = seq[-1]
        out = fresh["lessons"][key]
        assert (
            last["id"] == out["id"]
            and last["reviewed_at"] == out["source"]["reviewed_at"]
        )
        assert last["revision"] == REPAIRED and last["outcome"] == "worked"
        tested = datetime.fromisoformat(last["observed_at"])
        if key in times:
            assert times[key]["status"] == "suspended" and times[key]["bytes"] == 0
            assert tested > datetime.fromisoformat(times[key]["suspended_at"])
        assert tested + timedelta(days=30) == datetime.fromisoformat(out["review_due"])
        assert tested + timedelta(days=90) == datetime.fromisoformat(out["expires"])
        for ref, ident in [
            ("current", last["id"]),
            ("historical_contrast_only", last["contrast"]),
        ]:
            source = out["source"][ref]
            assert "guidance" not in source
            assert all(
                source[x] == unique[ident][x]
                for x in [
                    "id",
                    "revision",
                    "measurement",
                    "outcome",
                    "basis",
                    "contributor",
                ]
            )
        assert (
            out["bytes"]
            == len(
                json.dumps(
                    out["source"], ensure_ascii=False, separators=(",", ":")
                ).encode()
            )
            <= 6000
        )
    assert len(unique) == (64 if latest else 61) and Counter(
        t["outcome"] for t in unique.values()
    ) == index["outcomes"] == {"failed": 17, "worked": 47 if latest else 44}
    assert len(times) == sum(bool(t["stopped_at"]) for t in unique.values()) == 9
    old, new = [x["report"] for x in read("cutoff")]
    assert (
        old["probe"]
        == new["probe"]
        == sha256(Path(__file__).with_name("cutoff_probe.py"))
    )
    assert old["steps"][:7] == new["steps"][:7]
    assert old["steps"][3]["status"] == "suspended"
    assert (old["revision"], new["revision"]) == (FIRST, REPAIRED)
    assert (
        old["steps"][-1]["reading"] == "early"
        and new["steps"][-1]["reading"] == "fresh"
    )
    assert fresh["investigation"]["comparison"] == "reversed"
    logs = read("delivery")["turns"]
    assert len(logs) == len({x["run"] for x in logs}) == 14
    assert sum(x["provider_requests"] for x in logs) == 2
    for row in logs:
        assert (
            row["provider_requests"]
            == int(row["status"] == "ready")
            == int(row["bytes"] > 0)
        )
        assert not {"question", "model_answer", "context", "evidence"}.intersection(row)
    for sample in read("costs")["results"].values():
        assert len(sample["milliseconds"]) == 5
        assert median(sample["milliseconds"]) == sample["median"]
    print(
        "Episode chains",
        len(index["series"]),
        "attempts",
        len(unique),
        "provider requests",
        2,
        "of",
        len(logs),
    )


def readers():
    records = read("initial_evidence")
    plan = {(c, k, a): q for c, k, a, q, _ in jobs()}
    for item in rows("reading.jsonl"):
        c, k, a = [item[x] for x in ("case", "kind", "arm")]
        question = plan.pop((c, k, a))
        src = records[c]
        assert item["entry"] == src["current"]["id"]
        assert (item["host"], item["model"]) == (REV, MODEL)
        body = pack(
            json.dumps(src, ensure_ascii=False, sort_keys=True, separators=(",", ":")),
            a,
        )
        prompt = f"Case: {CASES[c]['title']}\nEvidence\n{body}\n\nQuestion\n{question}"
        assert (
            item["prompt_sha256"]
            == hashlib.sha256((SYSTEM + "\n" + prompt).encode()).hexdigest()
        )
        assert item["evidence_bytes"] == len(body.encode())
    assert not plan
    # Match the original, pre-guide attempt IDs to the actual descriptions.
    # The repeat renderer transplants only the earlier commit field because
    # these compact representations were otherwise unchanged. Verify that fact.
    live = read("live")
    archive = read("proof_archive")
    indexed = read("latest_index")["series"]
    guide = read("final")["lessons"]
    for arm in ("balanced.jsonl", "extra.jsonl"):
        for line in rows(arm):
            case = line["case"]
            before = live[case]
            assert line["entry"] == before["id"]
            assert line["checkout"] == before["current"]
            saved = next(x for x in indexed[case] if x["id"] == line["entry"])
            assert saved["contrast"] == before["contrast"] and saved["reviewed_at"]
            packet = guide[case]["source"]
            assert packet["historical_contrast_only"]["id"] == before["contrast"]
            t = archive[line["entry"]]["description"]
            assert (
                t["revision"] == line["checkout"] and t["receipt"] == before["receipt"]
            )
            for key in (
                "tried",
                "observed",
                "outcome",
                "why",
                "source",
                "basis",
                "host_revision",
            ):
                assert t[key] == packet["current"][key]

    assert analyze() == read("comparison")
    assert score(R / "incidents.jsonl") == read("incident_summary")
    assert summarize(R / "incident_focus.jsonl") == read("incident_focus_summary")
    names = ["reading", "balanced", "extra", "focus", "incidents", "incident_focus"]
    counts = [len((R / (k + ".jsonl")).read_text().splitlines()) for k in names]
    assert counts == [112, 192, 96, 96, 90, 12]
    for name in ["routing", "routing-eight", "routing-ten"]:
        routes = read(name)
        for method, totals in routes["results"].items():
            tally = Counter()
            for r in routes["individual"]:
                top = r["modes"][method]
                if r["expected"]:
                    tally["in_scope"] += 1
                    tally["top_correct"] += top["best"] == r["expected"]
                    tally[
                        "right"
                        if top["suggested"] == r["expected"]
                        else "wrong"
                        if top["suggested"]
                        else "abstain"
                    ] += 1
                else:
                    tally["unrelated"] += 1
                    tally["false_suggestion"] += top["suggested"] is not None
            assert dict(tally) == totals
    print(
        "Scored choices",
        sum(counts),
        "reconstructed prompts",
        sum(counts),
        "catalog sizes",
        7,
        8,
        10,
    )


def materials():
    paths = [
        "working_hypothesis.md",
        "reviews/protocol-at-review.md",
        "results/reader_summary.json",
    ]
    archive = (ROOT / "reviews/index.md").read_text()
    assert all(sha256(ROOT / p) in archive for p in paths)
    data = build()
    embedded = (
        (ROOT / "lesson_lab.html")
        .read_text()
        .split('<script id="data" type="application/json">', 1)[1]
        .split("</script>", 1)[0]
    )
    assert json.loads(embedded) == data
    count = sum(
        bool(v)
        for item in data["cases"].values()
        for group in item["states"].values()
        for v in group
    )
    assert count == 171
    assert data["entries"] == len(data["descriptions"]) == 64
    print("Review snapshots", len(paths), "filled cells", count, "checked")


def delivery():
    first = read("delivery")
    second = read("delivery_checked")
    keys = (
        "selection",
        "stage",
        "case",
        "status",
        "prompt_tokens",
        "bytes",
        "policy",
        "reader_host",
        "probe",
        "provider_requests",
    )
    assert first["requests"] == second["requests"] == 2
    for q, s in zip(first["turns"], second["turns"], strict=True):
        assert all(q[k] == s[k] for k in keys) and q["run"] != s["run"]
    print(
        "Delivery repeat",
        len(second["turns"]),
        "steps, token and timing tests",
        audit_timing(read("inflight")),
    )
    quotes = read("quote_delivery")
    assert quotes["reader"] == "quote" and quotes["requests"] == 2
    assert quotes["revision"] == REPAIRED
    for prior, checked in zip(second["turns"], quotes["turns"], strict=True):
        assert all(
            prior[k] == checked[k] for k in keys if k not in ("bytes", "prompt_tokens")
        )
        assert (
            (checked["provider_requests"] == 1)
            == (checked["bytes"] > 0)
            == (checked["prompt_tokens"] > 0)
        )
    assert quote_timing(read("quote_inflight")) == 7
    scored = quote_audit(R / "quotation.jsonl")
    assert scored == read("quotation_summary")
    reversed_run = repeat_fields(R / "quote_repeat.jsonl")
    assert reversed_run == read("quote_repeat_summary")
    assert reversed_run["questions"] == 40 and not reversed_run["differences"]
    assert (scored["requested"], scored["wrong_field"], scored["missed"]) == (22, 3, 11)
    assert scored["per_request"]["unsupported"] == {
        "questions": 4,
        "correct_refusal": 4,
    }
    print(
        "Quote delivery",
        len(quotes["turns"]),
        "steps, 7 timing checks, questions",
        scored["questions"],
    )


def transfer():
    fresh = read("first_use")
    stages = fresh["stages"]
    assert len(stages) == 12
    assert {t["lesson"] for t in stages} == set(BOUNDARIES) | set(CASES) | {
        "inferred_project"
    }
    for stage in stages:
        assert stage["before"] == "pending_review" and stage["after"] == "ready"
        assert stage["held_bytes"] == 0 and 0 < stage["read_bytes"] <= 6000
    report, proof = fresh["report"], fresh["proof"]
    assert hashlib.sha256(as_saved(report)).hexdigest() == proof["report"]
    assert report["revision"] == proof["revision"] == REPAIRED
    assert report["probe"] == proof["probe"] == fingerprint("writer_boundaries")
    assert report["ok"] and report["tests"][0] == report["tests"][1]
    assert report["tests"][0]["measurements"]["decoy"]["visible"] is False
    free, choice, direct = (fresh[k] for k in ("free", "selected", "direct"))
    assert free["trial"] == choice["trial"] == direct["quotes"][0]["id"]
    assert free["observed"] == direct["quotes"][0]["quote"]
    assert "stayed hidden" in free["observed"] and "appeared" in free["model_answer"]
    assert choice["status"] == "no_selection" and "quotes" not in choice
    assert (
        free["model_calls"] == choice["model_calls"] == 1 and direct["model_calls"] == 0
    )
    assert free["model"] == choice["model"] == MODEL
    assert free["reader_host"] == choice["reader_host"] == REV
    assert direct["quotes"][0]["revision"] == REPAIRED
    print(
        "Fresh installation",
        len(stages),
        "checks, one incorrect free answer and one refusal",
    )


def coverage():
    report = read("boundaries")
    assert report["checkout"] == REPAIRED and not (
        report["reviewed"] or report["recorded"]
    )
    assert len(report["reports"]) == 4
    assert {x["case"] for x in report["reports"]} == set(BOUNDARIES)
    for sample in report["reports"]:
        key, p, r = sample["case"], sample["proof"], sample["report"]
        assert hashlib.sha256(as_saved(p)).hexdigest() == sample["receipt"]
        assert hashlib.sha256(as_saved(r)).hexdigest() == p["report"]
        assert p["probe"] == r["probe"] == fingerprint(key)
        assert p["revision"] == r["revision"] == REPAIRED
        assert p["host_revision"] == r["host_revision"] == HOSTS.get(HOST_KEYS.get(key))
        assert (
            r["ok"]
            and r["tests"][0] == r["tests"][1]
            and all(r["tests"][0]["passed"].values())
        )
        assert set(r["tests"][0]["passed"]) == set(BOUNDARIES[key]["conditions"])
    raw = read("coverage")
    tested = audit_coverage(raw)
    assert [line[1:5] for line in tested] == [
        [True] * 4,
        [True] * 4,
        [True, False, True, False],
        [True] * 4,
    ]
    assert raw["stages"][3]["contrast"] == raw["stages"][2]["reviewed"]["id"]
    print(
        "Coverage controls",
        len(report["reports"]),
        "steps",
        len(tested),
        "with a missed explicit label",
    )


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("run without -O")
    replay()
    history()
    history(latest=True)
    readers()
    assert sum(len(material(group)) for group in GROUPS) == 598
    print("Controls", controls())
    print("Proof archive", receipts(), "verified digests")
    repeat = execution_repeat("matched", R / "replication.jsonl")
    assert repeat == read("replication_summary")
    print("Repeat", repeat["choices"], "changed responses", repeat["response_changes"])
    decisions = selection(R / "selection.jsonl", R / "selection_edits.json")
    assert decisions == read("selection_summary")
    print("First test selections", decisions["choices"], "edits", decisions["edits"])
    coverage()
    delivery()
    transfer()
    rehearsal = runpy.run_path(str(ROOT / "rehearse.py"))
    assert rehearsal["verify"](read("rehearsal")) == 4
    print("Rehearsal verified four revisions and one reviewed explanation")
    print("Live shortcut", check_shortcut(read("shortcut")), "cases and local listing")
    build_log = read("builds")
    assert build_log["checked_commit"] == REPAIRED
    assert set(build_log["trees"].values()) == {build_log["tree"]}
    a, b = (build_log["tests"][key] for key in ("default", "feature"))
    assert (
        len(a) == 627
        and len(b) == 649
        and Counter(a) + Counter(build_log["added"]) == Counter(b)
    )
    print("Build logs", len(a), "default and", len(b), "with feature")
    assert json.loads(json.dumps(cadence())) == read("cadence")
    assert json.loads(json.dumps(cadence_followup())) == read("cadence_focus")
    print(
        "Recomputed three schedules across 256 rankings, with sensitivity and displacement checks"
    )
    materials()
