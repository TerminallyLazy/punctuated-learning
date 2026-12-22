"""Behavioral tests. No model, Git checkout, credentials or external commands needed."""
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from datetime import UTC, datetime, timedelta
import multiprocessing
import os
from pathlib import Path
import sqlite3
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from punctuated import learning
from punctuated.contracts import Blocked, decode, encode, fingerprint
from punctuated.journal import Transaction
from punctuated.mcp import call
from punctuated.pilot import Pilot
from punctuated.worker import Worker


def card(i, signal="fragile"):
    return dict(id=f"case{i}", summary=f"Handle a {signal} item", signals=["queue", signal])


def interrupt_release(directory, clock, candidate, review_id):
    """Crash an isolated writer between its last INSERT and its COMMIT."""
    append = Transaction.add

    def interrupted(tx, kind, **data):
        record = append(tx, kind, **data)
        if kind == "release":
            os._exit(71)
        return record

    with patch.object(Transaction, "add", interrupted):
        Pilot(directory, clock=lambda: clock).approve(candidate, review_id, by="interrupted")


class SystemTest(unittest.TestCase):
    def setUp(self):
        td = TemporaryDirectory()
        self.addCleanup(td.cleanup)
        self.base = Path(td.name)
        self.dep = self.base / "policy-data.txt"
        self.dep.write_text("version A")
        self.cfg = dict(name="orders", description="Choose the right handler.",
                        actions={"old": "Default handler", "new": "Special handler"}, default="old",
                        require_antt=False, watch=[self.dep.name], concepts={"fragile": ["glass", "delicate"]})
        self.t = datetime(2026, 1, 2, tzinfo=UTC)
        self.pilot = self.make("state")

    def make(self, name, **kwargs):
        return Pilot.init(self.base / name, dict(self.cfg, **kwargs),
                          folder=self.base, clock=lambda: self.t)

    def record(self, i, old=False, *, correct=None, votes=None, pilot=None):
        self.t += timedelta(seconds=1)
        p = pilot or self.pilot
        task = card(i, "solid" if old else "fragile")
        prediction = p.predict(task, votes)
        outcome = old if correct is None else correct
        p.feedback(task["id"], {"old": outcome, "new": not outcome}, subject=f"subject{i}",
                   verifier="inspection", why="Compared with the labeled control.")
        return prediction

    def prepare(self, pilot=None):
        p = pilot or self.pilot
        for i in range(4):
            self.record(i, i == 0, pilot=p)
        return p.freeze()["candidate"]

    def evaluate(self, *, failure=False, pilot=None):
        p = pilot or self.pilot
        candidate = self.prepare(p)
        self.record(4, True, pilot=p)
        self.record(5, pilot=p)
        self.record(6, pilot=p)
        if failure:
            self.record(7, correct=True, pilot=p)
        return p.review(candidate)

    def release(self):
        r = self.evaluate()
        return self.pilot.approve(r["candidate"], r["review_id"], by="owner")

    def test_threshold_does_not_overwrite_the_active_policy(self):
        p = self.pilot
        for i in range(3):
            self.record(i, i == 0)
            self.assertEqual(p.status()["phase"], "stasis")
        with self.assertRaises(Blocked):
            p.freeze()
        self.record(3)
        self.assertEqual(p.status()["phase"], "burst")
        frozen = p.freeze()
        self.assertEqual(frozen["selected"]["rule"], {"action": "new", "all": ["fragile"]})
        self.assertEqual(frozen["copy_training"]["losses"], ["case0"])
        self.assertEqual(p.status()["phase"], "shadow")
        self.assertEqual(p.recommend(card(4))["action"], "old")
        with self.assertRaises(Blocked):
            p.freeze()
        with self.assertRaises(Blocked):
            p.predict(card(4), {"builder": "new"})

    def check_hold(self, pilot):
        """Every live read must agree with a held status, even after reopening."""
        self.assertEqual(pilot.status()["phase"], "withheld")
        self.assertEqual(call(pilot, "status", {})["phase"], "withheld")
        size = len(pilot.timeline())
        task = card(99)
        with self.assertRaises(Blocked):
            pilot.recommend(task)
        with self.assertRaises(Blocked):
            pilot.predict(task)
        with self.assertRaises(Blocked):
            call(pilot, "recommend", dict(summary=task["summary"], signals=task["signals"]))
        with self.assertRaises(Blocked):
            pilot.recall("fragile")
        ran = []
        worker = Worker(pilot, {"old": ran.append, "new": ran.append})
        self.assertEqual(worker.run(task, "test"), dict(status="withheld", dispatched=False,
                                                       calls=0, output=None))
        self.assertFalse(ran)
        self.assertEqual(len(pilot.timeline()), size)

    def test_withdrawal_during_shadow_blocks_dispatch_until_explicit_dismissal(self):
        for name in ("case1", "case6"):
            with self.subTest(withdrawn=name):
                original = self.make("pilot-" + name)
                r = self.evaluate(pilot=original)
                original.withdraw(name, by="owner")
                p = Pilot(original.store.root, clock=lambda: self.t)
                self.check_hold(p)
                self.assertEqual(p.status()["candidate"], r["candidate"])
                self.assertNotIn("candidate", call(p, "status", {}))
                self.assertEqual(p.inspect("case0", history=True)["use"], "history_only")
                with self.assertRaises(Blocked):
                    p.approve(r["candidate"], r["review_id"], by="owner")
                with self.assertRaises(Blocked):
                    p.dismiss("other-candidate", by="owner")
                self.check_hold(p)
                p.dismiss(r["candidate"], by="owner")
                self.assertEqual(p.status()["phase"], "stasis")
                self.assertEqual(p.recommend(card(100))["version"], r["parent"])
                with self.assertRaises(Blocked):
                    p.approve(r["candidate"], r["review_id"], by="owner")

    def test_pending_evidence_due_at_deadline_withholds_parent(self):
        r = self.evaluate()
        self.t = datetime.fromisoformat(r["due"])
        self.check_hold(self.pilot)
        self.pilot.stop("review due", by="owner")
        with self.assertRaises(Blocked):
            self.pilot.dismiss(r["candidate"], by="owner")
        self.check_hold(self.pilot)
        self.pilot.reset(by="owner")
        self.assertEqual(self.pilot.status()["training"], 0)

    def test_withdrawal_during_dispatch_suppresses_the_return_value(self):
        self.evaluate()

        def revoke(value):
            self.pilot.withdraw("case4", by="owner")
            return value

        outcome = Worker(self.pilot, {"old": revoke}).run(card(9), "do not return")
        self.assertEqual(outcome["status"], "suppressed")
        self.assertIsNone(outcome["output"])
        self.assertEqual(outcome["calls"], 1)
        self.check_hold(self.pilot)

    def test_missing_current_measurement_holds_reads_until_withdrawal(self):
        self.record(0)
        proof = self.pilot.inspect("case0")["proof"]
        with closing(sqlite3.connect(self.pilot.store.path)) as db, db:
            db.execute("DELETE FROM artifacts WHERE digest=?", (proof,))
        self.check_hold(self.pilot)
        self.pilot.withdraw("case0", by="owner")
        self.assertEqual(self.pilot.status()["phase"], "stasis")

    def test_empty_journal_never_dispatches_or_accepts_operator_writes(self):
        p = self.pilot
        with closing(sqlite3.connect(p.store.path)) as db, db:
            db.execute("DELETE FROM events")
        self.assertEqual(Worker(p, {"old": str}).run(card(1), "private")["calls"], 0)
        for action in (p.status, p.prune, lambda: p.stop("failed initialization", by="owner")):
            with self.assertRaisesRegex(Blocked, "initialization"):
                action()
        with closing(sqlite3.connect(p.store.path)) as db:
            self.assertEqual(db.execute("SELECT COUNT(*) FROM events").fetchone()[0], 0)

    def test_no_teaching_on_one_miss_or_without_an_affordable_boundary(self):
        for i in range(3):
            self.record(i)
        with self.assertRaisesRegex(Blocked, "boundary"):
            self.pilot.freeze()
        for i in range(3, 9):
            self.record(i, old=True)
        self.assertEqual(self.pilot.status()["phase"], "stasis")

    def test_release_restart_and_atomic_rollback(self):
        release = self.release()
        peer = Pilot(self.base / "state", clock=lambda: self.t)
        self.assertEqual(peer.recommend(card(7))["action"], "new")
        self.assertEqual(peer.recommend(card(8, "solid"))["action"], "old")
        with self.assertRaises(Blocked):
            peer.rollback(release["parent"], by="owner")
        peer.rollback(release["version"], by="owner")
        self.assertEqual(self.pilot.recommend(card(9))["action"], "old")
        self.assertEqual(peer.status()["active"], release["parent"])

    def test_loss_blocks_a_release_even_with_gains(self):
        r = self.evaluate(failure=True)
        self.assertEqual(r["comparison"]["candidate"]["losses"], ["case7"])
        self.assertFalse(r["eligible"])
        with self.assertRaises(Blocked):
            self.pilot.approve(r["candidate"], r["review_id"], by="owner")
        self.pilot.dismiss(r["candidate"], by="owner")
        self.assertEqual(self.pilot.status()["active"], r["parent"])

    def test_no_approval_without_real_proof(self):
        p = self.make("strict", require_antt=True)
        frozen = self.prepare(p)
        for i in (4, 5, 6):
            self.record(i, i == 4, pilot=p)
        with patch("punctuated.verification.shutil.which", return_value=None):
            with self.assertRaisesRegex(Blocked, "antt"):
                p.review(frozen)
            preview = p.review(frozen, certify=False)
            with self.assertRaises(Blocked):
                p.approve(frozen, preview["review_id"], by="owner")
        self.assertEqual(p.status()["phase"], "shadow")

    def test_case_is_bound_before_feedback(self):
        with self.assertRaises(Blocked):
            self.pilot.feedback("x", {}, subject="s", verifier="v")
        self.record(0)
        with self.assertRaises(Blocked):
            self.record(0)
        self.pilot.predict(card(1))
        for verdict in ({"old": 0, "new": True}, {"old": False}, {"old": False, "new": None}):
            with self.assertRaises(Blocked):
                self.pilot.feedback("case1", verdict, subject="s", verifier="v")
        with self.assertRaisesRegex(Blocked, "already counted"):
            self.pilot.feedback("case1", {"old": False, "new": True}, subject="subject0", verifier="v")

    def test_release_binds_the_complete_review(self):
        r = self.evaluate()
        self.record(7)
        with self.assertRaisesRegex(Blocked, "Review or certification changed"):
            self.pilot.approve(r["candidate"], r["review_id"], by="owner")
        with self.assertRaises(Blocked):
            self.pilot.approve("0" * 64, r["review_id"], by="owner")
        self.assertEqual(self.pilot.recommend(card(8))["action"], "old")

    def test_two_approvals_cannot_both_win(self):
        r = self.evaluate()

        def decide(i):
            try:
                self.pilot.approve(r["candidate"], r["review_id"], by=f"operator{i}")
                return "won"
            except Blocked:
                return "rejected"

        with ThreadPoolExecutor(max_workers=2) as pool:
            self.assertCountEqual(pool.map(decide, (1, 2)), ["won", "rejected"])

    def test_crash_before_commit_never_exposes_a_partial_release(self):
        r = self.evaluate()
        root = self.pilot.store.root
        before = self.pilot.timeline()
        writer = multiprocessing.get_context("spawn").Process(
            target=interrupt_release, args=(root, self.t, r["candidate"], r["review_id"]))
        writer.start()
        try:
            writer.join(20)
            self.assertEqual(writer.exitcode, 71)
        finally:
            if writer.is_alive():
                writer.kill()
                writer.join()
            writer.close()
        reopened = Pilot(root, clock=lambda: self.t)
        self.assertEqual(reopened.timeline(), before)
        self.assertEqual(reopened.status()["phase"], "shadow")
        self.assertEqual(reopened.recommend(card(8))["version"], r["parent"])
        self.assertEqual(reopened.review(r["candidate"])["review_id"], r["review_id"])
        reopened.approve(r["candidate"], r["review_id"], by="owner")
        self.assertEqual(reopened.recommend(card(8))["version"], r["candidate"])
        self.assertEqual(sum(e["kind"] == "release" for e in reopened.timeline()), 1)

    def test_peer_must_have_a_verified_example(self):
        p = self.make("team", require_peer=True)
        for i in range(4):
            self.record(i, i == 0, pilot=p)
        cards = p.classroom()
        self.assertFalse(any("outcomes" in c for c in cards["tasks"]))
        answer = dict(choice="old", input=1, output=1, elapsed_ms=2)
        session = dict(cards=fingerprint(cards), source="independent-checks", answers={
            r["id"]: {k: dict(answer) for k in ("builder", "challenger", "solo", "retry")}
            for r in cards["tasks"]})
        with self.assertRaises(Blocked):
            p.freeze()
        with self.assertRaises(Blocked):
            p.freeze(session)
        session["answers"]["case1"]["challenger"]["choice"] = "new"
        with self.assertRaises(Blocked):
            p.freeze(dict(session, cards="0" * 64))
        frozen = p.freeze(session)
        self.assertEqual(frozen["selected"]["taught_by"], ["challenger"])
        self.assertIsNone(frozen["solo"])
        cutoff = self.t.isoformat()
        self.assertIsNone(p.inspect("case1")["contributors"])
        for i in range(4, 7):
            self.record(i, i == 4, pilot=p)
        review = p.review(frozen["candidate"])
        p.approve(frozen["candidate"], review["review_id"], by="owner")
        recalled = p.recall("glass", budget=6000)["items"]
        example = next(r for r in recalled if r["id"] == "case1")
        self.assertEqual(example["contributors"]["choices"]["challenger"], "new")
        self.assertEqual(example["contributors"]["choices"]["builder"], "old")
        self.assertEqual(example["contributors"]["source"], "independent-checks")
        self.assertEqual(example["subject"], "subject1")
        self.assertEqual(example["worked"], ["new"])
        self.assertEqual(example["failed"], ["old"])
        self.assertNotIn("contributors", next(r for r in recalled if r["id"] == "case5"))
        before = p.recall("glass", budget=6000, before=cutoff)["items"]
        self.assertEqual(len(before), 3)
        self.assertTrue(all("contributors" not in item for item in before))

    def test_clean_new_batch_cannot_erase_old_successes(self):
        release = self.release()
        p = self.pilot

        def observe(n, signal, expected):
            self.t += timedelta(seconds=1)
            task = dict(id=f"next{n}", summary="Another queue", signals=[signal])
            p.predict(task)
            p.feedback(task["id"], {"old": expected == "old", "new": expected == "new"},
                       subject=f"next-subject{n}", verifier="inspection")

        observe(0, "other", "old")
        for i in (1, 2, 3):
            observe(i, "queue", "new")
        new = p.freeze()
        self.assertEqual(new["selected"]["rule"]["all"], ["queue"])
        observe(4, "other", "old")
        for i in (5, 6):
            observe(i, "queue", "new")
        review = p.review(new["candidate"])
        self.assertEqual(review["comparison"]["candidate"]["correct"], 3)
        self.assertEqual(review["prior"]["total"], 7)
        self.assertEqual(review["prior"]["losses"], ["case0", "case4"])
        self.assertFalse(review["eligible"])
        with self.assertRaises(Blocked):
            p.approve(new["candidate"], review["review_id"], by="owner")
        self.assertEqual(p.status()["active"], release["version"])
        self.assertEqual(p.recommend(card(0, "solid"))["action"], "old")

    def test_database_loss_during_and_before_dispatch(self):
        p = self.pilot
        original = p.recommend
        with patch.object(p, "recommend", side_effect=[
                original(card(2)), original(card(2)), sqlite3.OperationalError("locked")]):
            reply = Worker(p, {"old": str}).run(card(2), "private")
            self.assertEqual((reply["status"], reply["calls"], reply["output"]), ("suppressed", 1, None))
        p.store.path.chmod(0o644)
        self.assertEqual(Worker(p, {"old": str}).run(card(2), "private")["status"], "withheld")
        p.store.path.chmod(0o600)
        moved = p.store.path.rename(self.base / "moved.sqlite3")
        p.store.path.symlink_to(moved)
        self.assertEqual(Worker(p, {"old": str}).run(card(2), "private")["calls"], 0)

    def test_successes_from_previous_policy_cannot_count_as_new_wins(self):
        self.release()
        p = self.pilot
        for n, signal in enumerate(["fragile", "frozen", "frozen", "frozen", "fragile", "frozen"]):
            if n == 4:
                proposed = p.freeze()
            t = card(10 + n, signal)
            p.predict(t)
            p.feedback(t["id"], {"old": False, "new": True}, subject=f"fresh{n}", verifier="v")
        trial = p.review(proposed["candidate"])
        self.assertEqual(len(trial["comparison"]["candidate"]["wins"]), 1)
        self.assertFalse(trial["eligible"])
        self.assertEqual(trial["prior"]["preserved"], [f"case{i}" for i in range(7)])

    def test_stop_survives_restart_and_new_epoch_requires_new_data(self):
        self.release()
        self.pilot.stop("dependency under investigation", by="owner")
        reopened = Pilot(self.base / "state", clock=lambda: self.t)
        self.assertEqual(reopened.status()["phase"], "withheld")
        reopened.reset(by="owner")
        self.assertEqual(reopened.status()["training"], 0)
        self.assertEqual(reopened.recommend(card(8))["action"], "old")
        with self.assertRaises(Blocked):
            reopened.inspect("case1")
        self.assertEqual(reopened.inspect("case1", history=True)["use"], "history_only")

    def test_dependency_change_blocks_advice_but_preserves_history(self):
        self.release()
        self.dep.write_text("version B")
        self.assertEqual(self.pilot.status()["phase"], "withheld")
        with self.assertRaises(Blocked):
            self.pilot.recommend(card(9))
        self.assertEqual(self.pilot.recall("glass", before=self.t.isoformat())["use"], "history_only")
        self.dep.write_text("version A")
        self.assertEqual(self.pilot.status()["phase"], "withheld")
        self.pilot.stop("remeasure restored code", by="owner")
        self.pilot.reset(by="owner")
        self.assertEqual(self.pilot.recommend(card(9))["action"], "old")
        self.dep.unlink()
        with self.assertRaises(Blocked):
            self.pilot.predict(card(10))

    def test_ignored_caches_are_skipped_but_source_links_block_delivery(self):
        folder = self.base / "external"
        folder.mkdir()
        (folder / "schema").write_text("one")
        p = self.make("data", watch=["external"])
        (folder / ".git").mkdir()
        (folder / ".git" / "changed").write_text("ignore me")
        self.assertEqual(p.status()["phase"], "stasis")
        (folder / "alias").symlink_to(self.base, target_is_directory=True)
        self.assertEqual(p.status()["phase"], "withheld")

    def test_changed_evidence_and_corrupt_log_are_rejected(self):
        self.release()
        proof = self.pilot.inspect("case2")["proof"]
        with closing(sqlite3.connect(self.pilot.store.path)) as db, db:
            db.execute("UPDATE artifacts SET content=? WHERE digest=?", (b"{}\n", proof))
        self.assertEqual(self.pilot.status()["phase"], "withheld")
        with closing(sqlite3.connect(self.pilot.store.path)) as db, db:
            db.execute("DELETE FROM events WHERE seq=2")
        with self.assertRaises(Blocked):
            self.pilot.recommend(card(12))

    def test_watched_revision_change_during_dispatch_suppresses(self):
        def change(value):
            self.dep.write_text("changed")
            return value

        worker = Worker(self.pilot, {"old": change})
        reply = worker.run(card(1), "do not release")
        self.assertEqual((reply["status"], reply["calls"], reply["output"]), ("suppressed", 1, None))
        self.assertEqual(worker.run(card(1), "x")["calls"], 0)

    def test_as_of_time_semantic_alias_and_complete_records(self):
        self.record(0)
        cut = self.t.isoformat()
        self.record(1)
        packet = self.pilot.recall("glass", before=cut)
        self.assertEqual([item["id"] for item in packet["items"]], ["case0"])
        required = len(encode(packet))
        self.assertEqual(self.pilot.recall("glass", before=cut, budget=required), packet)
        self.assertEqual(self.pilot.recall("glass", before=cut, budget=required - 1)["items"], [])
        self.assertEqual(self.pilot.recall("not-relevant")["items"], [])
        with self.assertRaises(Blocked):
            self.pilot.recall("glass", before="2030-01-01T00:00:00+00:00")

    def test_review_and_expiry_never_extend_on_read(self):
        self.release()
        first = self.pilot.inspect("case0")
        self.t = datetime.fromisoformat(first["due"])
        self.assertEqual(self.pilot.status()["phase"], "withheld")
        self.assertEqual(self.pilot.inspect("case0", history=True)["due"], first["due"])
        self.t = datetime.fromisoformat(first["expires"])
        with self.assertRaises(Blocked):
            self.pilot.inspect("case0", history=True)
        self.assertGreater(self.pilot.prune()["artifacts"], 0)
        self.assertEqual(self.pilot.prune()["artifacts"], 0)

    def test_withdrawing_a_trial_blocks_dependent_advice(self):
        self.release()
        self.pilot.withdraw("case5", by="owner")
        self.assertEqual(self.pilot.status()["phase"], "withheld")
        with self.assertRaises(Blocked):
            self.pilot.inspect("case5", history=True)

    def test_mcp_is_read_only(self):
        self.assertEqual(call(self.pilot, "status", {})["phase"], "stasis")
        with self.assertRaises(Blocked):
            call(self.pilot, "approve", {})
        with self.assertRaises(Blocked):
            call(self.pilot, "recommend", dict(id="override", summary="test", signals=["foo"]))

    def test_conflicting_rules_abstain_and_duplicate_fields_fail(self):
        rules = [{"all": ["fragile"], "action": "old"}, {"all": ["queue"], "action": "new"}]
        self.assertIsNone(learning.choose(self.cfg, rules, card(4)))
        with self.assertRaises(Blocked):
            decode(b'{"a":1,"a":2}')
        with self.assertRaises(Blocked):
            self.pilot.predict(card(1), votes={"builder": "arbitrary command"})
