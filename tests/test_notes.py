"""The first observation needs no repository, task menu, test labels or model."""
from datetime import UTC, datetime, timedelta
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

from punctuated.contracts import Blocked, encode
from punctuated.mcp import call
from punctuated.pilot import Pilot

ROOT = Path(__file__).resolve().parents[1]
GOAL = dict(name="intake", description="Which intake should handle it?", default="simple",
            actions={"simple": "Read one record", "batch": "Read a batch"}, require_antt=False)
REQUEST = dict(id="first", summary="Read the next record.", signals=["small"])


class Notes(unittest.TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.state = Path(folder.name) / "private"
        self.time = datetime(2026, 9, 1, tzinfo=UTC)
        self.p = Pilot.init(self.state, clock=lambda: self.time)

    def test_start_with_an_arbitrary_memo(self):
        self.assertEqual(self.p.status()["phase"], "observing")
        first = self.p.note("Tried changing the shift handoff.\nTwo tasks were missed.",
                            source="night", tags=["handoff"], outcome="failed",
                            why="The whiteboard was out of sight.")
        self.assertEqual(datetime.fromisoformat(first["expires"]), self.time + timedelta(days=7))
        packet = self.p.recall("whiteboard")
        self.assertEqual(packet["use"], "unverified_history")
        self.assertEqual(packet["items"][0], {k: v for k, v in self.p.inspect(first["id"]).items()
                                             if k != "use"})
        self.assertEqual(packet["items"][0]["reported"], "failed")
        self.assertEqual(self.p.recall("whiteboard", budget=len(encode(packet)) - 1)["items"], [])
        self.assertEqual(self.p.status()["notes"], 1)
        self.assertEqual(call(self.p, "recall", {"query": "night"}), packet)
        for operation in (lambda: self.p.predict(REQUEST), self.p.freeze, self.p.classroom,
                          lambda: self.p.recommend(REQUEST), lambda: call(self.p, "note", {})):
            with self.assertRaises(Blocked):
                operation()

    def test_distinct_reports_and_success_prompt_an_investigation_only(self):
        def failed(text, source="night"):
            return self.p.note(text, source=source, tags=["handoff"], outcome="failed")
        failed("Missed the north queue")
        failed("MISSED THE NORTH QUEUE", source="duplicate")
        self.assertEqual(self.p.questions()["items"], [])
        other = failed("Forgot to include pending replies")
        good = self.p.note("Printed list helped", outcome="worked", tags=["Handoff"])
        q = self.p.questions()
        self.assertEqual(q["use"], "investigation_only")
        self.assertEqual(len(q["items"][0]["failures"]), 2)
        self.assertEqual(q["items"][0]["successes"], [good["id"]])
        self.p.withdraw(other["id"], by="operator")
        self.assertEqual(self.p.questions()["items"], [])
        with self.assertRaises(Blocked):
            self.p.inspect(other["id"], history=True)

    def test_notes_cannot_supply_an_outcome_or_move_the_trigger(self):
        for i in range(5):
            self.p.note(f"Queue item {i} failed.", outcome="failed", tags=["queue"])
        self.assertTrue(self.p.questions()["items"])
        status = self.p.configure(GOAL)
        self.assertEqual((status["phase"], status["training"], status["opportunities"]), ("stasis", 0, []))
        self.assertEqual(self.p.questions()["items"], [])
        self.assertEqual(self.p.recall("queue")["items"], [])
        self.assertTrue(self.p.recall("queue", notes=True)["items"])
        self.assertEqual(self.p.predict(REQUEST)["action"], "simple")
        note = self.p.note("Batch looked faster", outcome="worked")
        with self.assertRaises(Blocked):
            self.p.feedback(note["id"], {"simple": False, "batch": True},
                            subject="x", verifier="person")
        with self.assertRaises(Blocked):
            self.p.configure(GOAL)
        self.p.feedback("first", {"simple": True, "batch": False}, subject="x", verifier="person")
        self.assertEqual(self.p.status()["training"], 1)
        self.assertEqual(self.p.recall("record")["use"], "observations_only")

    def test_expiry_withdrawal_and_before(self):
        x = self.p.note("Green signal", keep_days=1)
        at = self.time.isoformat()
        self.time += timedelta(hours=1)
        self.p.note("Later signal", keep_days=2)
        self.assertEqual([r["id"] for r in self.p.recall("signal", before=at)["items"]], [x["id"]])
        with self.assertRaises(Blocked):
            self.p.note("Green signal", keep_days=12)
        self.time += timedelta(days=1)
        self.assertEqual(self.p.recall("signal", before=at)["items"], [])
        self.assertEqual(self.p.status()["notes"], 1)
        self.assertEqual(self.p.prune()["artifacts"], 1)
        self.assertEqual(self.p.prune()["artifacts"], 0)
        self.p.stop("pause", by="owner")
        with self.assertRaises(Blocked):
            self.p.note("Should not be written")
        with self.assertRaises(Blocked):
            self.p.recall("signal")

    def test_no_invalid_content_or_hidden_context(self):
        for body in ("", "\n ", "x" * 1001, "\0", False):
            with self.assertRaises(Blocked):
                self.p.note(body)
        for params in (dict(outcome="trusted"), dict(keep_days=0), dict(keep_days=True),
                       dict(keep_days=366), dict(source="/tmp/name"), dict(tags="field")):
            with self.assertRaises(Blocked):
                self.p.note("sample", **params)
        for args in (dict(notes="true"), dict(before=""), dict(budget=False)):
            with self.assertRaises(Blocked):
                self.p.recall("sample", **args)
        self.assertEqual(self.p.status()["notes"], 0)

    def test_cli_stdin_without_git_or_cwd(self):
        location = self.state.parent / "from-pipe"
        def cli(*args, text=None):
            return json.loads(subprocess.run(
                [sys.executable, "-IB", "-c",
                 f"import sys;sys.path.insert(0,{str(ROOT)!r});from punctuated.cli import main;"
                 "raise SystemExit(main())", "--state", str(location), *args],
                input=text, capture_output=True, check=True, text=True, cwd=location.parent,
                env={"PATH": "", "LC_ALL": "C.UTF-8"}).stdout)
        self.assertEqual(cli("init")["phase"], "observing")
        note = cli("note", "-", "--source", "scanner", "--tag", "feed",
                   text="Étiquette absente\nsur le colis\n")
        self.assertEqual(cli("recall", "étiquette")["items"][0]["id"], note["id"])
        goal = self.state.parent / "goal.json"
        goal.write_bytes(encode(GOAL))
        self.assertEqual(cli("configure", str(goal))["training"], 0)
        self.assertEqual(cli("recall", "étiquette", "--notes")["items"][0]["id"], note["id"])
