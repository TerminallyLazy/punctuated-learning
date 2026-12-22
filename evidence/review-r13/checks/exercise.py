"""Run the proposed operator examples on disposable public fixtures only."""

import argparse
import json
import os
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

HERE = Path(__file__).resolve().parent
R12 = HERE.parents[1] / "review-r12/lesson-transfer"
sys.path[:0] = [str(HERE), str(R12)]
import commands as cmd
from subject import HOST, MODEL, SUBJECT, TREE, exact, sha
from test_amended import Work, load, now

LEGACY = "997174eae2e1c316df3e00796e805f0177ade1e0"
LEGACY_TREE = "57fd3801fb41ae118160718021701a416ee90c85"
WRITER = "writer_boundaries"
if not __debug__:
    raise RuntimeError("Enable assertions.")


class Session:
    def __init__(self, w, name, key=WRITER, host=None):
        self.w, self.key, self.name = w, key, name
        self.r = w.runner.Reader(w.ledger, w.repo, w.home / ("store " + name), host)
        assert self.r.run("init") == {"format": 2, "initialized": True}
        self.id = None
        self.events = []
        self.probes = {}
        self.views = {}
        self.data = {
            "case": name,
            "key": key,
            "events": self.events,
            "probes": self.probes,
            "views": self.views,
        }
        self.env = {
            "PATH": os.environ["PATH"],
            "HOME": str(w.home),
            "TMPDIR": str(w.home),
            "LANG": "C.UTF-8",
            "TRM_LEDGER": str(w.ledger),
            "TRM_REPO": str(w.repo),
            "TRM_STORE": str(self.r.store),
            "TRM_HOST": str(host or ""),
            "KEY": key,
            "REVIEWER": "fixture",
        }
        self.current = None

    def run(self, instruction, ok=True, **env):
        code = cmd.SETUP + "\n" + instruction
        p = subprocess.run(
            ["bash", "--noprofile", "--norc", "-eu", "-o", "pipefail", "-c", code],
            cwd=self.w.home,
            capture_output=True,
            text=True,
            env=self.env | env,
            check=False,
            timeout=180,
        )
        if ok:
            assert p.returncode == 0, (self.name, instruction, p.stderr[:500], p.stdout[:200])
        return p

    def recall(self, status):
        row = json.loads(self.run(cmd.RECALL).stdout)
        assert row == self.r.read(self.key)
        assert row["lesson"] == self.key and row["status"] == status and row["id"] == self.id
        n = row["used_bytes"]
        assert n == len(row["context"].encode()) and bool(n) == (status == "ready")
        state = {"id": self.id, "status": status, "used_bytes": n}
        if status == "suspended":
            assert row["suspension_reason"] == "recheck"
            state["cutoff"] = row["suspended_at"]
        if n:
            packet = json.loads(row["context"])
            assert row["reviewed"] and packet["current"]["id"] == self.id
            assert packet["guidance"] == self.current["guidance"] and packet["guidance"]
            for k in (
                "outcome",
                "observed",
                "basis",
                "why",
                "tried",
                "revision",
                "source",
                "receipt",
                "host_revision",
            ):
                assert packet["current"][k] == self.current[k]
            state.update(
                approved=packet["reviewed_at"],
                due=packet["review_due"],
                expires=row["expires"],
                guidance=packet["guidance"],
            )
        return state

    def note(self, action, result, status="pending_review", **kw):
        self.events.append(dict(command=action, result=result, **kw, **self.recall(status)))

    def measure(self, label, status, *, failed=False, unavailable=False):
        import boundary
        from handoff_cases import capture

        assert self.key == WRITER
        args = (self.w, self.r, label, self.id, status)
        if unavailable:
            with patch.object(boundary, "once", side_effect=RuntimeError("fixture unavailable")):
                self.folder, body, info = capture(*args, unavailable=True)
        else:
            self.folder, body, info = capture(*args, failed=failed)
        self.attach(label, info)
        return body

    def attach(self, label, info):
        assert label not in self.probes
        self.probes[label] = info
        self.probe = label
        self.env["PROOF"] = str(self.folder / "proof.json")
        self.protect()

    def protect(self):
        for key in ("report", "proof", "trial"):
            assert sha(self.folder / (key + ".json")) == self.probes[self.probe]["digests"][key]

    def reject(self, command, example, message, **env):
        old = self.r.read(self.key)
        p = self.run(example, False, **env)
        assert p.returncode != 0 and message in p.stderr and not p.stdout, (p.returncode, p.stderr)
        assert old == self.r.read(self.key)
        self.note(command, "refused", reason=message, exit=p.returncode, probe=self.probe)
        self.protect()

    def record(self, body, invalid=False):
        assert body["previous"] == self.id
        filing = self.folder / f"filing {len(self.events)}.json"
        self.w.runner.dump(filing, body)
        self.env["FILING"] = str(filing)
        if invalid:
            self.reject("record", cmd.RECORD, "inconclusive trial cannot prescribe guidance")
            self.events[-1].update(body=body, file=sha(filing))
            return
        result = json.loads(self.run(cmd.RECORD).stdout)
        assert result["recorded"] is True and self.id != result["id"]
        self.id = self.env["ID"] = result["id"]
        self.current = body
        self.note("record", "filed", probe=self.probe, body=body, file=sha(filing))
        self.protect()

    def approve(self):
        review = json.loads(self.run(cmd.INVESTIGATE).stdout)
        assert review["id"] == self.id and not review["applied"]
        decision = json.loads(self.run(cmd.APPROVE).stdout)
        assert decision == {"approved": True, "id": self.id}
        self.note("approve", "approved", "ready", probe=self.probe)
        self.protect()
        self.events[-1]["investigate"] = review["review"]

    def positive(self, label):
        """An ordinary Finder capture or a two-repeat, scripted host boundary."""
        import boundary

        w, r, key = self.w, self.r, self.key
        assert w.runner.predecessor(r, key) == (None, "missing")
        self.folder = w.home / label
        if key == "finder":
            report = w.runner.observe(key, w.repo, w.cli)
            assert report["ok"] and report["observed"] == "regular_ignored"
            assert report["controls"] == ["clean_start", "metadata_preserved", "symlink_refused"]
            draft = w.runner.write_trial(r, report, self.folder, "fixture", None)
            body = dict(draft, why=w.runner.REGISTRY[key]["why"], basis="source_report")
        else:
            report = boundary.observe(key, w.repo, w.cli, r.host)
            assert report["ok"] and report["host_revision"] == boundary.verify_host(key, r.host), (
                report
            )
            for test in report["tests"]:
                assert test["passed"] == {"reply": True, "proof": True}
            draft = boundary.draft(r, report, self.folder, "fixture", None)
            body = draft.copy()
        assert w.runner.predecessor(r, key) == (None, "missing")
        assert report["binary"] == sha(w.cli) and report["revision"] == w.revision
        proof = load(self.folder / "proof.json")
        assert r.manifest(w.revision, draft["watch"]) == proof["inputs"]
        refs = {k: sha(self.folder / (k + ".json")) for k in ("report", "proof", "trial")}
        assert refs["report"] == proof["report"] and refs["proof"] == draft["receipt"]
        refs.update(at=report["observed_at"], revision=w.revision, probe=report["probe"])
        self.attach(
            label,
            {
                "before": "missing",
                "digests": refs,
                "report": report,
                "proof": proof,
                "draft": draft,
            },
        )
        self.record(dict(body, source=label + "/report.json"))
        self.approve()

    def view(self, name, action, want, *, mode="ordinary", host=None, plain=False):
        import quote_reader as qr
        from handoff_cases import QUESTION as WRITER_Q
        from reader_cases import QUESTION as FINDER_Q
        from reader_cases import exact_quotes

        w = self.w
        h = host if host is not None else (self.r.host or w.host)
        real = w.runner.Reader(w.ledger, w.repo, self.r.store, h)
        row = real.read(self.key)
        q = {"finder": FINDER_Q, WRITER: WRITER_Q}.get(self.key, "Did the test receive a reply?")
        root = w.home / (self.name + " " + name)
        root.mkdir()
        steps = root / "steps"
        steps.touch()
        target = root / "expected"
        if row["status"] == "ready":
            packet = json.loads(row["context"])
            evidence, _ = qr.prompt_data(qr.eligible(packet, "current"), q)
            target.write_text(
                "<|im_start|>system\n" + qr.SYSTEM + "<|im_end|>\n"
                "<|im_start|>user\n" + evidence + "<|im_end|>\n<|im_start|>assistant\n"
            )
        env = {
            "QUESTION": q,
            "Q": sys.executable,
            "LIVE": str(w.directory / "live.py"),
            "TRM_HOST": str(h),
            "TRM_READER_PYTHON": sys.executable,
            "TRM_GGUF": str(w.model),
        }
        if not plain:
            env.update(
                EXPECTED=str(target),
                STEPS=str(steps),
                INTERVENTION=mode,
                REAL_LEDGER=str(w.ledger),
                METER=str(HERE / "meter.py"),
            )
            for variable, kind in (("TRM_LEDGER", "ledger"), ("TRM_READER_PYTHON", "reader")):
                prog = root / kind
                prog.write_text('#!/bin/sh\nexec "$Q" -I -B "$METER" ' + kind + ' "$@"\n')
                prog.chmod(0o700)
                env[variable] = str(prog)
        example = {"show": cmd.SHOW, "ask": cmd.ASK}[action]
        p = self.run(example, False, **env)
        events = [json.loads(line) for line in steps.read_text().splitlines()]
        actual = json.loads(p.stdout)
        status = actual["status"]
        print(self.name, name, status, [e["event"] for e in events], flush=True)
        allowed = {want} if isinstance(want, str) else set(want)
        assert status in allowed and p.returncode == (0 if status == "ready" else 2), (
            self.name,
            name,
            actual,
            p.stderr[-550:],
            events,
        )
        assert actual["lesson"] == self.key
        if status == "ready":
            exact_quotes(actual, row)
        else:
            assert not set(actual).intersection(
                {"answer", "quotes", "context", "guidance", "response"}
            )
            assert (
                self.current["observed"] not in p.stdout and self.current["tried"] not in p.stdout
            )
            if self.current["guidance"]:
                assert self.current["guidance"] not in p.stdout
        if mode in ("before", "after"):
            assert real.read(self.key)["status"] == "suspended"
        else:
            assert real.read(self.key) == row
        self.views[name] = {
            "action": action,
            "mode": mode,
            "instrumented": not plain,
            "host": HOST if h == w.host else LEGACY,
            "host_tree": exact(h, HOST if h == w.host else LEGACY),
            "subject": w.revision,
            "id": self.id,
            "exit": p.returncode,
            "trace": events,
            "result": actual,
        }
        self.protect()
        return actual


def exercise(w, legacy):
    from coverage_trial import FAULT, MAIN, OLD
    from handoff_cases import CAUTION

    def reject(s):
        s.reject("approve", cmd.APPROVE, "invalid lesson review")
        s.view("held", "show", "pending_review")
        s.view("not-sent", "ask", "pending_review")

    cases = []
    with w.case("inconclusive"):
        s = Session(w, "inconclusive")
        cases.append(s.data)
        # Recover after a real stop. Confirm the cutoff before doing any new work.
        baseline = s.measure("before-stop", "missing")
        s.record(baseline)
        s.approve()
        stopped = s.r.run(
            "suspend",
            "--lesson",
            WRITER,
            "--expected",
            s.id,
            "--by",
            "fixture",
            "--reason",
            "recheck",
        )
        assert stopped == {"id": s.id, "status": "suspended"}
        s.note("suspend", "stopped", "suspended", probe=s.probe)
        s.events[-1]["confirmed"] = now()
        body = s.measure("no-controls", "suspended", unavailable=True)
        assert body["observed_at"] > s.events[-1]["confirmed"]
        s.record(body)
        reject(s)
        s.record(dict(body, previous=s.id, guidance=CAUTION), invalid=True)
        fresh = s.measure("remeasured", "pending_review")
        assert fresh["receipt"] != body["receipt"] and fresh["observed_at"] > body["observed_at"]
        s.record(fresh)
        s.approve()
        s.view("new-result", "show", "ready")
        previous = s
    for key, host in (("plugin_0101", legacy), ("plugin_0190", w.host)):
        with w.case(key):
            s = Session(w, key, key, host)
            cases.append(s.data)
            s.positive("capture-" + key)
            s.view("matching", "show", "ready")
            if key == "plugin_0101":
                s.view("unverified", "ask", "reader_error")
                s.view("wrong-host", "ask", "changed_host", host=w.host)
            else:
                s.view("modern", "ask", ("ready", "no_selection"))
    with w.case("send"):
        s = Session(w, "send", "finder")
        cases.append(s.data)
        s.positive("finder-test")
        s.view("display", "show", "ready")
        a = s.view("plain", "ask", ("ready", "no_selection"), plain=True)
        b = s.view("ordinary", "ask", ("ready", "no_selection"))
        assert a == b
        s.view("lost-check", "ask", "reader_error", mode="error")
        s.view("late-stop", "ask", "changed_after_delivery", mode="after")
        s.view("held", "show", "suspended")
    with w.case("before"):
        s = Session(w, "before", "finder")
        cases.append(s.data)
        s.positive("finder-stop")
        s.view("early-stop", "ask", "changed_before_delivery", mode="before")
    doc = Path("README.md")
    text = (w.repo / doc).read_text()
    w.edit(doc, text, text + "\nDisposable test, no runtime effect.\n", "Documentation only")
    with w.case("new-revision"):
        previous.view("docs-changed", "show", "recheck_revision")
    w.edit(Path(MAIN), OLD, FAULT, "Only explicit names changed")
    with w.case("changed-inputs"):
        previous.view("writer-changed", "ask", "changed_inputs")
    with w.case("caution"):
        s = Session(w, "caution")
        cases.append(s.data)
        body = s.measure("regression", "missing", failed=True)
        s.record(dict(body, guidance=CAUTION))
        s.reject("approve", cmd.APPROVE, "check the current attempt", ID="0" * 64)
        s.events[-1]["submitted"] = "0" * 64
        wrong = s.folder / "another receipt.json"
        wrong.write_bytes((s.folder / "proof.json").read_bytes() + b"\n")
        s.reject("approve", cmd.APPROVE, "receipt does not match", PROOF=str(wrong))
        s.events[-1]["submitted"] = sha(wrong)
        s.approve()
        s.view("failed-observation", "show", "ready")
    with w.case("correction"):
        s = Session(w, "correction", host=w.host)
        cases.append(s.data)
        body = s.measure("no-caution", "missing", failed=True)
        s.record(body)
        reject(s)
        prior = s.id
        s.record(dict(body, guidance=CAUTION, previous=prior))
        s.reject("approve", cmd.APPROVE, "check the current attempt", ID=prior)
        s.events[-1]["submitted"] = prior
        s.approve()
        s.view("corrected", "show", "ready")
    return cases


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for var in ("repo", "host", "legacy", "model", "out"):
        p.add_argument("--" + var, type=Path, required=True)
    args = p.parse_args()
    for key, value in vars(args).items():
        setattr(args, key, value.resolve())
    args.expected = SUBJECT
    args.suite = "operator"
    assert not args.out.exists()
    for source in (args.repo, args.host, args.legacy):
        assert not args.out.is_relative_to(source)
    assert exact(args.repo, SUBJECT) == TREE and exact(args.legacy, LEGACY) == LEGACY_TREE
    assert sha(args.model) == MODEL
    started = now()
    scripts = {k: sha(HERE / k) for k in ("exercise.py", "commands.py", "meter.py")}
    with TemporaryDirectory() as tmp:
        w = Work(args, Path(tmp).resolve())
        cases = exercise(w, args.legacy)
        w.verify()
        assert exact(args.repo, SUBJECT) == TREE and exact(args.legacy, LEGACY) == LEGACY_TREE
        assert sha(args.model) == MODEL
        assert scripts == {k: sha(HERE / k) for k in scripts}
        payload = {
            "started": started,
            "finished": now(),
            "subject": SUBJECT,
            "host": HOST,
            "legacy": LEGACY,
            "legacy_tree": LEGACY_TREE,
            "model": MODEL,
            "labels": w.labels,
            "changes": w.changes,
            "events": w.events,
            "scripts": scripts,
            "cases": cases,
        }
        w.runner.dump(args.out, payload)
    print("Completed seven isolated stores. The evidence file is outside the stores.")


if __name__ == "__main__":
    os.umask(0o077)
    main()
