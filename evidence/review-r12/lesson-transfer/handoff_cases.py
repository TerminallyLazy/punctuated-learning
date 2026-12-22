"""A known Writer regression, separate correction controls and a fresh final handoff."""

import json
import os
import subprocess
import sys
from pathlib import Path
from unittest.mock import patch

import boundary
import quote_reader
from boundary import WRITER
from coverage_trial import FAULT, MAIN, OLD
from reader_cases import Turn, exact_quotes, stop
from subject import HOST, MODEL, sha

CAUTION = (
    "Keep the explicit-name check. This build did not return the note when "
    "Willow-A was supplied explicitly. Recheck before relying on it."
)
WHY = (
    "In this fixture the explicit writer saved Willow_A while the next workflow "
    "looked for Willow-A. Restoring the original label restored recall."
)
QUESTION = "What happened to the note written with an explicit project name?"


def hold(row, status, ident):
    assert row["status"] == status and row.get("id") == ident, (row["status"], status)
    assert row["context"] == "" and row["used_bytes"] == 0


def capture(w, reader, name, previous, status, failed=False, unavailable=False):
    before = reader.read(WRITER)
    if status == "ready":
        assert before["status"] == "ready" and before["id"] == previous
    else:
        hold(before, status, previous)
    first = w.runner.predecessor(reader, WRITER)
    assert first == (previous, "over_budget" if status == "ready" else status)
    report = boundary.observe(WRITER, w.repo, w.cli)
    assert w.runner.predecessor(reader, WRITER) == first
    if unavailable:
        assert report["ok"] is None and report["observed"] == "probe_unavailable"
        assert not report["tests"]
    else:
        assert report["ok"] is (not failed)
        assert report["observed"] == ("missed_explicit" if failed else "all_passed")
        signals = {
            "explicit": {"label": "Willow_A" if failed else "Willow-A", "visible": not failed},
            "implicit": {"label": "Willow-A", "visible": True},
            "decoy": {"label": "Other_B" if failed else "Other-B", "visible": False},
        }
        assert (
            report["tests"]
            == [
                {
                    "passed": {"explicit": not failed, "implicit": True, "decoy": True},
                    "measurements": signals,
                }
            ]
            * 2
        )
    path = w.home / name
    original = boundary.draft(reader, report, path, "fixture", previous)
    assert original["why"] is None and original["basis"] == "unknown"
    assert bool(original["guidance"]) == (report["ok"] is True)
    evidence = w.proof(path, WRITER, previous, boundary.fingerprint(WRITER))
    proof = json.loads((path / "proof.json").read_bytes())
    body = dict(original, source=name + "/report.json")
    # Keep only public synthetic records so the receipt chain can be checked offline.
    info = {
        "before": status,
        "digests": evidence,
        "report": report,
        "proof": proof,
        "draft": original,
    }
    return path, body, info


def file_observation(w, reader, folder, body, label):
    filename = folder / (label + ".json")
    w.runner.dump(filename, body)
    ident = reader.run("record", "--proof", folder / "proof.json", body=body)["id"]
    assert ident != body["previous"] and json.loads(filename.read_bytes()) == body
    hold(reader.read(WRITER), "pending_review", ident)
    return {"body": body, "id": ident, "file": sha(filename), "pending": "pending_review"}


def review(reader, folder, record, contrast=None):
    ident, body = record["id"], record["body"]
    reader.approve(folder, WRITER, ident, "fixture", contrast)
    ready = reader.read(WRITER)
    assert ready["status"] == "ready" and ready["id"] == ident and ready["used_bytes"] > 0
    packet = json.loads(ready["context"])
    current = packet["current"]
    assert current["id"] == ident and packet["guidance"] == body["guidance"]
    for key in ("outcome", "tried", "observed", "source", "why", "basis", "receipt", "revision"):
        assert current[key] == body[key]
    old = packet["historical_contrast_only"]
    if contrast is None:
        assert old is None
    else:
        assert old["id"] == contrast and "guidance" not in old
        assert old["why"] is None and old["basis"] == "unknown"
    record.update(
        review="ready", contrast=contrast, due=packet["review_due"], approved=packet["reviewed_at"]
    )
    return packet


def rehearse(w, name, status, previous=None, failed=False, contrast=None):
    with w.case(name):
        r = w.reader
        folder, body, info = capture(w, r, name, previous, status, failed=failed)
        if failed:
            body["guidance"] = CAUTION
        record = file_observation(w, r, folder, body, "filing")
        review(r, folder, record, contrast)
        assert sha(folder / "trial.json") == info["digests"]["trial"]
        info.update(name=name, filing=record)
        return info


def refuse(fn, expected):
    try:
        fn()
    except RuntimeError as err:
        assert expected in str(err), str(err)
        return
    raise AssertionError("negative control accepted")


def invalid_filings(w):
    r = w.runner.Reader(w.ledger, w.repo, w.home / "correction", w.host)
    assert r.run("init")["format"] == 2
    with w.case("failure-without-guidance"):
        folder, body, info = capture(w, r, "uncorrected", None, "missing", failed=True)
        bad = file_observation(w, r, folder, body, "uncorrected")
        refuse(lambda: r.approve(folder, WRITER, bad["id"], "fixture"), "invalid lesson review")
        hold(r.read(WRITER), "pending_review", bad["id"])
        bad["review"] = "refused"
    with w.case("corrected-failure"):
        corrected = dict(body, previous=bad["id"], guidance=CAUTION)
        good = file_observation(w, r, folder, corrected, "corrected")
        review(r, folder, good)
        info.update(initial=bad, corrected=good)
    with w.case("inconclusive-with-guidance"):
        with patch.object(
            boundary, "once", side_effect=RuntimeError("deliberate unavailable probe")
        ):
            uncertain, trial, record = capture(
                w, r, "unavailable", good["id"], "ready", unavailable=True
            )
        trial["guidance"] = CAUTION
        refuse(
            lambda: r.run("record", "--proof", uncertain / "proof.json", body=trial),
            "inconclusive trial cannot prescribe guidance",
        )
        assert r.read(WRITER)["id"] == good["id"] and r.read(WRITER)["status"] == "ready"
        record["filing"] = "refused"
    return info, record


def live(w, action, period, field=None, allowed=("ready",)):
    env = dict(
        os.environ,
        TRM_REPO=str(w.repo),
        TRM_HOST=str(w.host),
        TRM_LEDGER=str(w.ledger),
        TRM_STORE=str(w.store),
        TRM_READER_PYTHON=sys.executable,
        TRM_GGUF=str(w.model),
    )
    cmd = [sys.executable, "-I", "-B", w.directory / "live.py", action, WRITER, "--time", period]
    if action == "show":
        assert field is not None
        cmd.extend(["--field", field])
    else:
        assert action == "ask" and field is None
    with w.case("-".join([action, period, field or "question", allowed[0]])):
        row = w.reader.read(WRITER)
        proc = subprocess.run(
            cmd,
            input=QUESTION + "\n" if action == "ask" else "",
            check=False,
            capture_output=True,
            text=True,
            env=env,
            timeout=120,
        )
        assert proc.stdout.strip(), proc.stderr[-500:]
        data = json.loads(proc.stdout)
        status = data["status"]
        assert status in allowed, (status, allowed)
        assert proc.returncode == (0 if status == "ready" else 2)
        if status == "ready":
            exact_quotes(data, row)
            tags = {
                "current": ["current"],
                "past": ["historical_observation_only"],
                "both": ["current", "historical_observation_only"],
            }
            assert [q["time"] for q in data["quotes"]] == tags[period]
            if field is not None:
                assert all(q["field"] == field for q in data["quotes"])
        else:
            assert "quotes" not in data
        assert "model_answer" not in data
        assert data["model_calls"] == int(action == "ask" and status in ("ready", "no_selection"))
        if action == "ask" and data["model_calls"]:
            assert data["reader_host"] == HOST and data["model"] == MODEL
            assert data["prompt_tokens"] + 1 <= 2048 and data["output_tokens"] <= 1
        return {
            "action": action,
            "time": period,
            "field": field,
            "status": status,
            "calls": data["model_calls"],
            "quotes": data.get("quotes", []),
            "bytes": data.get("context_bytes"),
            "tokens": data.get("prompt_tokens"),
            "revision": w.revision,
        }


def run(w):
    # Disposable public diagnostic only. No live workspace, model or users during edits.
    stages = [rehearse(w, "baseline", "missing")]
    doc = Path("README.md")
    text = (w.repo / doc).read_text()
    original = sha(w.repo / MAIN)
    w.edit(doc, text, text + "\nDisposable test, no runtime effect.\n", "Documentation only")
    stages.append(rehearse(w, "documentation", "recheck_revision", stages[0]["filing"]["id"]))
    assert sha(w.repo / MAIN) == original
    w.edit(Path(MAIN), OLD, FAULT, "Only explicit names changed")
    failed = rehearse(
        w,
        "edited",
        "changed_inputs",
        stages[1]["filing"]["id"],
        failed=True,
        contrast=stages[1]["filing"]["id"],
    )
    stages.append(failed)
    correction, unavailable = invalid_filings(w)
    assert correction["initial"]["id"] != failed["filing"]["id"]
    w.edit(Path(MAIN), FAULT, OLD, "Original code restored")
    assert sha(w.repo / MAIN) == original and w.revision != w.original
    contrast = failed["filing"]["id"]
    restored = rehearse(w, "restored", "changed_inputs", contrast, contrast=contrast)
    stages.append(restored)
    displays = [live(w, "show", "current", "why", ("missing_field",))]
    with w.case("review-explanation"):
        basic = restored["filing"]
        path = w.home / "restored"
        body = dict(basic["body"], previous=basic["id"], basis="controlled_test", why=WHY)
        updated = file_observation(w, w.reader, path, body, "explained")
        packet = review(w.reader, path, updated, contrast)
        assert basic["due"] == updated["due"] and basic["approved"] != updated["approved"]
        assert w.proof(path, WRITER, contrast, boundary.fingerprint(WRITER)) == restored["digests"]
        # Resolve only the exact known fixture citation, never an arbitrary ledger path.
        old = packet["historical_contrast_only"]
        assert (
            old["source"] == "edited/report.json"
            and old["revision"] == failed["report"]["revision"]
        )
        citation = w.home / "edited"
        assert sha(citation / "proof.json") == old["receipt"] == failed["digests"]["proof"]
        assert sha(citation / "report.json") == failed["proof"]["report"]
        assert json.loads((citation / "report.json").read_bytes()) == failed["report"]
        assert old["measurement"] == failed["report"]["observed"] == "missed_explicit"
        assert not quote_reader.extract(quote_reader.eligible(packet, "current"), "D")
        assert not quote_reader.extract(quote_reader.eligible(packet, "past"), "C")
        assert not quote_reader.extract(quote_reader.eligible(packet, "both"), "C")
    for period in ("current", "past", "both"):
        for field in ("observed", "tried"):
            displays.append(live(w, "show", period, field))
        displays.append(
            live(
                w, "show", period, "why", ("ready",) if period == "current" else ("missing_field",)
            )
        )
        displays.append(live(w, "ask", period, allowed=("ready", "no_selection")))
    with w.case("confirmed-stop"):
        stop(w.reader, WRITER, updated["id"])
    displays.append(live(w, "ask", "current", allowed=("suspended",)))
    turn = Turn(w)
    try:
        stopped = turn.call("check-no-dispatch", "suspended", key=WRITER, question=QUESTION)
    finally:
        turn.engine.close()
    # Use neither the restoration child nor its ledger for the final demonstration.
    w.store = w.home / "final-ledger"
    w.restore()
    assert w.reader.run("init")["format"] == 2
    final = rehearse(w, "final", "missing")
    assert final["filing"]["id"] != stages[0]["filing"]["id"]
    displays.append(live(w, "show", "current", "observed"))
    displays.append(live(w, "show", "past", "observed", ("no_reviewed_contrast",)))
    displays.append(live(w, "ask", "current", allowed=("ready", "no_selection")))
    return {
        "stages": stages,
        "correction": correction,
        "inconclusive": unavailable,
        "explained": updated,
        "abstention": "D yielded no fields",
        "displays": displays,
        "stop": stopped,
        "final": final,
    }
