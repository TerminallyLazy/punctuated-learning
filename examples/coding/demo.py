"""Run the full coding workflow on a disposable JSON reader. No checkout of a target is needed."""
from __future__ import annotations

import argparse
from contextlib import nullcontext
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
if __name__ == "__main__":
    sys.path.insert(0, str(HERE.parent.parent))
from examples.coding.junit import evaluate
from punctuated.contracts import file_hash, read_json, require, sha
from punctuated.loop import LearningLoop
from punctuated.pilot import Pilot

# Only these source literals reach the test process. A task, note or model cannot supply code.
BASE = 'b"".join(parts)'
CHANGES = [
    ("c01", "Normalize spaces in an object.", "spacing",
     'b"".join(parts).replace(b", ", b",")'),
    ("c02", "Flush the input after the first chunk.", "chunks",
     'parts[0]'),
    ("c03", "Change how the last piece of a stream is buffered.", "chunks",
     'b"".join(parts[:-1] if len(parts) > 1 else parts)'),
    ("c04", "Pair up fragments as they arrive.", "chunks",
     'b"".join(parts[::2])'),
    ("c05", "Add a separator when concatenating fragments.", "chunks",
     'b" ".join(parts)'),
    ("c06", "Adjust spacing before commas in a document.", "spacing",
     'b"".join(parts).replace(b", ", b" ,")'),
    ("c07", "Ignore tiny pieces when reassembling input.", "chunks",
     'b"".join(p for p in parts if len(p) > 2)'),
    ("c08", "Use a narrower character set when decoding the body.", "charset",
     'b"".join(parts).decode("ascii", "ignore").encode("ascii")'),
]
TESTS = r'''
import json
import pytest
from readers import CASES


@pytest.fixture(params=sorted(CASES))
def read(request):
    def get(parts):
        try:
            return json.loads(CASES[request.param](parts).decode("utf8"))
        except (ValueError, UnicodeError):
            return None
    return get


def test_whole(read):
    assert read([b'{"msg":"Dublin, IE"}']) == {"msg": "Dublin, IE"}


def test_chunks(read):
    assert read([b'{"msg":"', b'te', b'st"}']) == {"msg": "test"}


def test_unicode(read):
    assert read(['{"msg":"Málaga"}'.encode()]) == {"msg": "Málaga"}
'''


def measure(pilot, work, batch, python, receipts):
    """Seal all predictions, then run two clean, two changed and two restored suites."""
    work.mkdir()
    tests = work / "test_import.py"
    tests.write_bytes((work.parent / "test_contract.py").read_bytes())
    (work / "pytest.ini").write_text("[pytest]\n")
    mapping = read_json(HERE / "checks.json")
    for key, summary, signal, _ in batch:
        pilot.predict(dict(id=key, summary=summary, signals=["reader", signal]))
    reports = {}
    for stage in ("base", "changed", "restored"):
        bodies = {k: expr if stage == "changed" else BASE for k, _, _, expr in batch}
        source = "CASES = {\n" + "".join(f"{k!r}: lambda parts: {expr},\n" for k, expr in bodies.items())
        path = work / "readers.py"
        path.write_text(source + "}\n")
        reports[stage] = []
        for repeat in range(2):
            report = work / f"{stage}-{repeat}.xml"
            result = subprocess.run(
                [python, "-IB", "-m", "pytest", "--noconftest", "--rootdir=.", "-c", "pytest.ini",
                 "-q", "-p", "no:cacheprovider", "--junitxml", report, tests.name],
                cwd=work, capture_output=True, text=True, timeout=45,
                env=dict(os.environ, PYTEST_DISABLE_PLUGIN_AUTOLOAD="1", PYTEST_ADDOPTS="",
                         PYTEST_PLUGINS="", PYTHONPATH=""))
            require(result.returncode == int(stage == "changed") and report.is_file(),
                    "Unexpected test run. Install pytest in the runner environment. " +
                    result.stderr[-240:] + result.stdout[-240:])
            reports[stage].append(report)
    outcomes = {}
    for key, _, _, expr in batch:
        ids = {action: f"{test}[{key}]" for action, test in mapping.items()}
        detected, checks = evaluate(ids, **reports)
        require(sum(detected.values()) == 1, "Expected one repeatable regression per fixture")
        subject = sha(expr.encode())
        pilot.feedback(key, detected, subject=subject, verifier="pytest-junit",
                       why="The detector failed twice on this change and passed all four control runs.",
                       evidence=dict(runs=checks, expression=subject, tests=file_hash(tests)))
        receipts[key] = dict(subject=subject, test_contract=file_hash(tests),
                             runs={stage: [row["failed"] for row in rows] for stage, rows in checks.items()})
        outcomes[key] = next(k for k, caught in detected.items() if caught)
    return outcomes


def run(*, runner=sys.executable, cold=False, teacher=None):
    with TemporaryDirectory(prefix="punctuated-coding-") as folder:
        root = Path(folder)
        contract = root / "test_contract.py"
        contract.write_text(TESTS, encoding="utf-8")
        cfg = read_json(HERE / "pilot.json")
        cfg["watch"].extend(["pilot.json", "demo.py", str(contract)])
        cfg.update(require_antt=cold, require_peer=teacher is not None)
        pilot = Pilot.init(root / "pilot", cfg, folder=HERE)
        initial = pilot.status()["active"]
        receipts = {}
        measured = measure(pilot, root / "discovery", CHANGES[:4], runner, receipts)
        require(pilot.status()["phase"] == "burst", "Expected a repeatable miss")
        cards = pilot.classroom()
        session = None
        if teacher is None:
            plan = pilot.freeze()
        else:
            def teach(deck):
                nonlocal session
                require(cards == deck, "Changed teaching inputs")
                session = teacher.teach(deck)
                return session

            plan = LearningLoop(pilot, teach).advance()
            require(plan, "No viable team learning opportunity")
        measured.update(measure(pilot, root / "validation", CHANGES[4:], runner, receipts))
        require(pilot.status()["active"] == initial, "Shadow policy escaped")
        review = pilot.review(plan["candidate"])
        score = review["comparison"]["candidate"]
        require(review["eligible"] and score["missed"] == ["c08"], "Expected one outstanding mistake")
        # The rehearsal approves only its own disposable pilot, never an external state path.
        change = pilot.approve(plan["candidate"], review["review_id"], by="sandbox")
        reader = Pilot(root / "pilot")
        after = {}
        for key, summary, signal, _ in CHANGES[4:]:
            card = dict(id=key, summary=summary, signals=["reader", signal])
            after[key] = reader.recommend(card)["action"]
        require(sum(after[k] == measured[k] for k in after) == score["correct"], "Restart diverged")
        missed = reader.inspect("c08")
        contract.write_text(TESTS.replace("Málaga", "Zürich"), encoding="utf-8")
        require(reader.status()["phase"] == "withheld", "Contract change failed to stop the worker")
        require(reader.inspect("c08", history=True)["proof"] == missed["proof"], "Missing history")
        count = sum(len(tests) for case in receipts.values()
                    for stage in case["runs"].values() for tests in stage)
        require(count == 144, "Missing checks")
        comparison = {k: v for k, v in review["comparison"].items() if session or k != "solo"}
        return dict(rule=change["rule"], origin=plan["selected"]["origin"],
                    teachers=plan["selected"]["taught_by"], verified_by=change["verified_by"],
                    comparison=comparison, restarted=after, measured=measured,
                    reports=receipts, cards=cards, teaching=session, certificate=review.get("receipt"),
                    program=review["program"], instrument=file_hash(HERE / "demo.py"),
                    after_change="withheld", historical_evidence="retained", test_executions=count)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cold", action="store_true", help="Check the release with AnTT")
    parser.add_argument("--runner", type=Path, default=Path(sys.executable),
                        help="Trusted Python interpreter with pytest installed")
    parser.add_argument("--host", type=Path, help="Optional pinned a0lite checkout in a full installation")
    parser.add_argument("--gguf", type=Path, help="Optional local model for the builder and challenger")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    require(bool(args.host) == bool(args.gguf), "Provide both the host and the model")
    context = nullcontext()
    if args.host:
        from examples.a0lite_team import Team
        context = Team(args.host, args.gguf)
    with context as teacher:
        result = run(runner=args.runner.absolute(), cold=args.cold, teacher=teacher)
    if args.json:
        print(json.dumps(result, indent=2, sort_keys=True))
        return
    score = result["comparison"]["candidate"]
    print(f"Eight changes · {result['test_executions']} test executions · temporary pilot")
    print("Learned", result["rule"], "from", result["origin"], "· review", result["verified_by"])
    print(f"Correct first choices on later edits   {score['parent']}/4 -> {score['correct']}/4")
    for key, choice in result["restarted"].items():
        target = result["measured"][key]
        print(key, choice, "caught it" if choice == target else f"missed it · {target} caught it")
    print("Changed test contract · recommendation withheld · earlier evidence retained as history")


if __name__ == "__main__":
    main()
