"""Run the G01/G02 operator path on the known writer edit. Synthetic study, real CLI.

Run from the extracted packet root with a trusted build, a disposable Cargo
target directory, and the pinned source and a0lite trees. No model or case.
"""

import json
import os
import shutil
import subprocess
import sys
from argparse import ArgumentParser
from datetime import UTC, datetime, timedelta
from pathlib import Path
from tempfile import TemporaryDirectory

if not __debug__:
    raise RuntimeError("Keep assertions enabled")
ROOT = Path(__file__).resolve().parents[2]
if Path.cwd() != ROOT:
    raise RuntimeError("Run from the packet root")
sys.path.insert(0, str(ROOT / "review-r06/checks"))
import provenance as pr

sys.path.insert(0, str(Path(__file__).resolve().parent))
from contextlib import contextmanager

import billing
from provenance import REFS, B, E, File, instant, pair, require

KEY = pair.KEY
ARMS = ("team", "solo")
BASE = [pair.BASE, "e17ed7295ea9b7eb60be4dcf2ab58bfc8e836527"]
EDIT = ["001cb91bf426947d018c2c879f3a9485e2cc05f1", "2dc85b97212d4c833061f641ae771c80642755ce"]
RAW = (
    b":100644 100644 fd32d6973991dcd4a3d1fce30561bb8c1a492016 "
    b"50f19c3efa756dccb010df78ea852b300207ac52 M\0crates/tree-ring-memory-cli/src/main.rs\0"
)
FORECAST = [[True, True, True], [True, False, True], [True, True, True]]


def now():
    return datetime.now(UTC)


def utc(t):
    return t.isoformat(timespec="microseconds").replace("+00:00", "Z")


def exact(repo, subject):
    require(pair.known.identity(repo) == subject, "wrong_checkout")


def objects(repo, expected_parent=BASE[0], expected_change=RAW):
    def git(*args):
        return subprocess.check_output(["git", "--no-replace-objects", *args], cwd=repo)

    for commit, tree in (BASE, EDIT):
        header = git("cat-file", "commit", commit).split(b"\n\n", 1)[0].decode().splitlines()
        require([x for x in header if x.startswith("tree ")] == ["tree " + tree], "tree")
        if commit == EDIT[0]:
            require(
                [x for x in header if x.startswith("parent ")] == ["parent " + expected_parent],
                "parent",
            )
    raw = git(
        "diff-tree",
        "-r",
        "--raw",
        "--no-commit-id",
        "--no-abbrev",
        "--no-ext-diff",
        "--no-textconv",
        "--no-renames",
        "-z",
        BASE[0],
        EDIT[0],
        "--",
    )
    require(raw == expected_change, "change")
    return pr.digest(raw)


def switch(repo, subject):
    pair.clean(repo)
    pair.git(repo, "switch", "--detach", "-q", subject[0])
    exact(repo, subject)


def plan(base, edit):
    request = pair.check_order.fixture(base, edit, pair.probe(), KEY)
    for row in request["predictions"]:
        row["forecast"] = FORECAST
    request["seal"]["predictions"] = pair.check_order.rows_digest(request["predictions"])
    pair.check_order.check(request, lambda mode: mode)
    return request


def stage(source, binary, cache, lab):
    repo = lab / "local"
    base, edit = pair.known.clone_and_edit(source, repo)
    assert base == BASE and edit == EDIT
    objects(repo)
    frozen = plan(base, edit)
    writer = pair.Reader(binary, repo, None)
    runs = []
    stage_file = lab / "edit-stage.json"
    start = now()
    try:
        for label, subject in [
            ("baseline", base),
            ("edit", edit),
            ("restoration", base),
            ("approval", base),
        ]:
            if label in ("edit", "restoration"):
                switch(repo, subject)
            run = pair.measure(repo, cache, lab, label, subject, frozen["plan"]["probe"])
            runs.append(run)
            assert [pr.derive(run["tests"])[test] for test in pair.MENU] == (
                FORECAST[1] if label == "edit" else FORECAST[0]
            )
            if label == "edit":
                pair.dump(stage_file, {"inputs": frozen["seal"], "edit": run})
                prior = pair.draft(
                    writer, lab / "contrast", run, {"stage_digest": pair.sha256(stage_file)}
                )
                assert prior["outcome"] == "failed" and prior["guidance"] is None
    finally:
        if pair.clean(repo) != base[0]:
            switch(repo, base)
    controls = lab / "controls.json"
    pair.dump(
        controls,
        {
            "inputs": frozen["seal"],
            "runs": runs,
            "contrast_proof": prior["receipt"],
            "stage_digest": pair.sha256(stage_file),
        },
    )
    drafts = [
        pair.draft(writer, lab / arm, runs[-1], {"controls": pair.sha256(controls)}) for arm in ARMS
    ]
    assert drafts[0] == drafts[1] and drafts[0]["guidance"]
    assert pair.sha256(lab / "team/report.json") == pair.sha256(lab / "solo/report.json")
    exact(repo, base)
    return {
        "start": utc(start),
        "finish": utc(now()),
        "tests": len(runs) * len(pair.MENU) * 2,
        "outcomes": [[[t["passed"][k] for k in pair.MENU] for t in r["tests"]] for r in runs],
    }


def pin(lab):
    frozen = plan(BASE, EDIT)
    held = {
        "controls": File.held(lab, "controls.json"),
        "staged": File.held(lab, "edit-stage.json"),
        "plan": frozen["plan"],
        "seal": frozen["seal"],
    }
    for arm in ARMS:
        held[arm] = {
            role: {
                k: File.held(lab, path)
                for k, path in pr.assigned_paths(arm, role).items()
                if k != "filing"
            }
            for role in (B, E)
        }
    return held


def check_files(lab, repo, held, arm, role):
    files = held[arm][role]
    controls, staged = (held[s].get(lab, s) for s in ("controls", "staged"))
    require(
        controls["inputs"] == staged["inputs"] == held["seal"]
        and controls["stage_digest"] == held["staged"].expected
        and controls["runs"][1] == staged["edit"],
        "controls",
    )
    for i, m in enumerate(controls["runs"]):
        require(
            m["stage"] == ("baseline", "edit", "restoration", "approval")[i]
            and [m["commit"], m["tree"]] == (EDIT if i == 1 else BASE)
            and m["probe"] == pair.probe()
            and [pr.derive(m["tests"])[k] for k in pair.MENU]
            == (FORECAST[1] if i == 1 else FORECAST[0]),
            "stage",
        )
    report, proof, draft = [files[k].get(lab, k) for k in ("report", "proof", "trial")]
    passed = pr.check_run(report, proof, held["plan"], role)
    pr.tree(repo, proof)
    require(set(draft["watch"]) == set(proof["inputs"]), "watch")
    require(
        proof["report"] == files["report"].expected and draft["receipt"] == files["proof"].expected,
        "receipt",
    )
    require(
        draft["observed"] == pr.expected_text(passed)
        and draft["basis"] == "unknown"
        and draft["why"] is None
        and draft["previous"] is None,
        "description",
    )
    require((draft["guidance"] is None) == (role == E), "guidance")
    for key in ("lesson", "revision", "host_revision", "check", "outcome", "observed_at"):
        require(draft[key] == proof[key], "draft_" + key)
    run = controls["runs"][3 if role == B else 1]
    require(
        run["tests"] == report["tests"]
        and run["binary"] == report["binary"]
        and run["check"] == proof["check"],
        "run",
    )
    if role == B:
        require(report["controls"] == held["controls"].expected, "base_controls")
    else:
        require(
            report["stage_digest"] == held["staged"].expected
            and draft["receipt"] == controls["contrast_proof"],
            "edit_stage",
        )
    t = instant(draft["observed_at"])
    require(
        t <= now() < min(t + timedelta(days=draft[k]) for k in ("review_days", "retain_days")),
        "deadline",
    )
    return proof, draft


def record_at(lab, reader, held, arm, role, previous):
    repo = reader.repo
    exact(repo, EDIT if role == E else BASE)
    require(reader.store == lab / ("store-" + arm), "assignment")
    proof, draft = check_files(lab, repo, held, arm, role)
    files = held[arm][role]
    filing = dict(draft, previous=previous, source=REFS[role])
    path = pr.assigned_paths(arm, role)["filing"]
    raw = (json.dumps(filing, ensure_ascii=False, indent=2, sort_keys=True) + "\n").encode()
    with (lab / path).open("xb") as f:
        f.write(raw)
    files["filing"] = File(path, pr.digest(raw))
    require(files["filing"].get(lab, "filing") == filing, "stdin")
    wanted = pr.reconstruct({"description": filing, "proof": proof}, filing["guidance"])
    res = pr.parse(
        subprocess.run(
            [
                reader.binary,
                "--repo",
                repo,
                "--store",
                reader.store,
                "record",
                "--proof",
                lab / files["proof"].path,
            ],
            input=raw,
            capture_output=True,
            check=True,
            timeout=60,
        ).stdout
    )
    require(res == {"recorded": True, "id": wanted}, "record_id")
    pending(reader, role, wanted, filing)
    return wanted


def pending(reader, role, wanted, filing):
    row = reader.read(KEY)
    pair.hold(row, "pending_review")
    require(
        row["id"] == wanted
        and row["lesson"] == KEY
        and row["reviewed"] is False
        and row["comparison"] == ("reversed" if role == B else "first")
        and row["code_status"] == "ready"
        and row["changed_paths"] == []
        and row["check"] == filing["check"]
        and row["checkout"] == row["tested"] == filing["revision"],
        "pending",
    )
    for field, days in (("review_due", "review_days"), ("expires", "retain_days")):
        require(
            instant(row[field])
            == instant(filing["observed_at"]) + timedelta(days=filing[days])
            > now(),
            "pending_clock",
        )


def investigate_pair(lab, reader, held, arm, ids, *, parent=BASE[0], change=RAW):
    """Operator path on the original B. Never catch and waive an investigate refusal."""
    repo = reader.repo
    exact(repo, BASE)
    require(reader.store == lab / ("store-" + arm), "assignment")
    objects(repo, parent, change)
    history = reader.run("history", "--lesson", KEY)
    require(history["operator_only"] is True and len(history["attempts"]) == 2, "history")
    filings = {}
    recorded = {}
    for role, item in zip((B, E), history["attempts"], strict=True):
        proof, draft = check_files(lab, repo, held, arm, role)
        trial = held[arm][role]["filing"].get(lab, "filing")
        require(
            trial == dict(draft, source=REFS[role], previous=ids[E] if role == B else None),
            "predecessor",
        )
        entry = item["entry"]
        require(
            item["lesson"] == KEY
            and item["id"] == ids[role] == entry["id"]
            and item["time_status"] == "ready"
            and entry["approval"] is None
            and entry.get("suspension") is None,
            "history_id_or_state",
        )
        evidence = entry["evidence"]
        stored = evidence["trial"]
        require(
            instant(stored["observed_at"]) == instant(trial["observed_at"])
            and dict(stored, observed_at=trial["observed_at"]) == trial,
            "history_trial",
        )
        for k in ("inputs", "probe", "measurement"):
            require(evidence[k] == proof[k], "history_" + k)
        require(
            pr.reconstruct({"description": trial, "proof": proof}, trial["guidance"]) == ids[role],
            "history_digest",
        )
        recorded[role] = instant(entry["recorded_at"])
        require(instant(trial["observed_at"]) <= recorded[role] <= now(), "history_clock")
        filings[role] = trial
    require(
        ids[B] != ids[E]
        and recorded[E] < recorded[B]
        and instant(filings[E]["observed_at"]) < instant(filings[B]["observed_at"]),
        "order",
    )
    require(
        filings[E]["check"] == filings[B]["check"]
        and filings[E]["outcome"] == "failed"
        and filings[B]["outcome"] == "worked",
        "comparison",
    )
    pending(reader, B, ids[B], filings[B])
    exact(repo, BASE)


def verify_ready(lab, reader, host, held, arm, ids, frozen=None):
    exact(reader.repo, BASE)
    row = reader.read(KEY)
    require(
        row["id"] == ids[B] and row["status"] == "ready" and row["comparison"] == "reversed",
        "approval",
    )
    packet = pr.parse(row["context"].encode())
    require(
        packet[B]["id"] == ids[B]
        and packet[E]["id"] == ids[E]
        and packet["guidance"] == held[arm][B]["trial"].get(lab, "trial")["guidance"],
        "packet_ids",
    )
    if frozen is None:
        frozen = pr.held_fixture(lab, arm, row, BASE, EDIT, pair.probe())
    for role in (B, E):
        require(frozen["sources"][role]["files"] == held[arm][role], "file_pins")
    for key in ("controls", "staged", "seal", "plan"):
        require(frozen[key] == held[key], "source_pins")
    common = pr.gate(lab, reader, host, arm, frozen, row)
    return frozen, common


@contextmanager
def span(log, name):
    start = utc(now())
    state = "incomplete"
    try:
        yield
        state = "complete"
    finally:
        log.append(billing.charge(name, start, utc(now()), state))


FAULTS = {
    "valid": None,
    "wrong_parent": "parent",
    "altered_change": "change",
    "stale_report": "changed_report",
    "wrong_earlier_id": "predecessor",
    "wrong_head_id": "history_id_or_state",
    "stop_team_E": "operator_stop",
    "between_stores": "operator_stop",
    "stop_solo_E": "operator_stop",
    "solo_history_mismatch": "history_id_or_state",
    "changed_before_common": "changed_report",
}


def scenario(stage_dir, lab, binary, host, stage_time, fault):
    repo = stage_dir / "local"
    for sub in (*ARMS, "contrast"):
        shutil.copytree(stage_dir / sub, lab / sub)
    for file in ("controls.json", "edit-stage.json"):
        shutil.copyfile(stage_dir / file, lab / file)
    readers = {a: pair.Reader(binary, repo, lab / ("store-" + a)) for a in ARMS}
    for r in readers.values():
        assert r.run("init")["format"] == 2
        pair.hold(r.read(KEY), "missing")
    held = pin(lab)
    log = []
    events = []
    frozen = {}
    ids = {a: {} for a in ARMS}
    reason = None
    common = None

    def emit(arm, kind):
        events.append({"arm": arm, "event": kind, "at": utc(now())})

    def corrupt():
        with (lab / "contrast/report.json").open("ab") as f:
            f.write(b" ")

    try:
        for a, r in readers.items():
            with span(log, a):
                exact(repo, BASE)
                objects(repo)
                pair.hold(r.read(KEY), "missing")
                try:
                    switch(repo, EDIT)
                    ids[a][E] = record_at(lab, r, held, a, E, None)
                    emit(a, "E pending, first, empty")
                    require(fault != "stop_" + a + "_E", "operator_stop")
                finally:
                    switch(repo, BASE)
                    emit(a, "exact B restored")
                ids[a][B] = record_at(lab, r, held, a, B, ids[a][E])
                emit(a, "B pending, reversed, empty")
                options = {}
                expected = dict(ids[a])
                if a == "team":
                    if fault == "wrong_parent":
                        options["parent"] = EDIT[0]
                    if fault == "altered_change":
                        options["change"] = RAW.replace(b"100644", b"100755", 1)
                    if fault == "stale_report":
                        corrupt()
                    if fault == "wrong_earlier_id":
                        expected[E] = "0" * 64
                    if fault == "wrong_head_id":
                        expected[B] = "0" * 64
                if a == "solo" and fault == "solo_history_mismatch":
                    expected[B] = "1" * 64
                investigate_pair(lab, r, held, a, expected, **options)
                emit(a, "matched two private rows and both sources")
                assert r.approve(lab / a, KEY, ids[a][B], "fixture", contrast=ids[a][E]) == {
                    "approved": True,
                    "id": ids[a][B],
                }
                frozen[a], _ = verify_ready(lab, r, host, held, a, ids[a])
                emit(a, "B ready with E historical")
            require(fault != "between_stores" or a != "team", "operator_stop")
        with span(log, "shared"):
            objects(repo)
            if fault == "changed_before_common":
                corrupt()
            texts = [
                verify_ready(lab, readers[a], host, held, a, ids[a], frozen[a])[1] for a in ARMS
            ]
            require(texts[0] == texts[1], "common_fields")
            exact(repo, BASE)
            common = pr.digest(texts[0].encode())
            emit("shared", "both pairs rechecked")
    except pr.Hold as err:
        reason = str(err)
    assert FAULTS[fault] == reason
    exact(repo, BASE)
    # Forensic checks after the measured path are not a retry or reader delivery.
    states = {a: r.read(KEY)["status"] for a, r in readers.items()}
    assert (common is not None) == (reason is None)
    if fault == "between_stores":
        assert states == {"team": "ready", "solo": "missing"} and len(log) == 1
    if fault == "changed_before_common":
        assert states == {"team": "ready", "solo": "ready"} and log[-1]["state"] == "incomplete"
    for e in events:
        interval = next(c for c in log if c["id"] == e["arm"])
        assert interval["start"] <= e["at"] <= interval["finish"]
    return {
        "case": fault,
        "events": events,
        "charges": log,
        "arithmetic": billing.audit(stage_time, log),
        "end_checkout": "B",
        "private_states": states,
        "pair_check": "pass" if common else "held",
        "reason": reason,
        "common_sha256": common,
        "selector_calls": 0,
        "proposal": None,
        "ids": ids if common else None,
    }


def ordinary_control(lab, binary, arm):
    """A separate ledger for each failed ordinary investigation. Neither is approved."""
    with TemporaryDirectory() as tmp:
        t = Path(tmp)
        for folder in (*ARMS, "contrast"):
            shutil.copytree(lab / folder, t / folder)
        for member in ("controls.json", "edit-stage.json"):
            shutil.copyfile(lab / member, t / member)
        repo = lab / "local"
        held = pin(t)
        r = pair.Reader(binary, repo, t / ("store-" + arm))
        assert r.run("init")["format"] == 2
        try:
            switch(repo, EDIT)
            earlier = record_at(t, r, held, arm, E, None)
        finally:
            switch(repo, BASE)
        head = record_at(t, r, held, arm, B, earlier)
        msg = "both observed revisions must be in this checkout history"
        pair.rejects(lambda: r.run("investigate", "--lesson", KEY), msg)
        row = r.read(KEY)
        pair.hold(row, "pending_review")
        assert row["id"] == head and row["comparison"] == "reversed"
        return {
            "error": msg,
            "checkout": "B",
            "comparison": "reversed",
            "status": row["status"],
            "bytes": row["used_bytes"],
            "approval_attempted": False,
        }


def replay(lab, binary, host, time):
    refusals = {a: ordinary_control(lab, binary, a) for a in ARMS}
    results = []
    for fault in FAULTS:
        with TemporaryDirectory() as tmp:
            results.append(scenario(lab, Path(tmp), binary, host, time, fault))
    return {
        "kind": "known Writer fixture only",
        "base": BASE,
        "edit": EDIT,
        "reviewed_delta_sha256": objects(lab / "local"),
        "binary_sha256": pair.sha256(binary),
        "host_tree_commit": pair.clean(host),
        "menu": pair.MENU,
        "teaching": time,
        "cases": results,
        "ordinary_controls": refusals,
    }


def main():
    os.umask(0o077)
    os.environ.update(
        GIT_CONFIG_GLOBAL=os.devnull,
        GIT_CONFIG_NOSYSTEM="1",
        GIT_NO_REPLACE_OBJECTS="1",
        GIT_AUTHOR_DATE="2026-12-21T17:00:00Z",
        GIT_COMMITTER_DATE="2026-12-21T17:00:00Z",
    )
    parser = ArgumentParser(description=__doc__)
    for n in ("repo", "binary", "host", "cache"):
        parser.add_argument("--" + n, type=Path, required=True)
    a = parser.parse_args()
    src, binary, host = [p.resolve(strict=True) for p in (a.repo, a.binary, a.host)]
    cache = a.cache.resolve()
    assert not any(cache.is_relative_to(p) for p in (src, host))
    assert pair.clean(host) == pair.REV and pair.sha256(binary) == pair.COMPANION
    with TemporaryDirectory() as tmp:
        lab = Path(tmp).resolve()
        work = stage(src, binary, cache, lab)
        report = replay(lab, binary, host, work)
    assert (
        pair.clean(host) == pair.REV
        and pair.clean(src) == BASE[0]
        and pair.sha256(binary) == pair.COMPANION
    )
    print(json.dumps(report, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
