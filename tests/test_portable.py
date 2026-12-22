"""Check the release ZIP and its behavior from an arbitrary folder with an empty PATH."""
import json
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from zipfile import ZipFile

from punctuated.pilot import Pilot

ROOT = Path(__file__).resolve().parents[1]
APP = ROOT / "downloads/punctuated.zip"


class Portable(unittest.TestCase):
    def test_current_sources_and_case_records(self):
        subprocess.run([sys.executable, "-IB", "tools/portable.py", "--check"],
                       cwd=ROOT, check=True, capture_output=True)
        with ZipFile(APP) as archive:
            self.assertIsNone(archive.testzip())
            self.assertEqual(len(archive.namelist()), len(set(archive.namelist())))
            for module in list((ROOT / "punctuated").glob("*.py")) + list(
                    (ROOT / "punctuated/samples").glob("*.json")):
                self.assertEqual(archive.read(module.relative_to(ROOT).as_posix()), module.read_bytes())

    def test_run_without_checkout_or_installed_dependencies(self):
        with TemporaryDirectory() as tmp:
            work = Path(tmp)
            app = shutil.copyfile(APP, work / "punctuated.zip")

            def run(*args):
                return subprocess.run([sys.executable, "-ISB", *map(str, args)], cwd=work, check=True,
                                      capture_output=True, text=True, env={"PATH": "", "LC_ALL": "C.UTF-8"})

            trace = json.loads(run(app, "demo", "--json").stdout)
            self.assertEqual([x["name"] for x in trace], ["tree_ring", "antt"])
            self.assertTrue(all(x["rollback"] for x in trace))
            live = json.loads(run(app, "live", "--json").stdout)
            self.assertEqual(live["training_successes"], [True, False, False, False])
            self.assertEqual(live["teaching_rounds"], 1)
            self.assertEqual(live["teachers"], ["challenger"])
            self.assertEqual(live["comparison"]["candidate"]["correct"], 3)
            self.assertEqual(live["after"], ["Nevada, US", "9"])
            self.assertTrue(live["shadow_kept_parent"] and live["rollback"])
            self.assertFalse(live["drift"]["dispatched"])
            self.assertEqual(live["after_rollback"], "withheld")
            with self.assertRaises(subprocess.CalledProcessError):
                run(app, "--state", work / "external", "live")
            self.assertEqual(list(work.iterdir()), [app])
            state = work / "private"
            run(app, "--state", state, "init")
            run(app, "--state", state, "note", "Tried a second desk", "--tag", "queue")
            pilot = Pilot(state)
            self.assertEqual(pilot.status()["phase"], "observing")
            self.assertEqual(pilot.recall("queue")["items"][0]["text"], "Tried a second desk")
            with ZipFile(app) as archive:
                archive.extractall(work)
            output = run("examples/without_git.py").stdout
            self.assertIn("After restart csv ['Nevada, US', '9']", output)
            run(app, "--state", state, "configure", "examples/coding/pilot.json")
            self.assertEqual(pilot.status()["training"], 0)
            self.assertEqual(run(app, "--state", state, "status").returncode, 0)
            entry = json.loads(run(app, "--state", state, "recommend", "examples/coding/task.json").stdout)
            self.assertEqual(entry["action"], "parse")
            (work / "examples/coding/checks.json").write_text("{}")
            self.assertEqual(json.loads(run(app, "--state", state, "status").stdout)["phase"], "withheld")
