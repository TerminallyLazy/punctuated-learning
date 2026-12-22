"""Exercise a local policy in disposable journals and record the observed state transitions."""
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from punctuated.contracts import Blocked, fingerprint, require, sha  # noqa: E402
from punctuated.demo import sample  # noqa: E402
from punctuated.live import ACTIONS, CONFIG, TEST, TRAIN, card, classroom, test_row  # noqa: E402
from punctuated.loop import LearningLoop  # noqa: E402
from punctuated.pilot import Pilot  # noqa: E402
from punctuated.worker import Worker  # noqa: E402


def trace():
    """Collect state and dispatch from fresh reads. No measurements leave the sandbox."""
    return run_route("release") + run_route("dismiss")


def run_route(route):
    records = []
    with TemporaryDirectory() as tmp:
        root = Path(tmp)
        contract = root / "format.txt"
        contract.write_text("comma", encoding="utf-8")
        config = dict(CONFIG, watch=[contract.name], require_antt=False)
        path = root / "store"
        p = Pilot.init(path, folder=root)
        initial = p.status()["active"]
        versions = {initial: "notes"}
        previous = "start"

        def check(event, expected, policy, expected_action):
            nonlocal previous
            # Reopen after each step. The trace uses operator status and actual worker output.
            pilot = Pilot(path)
            info = pilot.status()
            output = Worker(pilot, ACTIONS).run(card("probe", "quoted"), '"Nevada, US",9')
            require(info["phase"] == expected and versions[info["active"]] == policy,
                    f"Unexpected state after {event}")
            if expected_action == "held":
                require(output["status"] == "withheld" and not output["dispatched"],
                        f"Unexpected dispatch after {event}")
            else:
                require(output["status"] == "released" and output["action"] == expected_action
                        and output["version"] == info["active"], f"Unexpected action after {event}")
            records.append(dict(route=route, step=event, before=previous, after=info["phase"],
                                policy=policy, quoted_input=output.get("action", "held")))
            previous = info["phase"]

        check("init", "observing", "notes", "held")
        parent = p.configure(config, folder=root)["active"]
        versions[parent] = "parent"
        check("configure", "stasis", "parent", "literal")

        def teach(deck):
            check("third miss", "burst", "parent", "literal")
            return classroom(deck)

        loop = LearningLoop(p, teach)
        training = [test_row(loop, record) for record in TRAIN]
        require([r["feedback"]["worked"] for r in training] == [True, False, False, False],
                "Unexpected training outcomes")
        candidate = training[-1]["proposal"]["candidate"]
        versions[candidate] = "learned"
        check("freeze", "shadow", "parent", "literal")
        for record in TEST:
            test_row(loop, record)
        review = p.review(candidate)
        require(review["eligible"], "The parser rule failed the independent checks")
        check("review", "shadow", "parent", "literal")
        if route == "release":
            p.approve(candidate, review["review_id"], by="sandbox")
            check("approve", "stasis", "learned", "csv")
            contract.write_text("tab", encoding="utf-8")
            check("contract change", "withheld", "learned", "held")
            p.rollback(candidate, by="sandbox")
            check("rollback", "withheld", "parent", "held")
        else:
            p.withdraw(review["cases"][-1], by="sandbox")
            check("withdraw validation", "withheld", "parent", "held")
            try:
                p.approve(candidate, review["review_id"], by="sandbox")
            except Blocked:
                check("stale approval refused", "withheld", "parent", "held")
            else:
                raise AssertionError("Stale approval succeeded")
            p.dismiss(candidate, by="sandbox")
            check("dismiss", "stasis", "parent", "literal")
        p.stop("recheck inputs", by="sandbox")
        check("stop", "withheld", "parent", "held")
        version = p.reset(by="sandbox")["version"]
        require(version not in versions and p.status()["training"] == 0,
                "Reset carried forward the previous state")
        versions[version] = "new epoch"
        check("reset", "stasis", "new epoch", "literal")
    return records


def writer_steps():
    """Count live rules before each Tree Ring choice and after each sandbox decision."""
    source = sample("tree_ring")
    result = []
    with TemporaryDirectory() as tmp:
        path = Path(tmp) / "replay"
        p = Pilot.init(path, dict(source["config"], watch=[], require_antt=False))
        for n, batch in enumerate(source["rounds"], 1):
            for phase in ("train", "validation"):
                for case in batch[phase]:
                    state = p.status()
                    prediction = p.predict(case["task"])
                    key = prediction["id"]
                    answer = p.feedback(key, case["outcomes"], subject=case["subject"],
                                        verifier=case["verifier"], why=case["why"], evidence=case["evidence"])
                    require(prediction["version"] == state["active"] == p.status()["active"],
                            "A prediction or measurement changed its policy")
                    count = len(state["rules"])
                    result.append(dict(round=n, case=key, phase=state["phase"],
                                       active_rules=count, first=prediction["action"],
                                       detected=answer["worked"], decision="keep", rules_after=count))
                if phase == "train":
                    deck = p.classroom()
                    recorded = batch["teaching"]
                    session = recorded["session"]
                    require(fingerprint(dict(deck, version=recorded["version"])) == session["cards"],
                            "Teaching cards differ")
                    candidate = p.freeze(dict(session, cards=fingerprint(deck)))["candidate"]
                    require(p.status()["active"] == state["active"], "Freezing changed the live worker")
                    result[-1]["decision"] = "freeze"
            review = p.review(candidate)
            require(review["comparison"] == batch["comparison"] and review["prior"] == batch["prior"]
                    and sha(review["program"].encode()) == batch["certificate"]["program"],
                    "Review does not match the published round")
            p.approve(candidate, review["review_id"], by="replay")
            p = Pilot(path)
            status = p.status()
            require(status["active"] == candidate and status["rules"] == source["rules"][:n],
                    "Wrong policy after restart")
            result[-1].update(decision="approve", rules_after=len(status["rules"]))
    return result


if __name__ == "__main__":
    for item in trace():
        print("{route:8} {before:10}  {step:23} → {after:10} {policy:10} {quoted_input}".format(**item))
