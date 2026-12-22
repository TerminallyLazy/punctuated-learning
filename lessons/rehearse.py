#!/usr/bin/env python3
"""Walk a real writer regression from a change to a reviewed correction.

With no arguments, check and read the frozen public demonstration. Use --repo
and --ledger to reproduce it in a disposable checkout. No personal store is accepted.
"""

import argparse
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

LAB = Path(__file__).resolve().parent
sys.path.insert(0, str(LAB / "experiments"))
from boundary import WRITER, draft, observe
from capture import Reader, clean, sha256
from coverage_trial import REPAIRED, audit, run
from isolated import MODEL, REV
from quote_reader import answer
from stress import record_packet

SAVED = LAB / "results/rehearsal.json"
QUESTION = "Why did the explicit project note go missing in the controlled test?"
CAUSE = (
    "In this experiment the edited writer stored the explicit label as Willow_A. "
    "The next workflow looked for Willow-A. Restoring the writer restored recall. "
    "The inferred label and unrelated-project isolation passed throughout."
)
GUIDE = "Keep separate tests for an explicit name, an inferred name and an unrelated project. Check the stored label and the name used on the next read."


def show_checked(r, when, field):
    # A new Python recipient and a new Rust command per view. Do not share the previous context.
    env = dict(
        os.environ,
        TRM_REPO=str(r.repo),
        TRM_STORE=str(r.store),
        TRM_LEDGER=str(r.binary),
        TRM_HOST=str(r.store.parent / "absent-a0lite"),
    )
    cmd = [
        sys.executable,
        "-B",
        LAB / "live.py",
        "show",
        WRITER,
        "--time",
        when,
        "--field",
        field,
    ]
    p = subprocess.run(cmd, env=env, capture_output=True, text=True, timeout=60)
    response = json.loads(p.stdout)
    assert response["status"] == "ready" and p.returncode == 0
    assert response["model_calls"] == 0 and response["field"] == field
    return response["quotes"]


def verify_evidence(trace):
    rows = audit(trace)
    assert [t[1:5] for t in rows] == [
        [True] * 4,
        [True] * 4,
        [True, False, True, False],
        [True] * 4,
    ]
    steps = trace["stages"]
    assert [s["report"]["tests"][0]["measurements"]["explicit"] for s in steps] == [
        {"label": name, "visible": name == "Willow-A"}
        for name in ["Willow-A", "Willow-A", "Willow_A", "Willow-A"]
    ]
    assert rows[2][-1] == rows[3][-1] == "reversed"
    assert steps[3]["contrast"] == steps[2]["reviewed"]["id"]
    return steps


def replay(repo, ledger, cache, host, weights, work):
    if host and clean(host) != REV:
        raise ValueError("reviewed a0lite 0.19.0 checkout required")
    if (
        cache == repo
        or cache.is_relative_to(repo)
        or (host and cache.is_relative_to(host))
    ):
        raise ValueError("select a disposable build directory outside the checkouts")
    trace = run(repo, ledger, cache, work)
    steps = verify_evidence(trace)
    r = Reader(ledger, work / "clone", work / "ledger", host)
    # Preserve the failure as history. The cause is unknown until the isolated change and restoration agree.
    failed = steps[2]["reviewed"]["id"]
    restored = steps[3]["reviewed"]["id"]
    prior = r.read(WRITER)
    assert prior["status"] == "ready" and prior["id"] == restored
    assert json.loads(prior["context"])["current"]["basis"] == "unknown"
    report = observe(WRITER, r.repo, cache / "debug/tree-ring")
    assert report["ok"] and report["tests"] == steps[3]["report"]["tests"]
    assert report["binary"] == steps[3]["report"]["binary"]
    folder = work / "explanation"
    t = draft(r, report, folder, "fixture", restored)
    t.update(
        why=CAUSE,
        basis="controlled_test",
        guidance=GUIDE,
        source="coverage_trial.py and the explicit-label test in boundary.py",
    )
    # Only this earlier draft in the private fixture can be amended. Keep its
    # original report and proof byte-for-byte.
    (folder / "trial.json").write_text(
        json.dumps(t, indent=2, ensure_ascii=False, sort_keys=True) + "\n"
    )
    assert sha256(folder / "proof.json") == t["receipt"]
    assert json.loads((folder / "proof.json").read_text())["report"] == sha256(
        folder / "report.json"
    )
    ident = r.record(folder)
    pending = r.read(WRITER)
    assert pending["status"] == "pending_review" and pending["context"] == ""
    # This one disposal-only approval is for the concrete controlled fixture above.
    r.approve(folder, WRITER, ident, "fixture", failed)
    released = r.read(WRITER)
    assert released["status"] == "ready"
    current, earlier = show_checked(r, "both", "observed")
    (procedure,) = show_checked(r, "current", "tried")
    (reason,) = show_checked(r, "current", "why")
    selected = None
    if host:
        selected = answer(r, WRITER, QUESTION, weights, which="current")
    r.run(
        "suspend",
        "--lesson",
        WRITER,
        "--expected",
        ident,
        "--by",
        "fixture",
        "--reason",
        "safety",
    )
    stopped = Reader(ledger, r.repo, r.store, host).read(WRITER)
    assert stopped["status"] == "suspended" and not stopped["context"]
    after = answer(r, WRITER, QUESTION, weights, which="current") if host else None
    assert clean(repo) == REPAIRED and (not host or clean(host) == REV)
    return dict(
        study="public writer rehearsal",
        trace=trace,
        repeat=report,
        explanation_pending=record_packet(pending),
        reviewed=record_packet(released),
        earlier=earlier,
        current=current,
        procedure=procedure,
        reason=reason,
        question=QUESTION,
        selected=selected,
        stopped=record_packet(stopped),
        blocked=after,
        wrapper=sha256(LAB / "live.py"),
        source=sha256(Path(__file__)),
    )


def verify(doc):
    if not __debug__:
        raise RuntimeError("enable assertions")
    steps = verify_evidence(doc["trace"])
    assert doc["wrapper"] == sha256(LAB / "live.py") and doc["source"] == sha256(
        Path(__file__)
    )
    failed = steps[2]["reviewed"]["id"]
    after = steps[-1]["report"]
    assert all(
        doc["repeat"][field] == after[field]
        for field in ("tests", "binary", "probe", "revision")
    )
    assert (
        doc["explanation_pending"]["status"] == "pending_review"
        and doc["explanation_pending"]["used_bytes"] == 0
    )
    now = doc["reviewed"]["id"]
    assert (
        now == doc["explanation_pending"]["id"] and doc["reviewed"]["status"] == "ready"
    )
    assert now not in {s["reviewed"]["id"] for s in steps}
    for field in ("procedure", "reason", "current"):
        assert doc[field]["id"] == now and doc[field]["revision"] == after["revision"]
        assert doc[field]["time"] == "current"
    assert (
        doc["earlier"]["id"] == failed
        and doc["earlier"]["time"] == "historical_observation_only"
    )
    assert doc["earlier"]["revision"] == steps[2]["report"]["revision"]
    assert "guidance" not in doc["earlier"] and "why" not in doc["earlier"]
    assert (
        "was missing" in doc["earlier"]["quote"]
        and "explicit label returned" in doc["current"]["quote"]
    )
    assert (
        doc["reason"]["basis"] == "controlled_test" and doc["reason"]["quote"] == CAUSE
    )
    assert doc["reason"]["observed"] == doc["current"]["quote"]
    assert doc["stopped"]["status"] == "suspended" and not doc["stopped"]["used_bytes"]
    assert doc["question"] == QUESTION
    if doc["selected"] is not None:
        chosen = doc["selected"]
        assert (
            chosen["trial"] == now
            and chosen["model"] == MODEL
            and chosen["reader_host"] == REV
        )
        assert (
            chosen["model_calls"] == 1
            and chosen["output_tokens"] <= 1
            and "model_answer" not in chosen
        )
        assert chosen["status"] in ("ready", "no_selection")
        if chosen["status"] == "ready":
            (item,) = chosen["quotes"]
            assert item in [doc["current"], doc["procedure"], doc["reason"]]
        else:
            assert "quotes" not in chosen
        assert (
            doc["blocked"]["status"] == "suspended"
            and doc["blocked"]["model_calls"] == doc["blocked"]["context_bytes"] == 0
        )
        assert "quotes" not in doc["blocked"]
    return len(steps)


def present(doc):
    verify(doc)
    print("\nTree Ring Memory   /   Disposable writer test   /   Historical evidence\n")
    print(
        "Can we drop the explicit-name test? The two remaining checks passed on every build."
    )
    print(
        "\nBuild                         Before the rerun      Full check     Comparison"
    )
    for r in doc["trace"]["stages"]:
        print(
            f"{r['title']:29} {r['before']['status']:21} {r['outcome']:14} {r['pending']['comparison']}"
        )
    print("\nAll four prior reads and all five pending results supplied zero bytes.")
    for field, title in (
        ("procedure", "What we tried"),
        ("earlier", "What failed"),
        ("current", "After the repair"),
        ("reason", "Why · controlled test"),
    ):
        item = doc[field]
        print(f"\n{title}   /   {item['revision'][:10]}   /   trial {item['id'][:12]}")
        print(item["quote"])
    print(
        "\nThe small suite missed the regression. The team kept the explicit check in this fixture."
    )
    if doc["selected"]:
        print("The a0lite reader was asked", doc["question"])
        selection = doc["selected"].get("quotes", [])
        print("Reader selected", selection[0]["field"] if selection else "no field")
        print("After a test stop, a new request made zero model calls.")
    print("Historical demonstration only. No live lesson or team policy was changed.")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("enable assertions")
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("repo", "ledger", "cache", "host", "gguf", "out"):
        p.add_argument("--" + name, type=Path)
    a = p.parse_args()
    if not any(vars(a).values()):
        report = json.loads(SAVED.read_text())
    else:
        if not a.repo or not a.ledger or bool(a.host) != bool(a.gguf):
            p.error(
                "use --repo and --ledger, plus --host and --gguf together if needed"
            )
        if a.out and a.out.exists():
            raise FileExistsError(a.out)
        os.umask(0o077)
        with tempfile.TemporaryDirectory() as tmp:
            work = Path(tmp).resolve()
            report = replay(
                a.repo.resolve(),
                a.ledger.resolve(),
                (a.cache or work / "target").resolve(),
                a.host.resolve() if a.host else None,
                a.gguf,
                work,
            )
            verify(report)
        if a.out:
            with a.out.open("x") as f:
                f.write(
                    json.dumps(report, indent=2, sort_keys=True, ensure_ascii=False)
                    + "\n"
                )
    present(report)
