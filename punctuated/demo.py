"""An isolated rehearsal. Nothing created here is usable as an operator approval."""
from __future__ import annotations

from importlib.resources import files
from pathlib import Path
from tempfile import TemporaryDirectory

from .contracts import decode, fingerprint, require, sha
from .pilot import Pilot


def sample(name):
    require(name in ("tree_ring", "antt"), "Unknown laboratory")
    return decode((files("punctuated") / "samples" / f"{name}.json").read_bytes())


def costs(session):
    answers = session["answers"]
    result = {}
    for tag, roles in [("team", ("builder", "challenger")), ("solo", ("solo", "retry"))]:
        results = [per_case[role] for per_case in answers.values() for role in roles]
        result[tag] = dict(calls=len(results), **{k: sum(v[k] for v in results)
                                                  for k in ("input", "output", "elapsed_ms")})
    return result


def exercise(source, *, teacher=None, folder=None, cold=False):
    """Replay a recorded class or collect a new one. All policy changes are temporary."""
    cfg, rounds = source["config"], source["rounds"]
    live = teacher is not None
    sealed = []
    with TemporaryDirectory(prefix="punctuated-demo-") as tmp:
        # A replay runs in an ephemeral empirical pilot. A live run uses fresh kernel proofs.
        # Neither path disables a proof requirement in an operator's pilot.
        settings = cfg if live else dict(cfg, watch=[], require_antt=bool(cold))
        lab = Pilot.init(Path(tmp) / "temporary", settings, folder=folder)
        base_version = lab.status()["active"]
        for batch in rounds:
            def observe(r):
                guess = lab.predict(r["task"])
                return lab.feedback(guess["id"], r["outcomes"], subject=r["subject"],
                                    verifier=r["verifier"], why=r["why"], evidence=r["evidence"])

            begin = lab.status()
            for case in batch["train"]:
                observe(case)
            burst = lab.status()
            require(burst["phase"] == "burst" and burst["active"] == begin["active"],
                    "Expected a trigger with no live mutation")
            deck = lab.classroom()
            if live:
                session = teacher.teach(deck)
            else:
                # Rebind only in this disposable demo, after reproducing the original card contents.
                original = batch["teaching"]
                require(fingerprint(dict(deck, version=original["version"])) == original["session"]["cards"],
                        "The saved teaching inputs differ")
                session = dict(original["session"], cards=fingerprint(deck))
            decision = lab.freeze(session)
            candidate = decision["candidate"]
            for case in batch["validation"]:
                observe(case)
                require(lab.status()["active"] == begin["active"], "A shadow trial changed the parent")
            review = lab.review(candidate)
            require(review["eligible"], "The proposed change failed its test. Keep the parent")
            if live:
                certificate = review["receipt"]
            else:
                certificate = batch["certificate"]
                require(certificate["engine"] == "antt" and
                        certificate["program"] == sha(review["program"].encode()) and
                        set(certificate["theorems"]) == {"release.unchanged", "release.approve"},
                        "Saved proof belongs to another proposition")
                require(review["comparison"] == batch["comparison"], "Shadow replay changed")
                if cold:
                    require(certificate["theorems"] == review["receipt"]["theorems"],
                            "Cold theorem mismatch")
            change = lab.approve(candidate, review["review_id"], by="sandbox")
            after = lab.status()
            require(after["active"] != begin["active"], "No release")
            # A restarted recipient sees the released policy without the teacher.
            recipient = Pilot(lab.store.root)
            recovered = [recipient.recommend(c["task"])["action"] for c in batch["validation"]]
            for case in batch["train"]:
                item = recipient.inspect(case["task"]["id"])
                choices = {k: r["choice"] for k, r in session["answers"][item["id"]].items()}
                require(item["contributors"]["choices"] == choices, "Missing team attribution")
            correct = sum(c["outcomes"][p] for c, p in zip(batch["validation"], recovered, strict=True))
            require(correct == review["comparison"]["candidate"]["correct"], "Restart diverged")
            result = dict(train=batch["train"], validation=batch["validation"],
                          teaching=dict(session=session, version=deck["version"]) if live else batch["teaching"],
                          comparison=review["comparison"], prior=review["prior"], selected=decision["selected"],
                          costs=costs(session), program=review["program"], certificate=certificate,
                          recovered_correct=correct, rule=change["rule"])
            sealed.append(result)
        rules = lab.status()["rules"]
        for _ in sealed:
            lab.rollback(lab.status()["active"], by="sandbox")
        require(lab.status()["active"] == base_version and lab.status()["rules"] == [],
                "Parent not restored")
    return dict(name=source["name"], config=cfg, rounds=sealed, rules=rules, rollback=True)


def summary(report, cold=False):
    title = "Tree Ring Memory" if report["name"] == "tree_ring" else "AnTT equality"
    proof = "fresh AnTT and antt-core" if cold else "saved AnTT evidence, no inference"
    lines = [f"{title}  /  isolated replay  /  {proof}"]
    for i, block in enumerate(report["rounds"], 1):
        selected = block["selected"]
        rule = selected["rule"]
        comparison = block["comparison"]
        scores = comparison["candidate"]
        total = scores["total"]
        lines.extend([
            "",
            f"  {i}. STASIS   {len(block['train'])} attempts, release fixed",
            f"     BURST    {', '.join(selected['taught_by']) or 'verifier'} supplied a tested example",
            f"     LEARN    {' + '.join(rule['all'])}  ->  {rule['action']}",
            f"     SHADOW   parent {scores['parent']}/{total}   "
            f"candidate {scores['correct']}/{total}   solo {comparison['solo']['correct']}/{total}   "
            f"feedback only {comparison['feedback']['correct']}/{total}   "
            f"copy {comparison['copy']['correct']}/{total}",
            f"     REVIEW   {len(scores['wins'])} gains, {len(scores['losses'])} losses, "
            f"{len(scores['preserved'])} protected successes",
            f"     HISTORY  {block['prior']['total']} earlier cases rechecked, "
            f"{len(block['prior']['losses'])} losses, {len(block['prior']['conflicts'])} conflicts",
            f"     RELEASE  restarted reader {block['recovered_correct']}/{total}, no teacher",
        ])
    return "\n".join(lines + ["", "  ROLLBACK  original policy restored. Temporary state removed."])
