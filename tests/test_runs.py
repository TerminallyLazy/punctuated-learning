"""Reproduction and invalidation checks for the public fixtures."""
import copy
import json
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

from examples.coding.junit import evaluate, parse
from punctuated.contracts import Blocked
from punctuated.demo import exercise, sample
from punctuated.verification import clean_report, prove, render


class Reproduction(unittest.TestCase):
    def test_rebuild_restarts_and_rollback(self):
        for name, scores in (("tree_ring", [(1, 3), (3, 5)]), ("antt", [(2, 4)])):
            data = sample(name)
            replay = exercise(data)
            self.assertEqual(data, replay)
            self.assertTrue(replay["rollback"])
            self.assertEqual([r["prior"]["total"] for r in replay["rounds"]],
                             [0, 7] if name == "tree_ring" else [0])
            for batch, (old, new) in zip(replay["rounds"], scores, strict=True):
                comp = batch["comparison"]
                self.assertEqual(comp["candidate"]["parent"], old)
                self.assertEqual(comp["candidate"]["correct"], new)
                self.assertEqual(comp["candidate"], comp["feedback"])
                self.assertEqual(comp["candidate"], comp["solo"])
                self.assertEqual(batch["prior"]["losses"], [])
                self.assertEqual(batch["prior"]["conflicts"], [])
                self.assertGreater(len(comp["copy"]["losses"]), 0)
                self.assertTrue(batch["selected"]["taught_by"])

    def test_inputs_bound_to_recorded_teaching(self):
        source = sample("tree_ring")
        source["rounds"][0]["train"][0]["task"]["summary"] = "A different task."
        with self.assertRaisesRegex(Blocked, "teaching inputs"):
            exercise(source)

    def test_changed_proof_scope(self):
        source = sample("antt")
        source["rounds"][0]["certificate"]["program"] = "0" * 64
        with self.assertRaisesRegex(Blocked, "another proposition"):
            exercise(source)

    def test_actual_tasks_and_results_match_samples(self):
        root = Path(__file__).resolve().parents[1]
        code = """import sys
sys.path.insert(0, 'examples')
from run_lab import measurements
from punctuated.demo import sample
for name in ('antt', 'tree_ring'):
    raw = measurements(name)
    saved = sample(name)
    assert raw['config'] == saved['config']
    for a,b in zip(raw['rounds'],saved['rounds'],strict=True):
        assert a['train'] == b['train'] and a['validation'] == b['validation']
"""
        subprocess.run([sys.executable, "-B", "-c", code], cwd=root, check=True)

    def test_unsound_reports_rejected(self):
        raw = dict(verdict="accepted", caught=[], stopped=None, holes=dict(declarations=0, goals=0),
                   declarations=[{"errors": []}], counters=dict(kernel_steps=90),
                   trust=dict(assumed=[], clean=True, native_extensions=[], on_trust=[], on_trust_elsewhere=0))
        self.assertEqual(clean_report(json.dumps(raw).encode()), {"kernel_steps": 90})
        for key, value in (("stopped", "limit"), ("caught", ["error"]),
                           ("holes", {"declarations": 1, "goals": 1}), ("trust", {"clean": False}),
                           ("verdict", "rejected:user"), ("declarations", [])):
            changed = copy.deepcopy(raw)
            changed[key] = value
            with self.assertRaises(Blocked):
                clean_report(json.dumps(changed).encode())

    @unittest.skipUnless(shutil.which("antt") and shutil.which("antt-core"), "Install AnTT for cold checks")
    def test_cold_kernel_and_a_real_refusal(self):
        data = sample("tree_ring")
        exercise(data, cold=True)
        first = data["rounds"][0]
        check = first["comparison"]["candidate"]
        overbroad = dict(first["rule"], all=["writer"])
        validation = [dict(r, id=r["task"]["id"]) for r in first["validation"]]
        proposition = render(data["config"], [], overbroad, validation,
                             check["wins"], check["preserved"])
        with self.assertRaisesRegex(Blocked, "exit 1"):
            prove(proposition)


class TestReports(unittest.TestCase):
    mapping = {"left": "test_mod#test_one", "right": "test_mod#test_two"}

    def xml(self, result=""):
        return ('<testsuite><testcase classname="test_mod" name="test_one"/>' +
                '<testcase classname="test_mod" name="test_two">' + result +
                '</testcase></testsuite>').encode()

    def test_repeats_and_control_cases(self):
        with TemporaryDirectory() as temp:
            files = [Path(temp) / str(i) for i in range(6)]
            for i, path in enumerate(files):
                path.write_bytes(self.xml("<failure/>" if i in (2, 3) else ""))
            args = self.mapping, files[:2], files[2:4], files[4:]
            result, logs = evaluate(*args)
            self.assertEqual(result, {"left": False, "right": True})
            self.assertEqual(len(logs), 3)
            with self.assertRaises(Blocked):
                evaluate(self.mapping, files[:2], files[2:4], files[:2])
            files[3].write_bytes(self.xml())
            with self.assertRaisesRegex(Blocked, "Flaky"):
                evaluate(*args)
            files[0].write_bytes(self.xml("<failure/>"))
            files[1].write_bytes(self.xml("<failure/>"))
            with self.assertRaisesRegex(Blocked, "control"):
                evaluate(*args)

    def test_invalid_results_are_not_labelled_as_regressions(self):
        for data in (self.xml("<error/>"), self.xml("<skipped/>"),
                     b"<!DOCTYPE suite>" + self.xml(), b"<testsuite/>"):
            with self.assertRaises(Blocked):
                parse(data, self.mapping)
