"""The local learning loop. Signals can come from any task domain."""
from __future__ import annotations

from dataclasses import dataclass
from datetime import timedelta
from importlib.resources import files
from pathlib import Path

from . import learning, notes, verification
from .contracts import (Blocked, config, dependencies, encode, fingerprint, identifier,
                        now, prose, read_json, require, sha, stamp, task)
from .journal import Journal


def runtime():
    # Hash the same sources in an installed wheel, a plain folder or the portable ZIP.
    return fingerprint({p.name: sha(p.read_bytes()) for p in files("punctuated").iterdir()
                        if p.name.endswith(".py")})


def settings_for(settings, folder):
    if isinstance(settings, (str, Path)):
        path = Path(settings).resolve(strict=True)
        settings, folder = read_json(path), path.parent
    cfg = config(settings) if settings is not None else dict(watch=[], concepts={}, retain_days=365)
    folder = Path(folder or ".").resolve(strict=True)
    return cfg, folder, fingerprint([cfg, dependencies(cfg, folder), runtime()])


@dataclass(frozen=True)
class CheckedBatch:
    """One transaction's verified evidence, shared by status and live decisions."""

    training: list[dict]
    trial: dict | None
    validation: list[dict]


class View:
    """Reconstruct the release pointer and evidence index from the immutable events."""

    def __init__(self, tx):
        self.tx = tx
        self.predicted, self.observed, self.versions, self.notes = {}, {}, {}, {}
        self.revoked, self.subjects = set(), set()
        self.taught = {}
        self.pending = self.stop = None
        for event in tx.events:
            kind, record = event["kind"], event["data"]
            if kind in ("init", "reset", "configure"):
                self.cfg, self.folder = record["config"], Path(record["folder"])
                self.scope = record["scope"]
                self.active = self.epoch = record["epoch"]
                self.versions[self.active] = dict(parent=None, rules=[], cases=[])
                self.since = event["seq"]
                self.pending = self.stop = None
                self.subjects = set()
            elif kind == "note":
                self.notes[record["id"]] = dict(record, seq=event["seq"], time=event["time"])
            elif kind == "predict":
                self.predicted[record["id"]] = record
            elif kind == "feedback":
                self.observed[record["id"]] = dict(record, seq=event["seq"], time=event["time"])
                self.subjects.add(record["subject"])
            elif kind == "freeze":
                self.pending = record
            elif kind in ("release", "rollback", "dismiss"):
                if kind == "release":
                    self.versions[record["version"]] = record
                    for name in record["cases"]:
                        self.taught[name] = (event["time"], record["version"])
                self.active = record["version"]
                self.pending = None
                self.since = event["seq"]
            elif kind == "stop":
                self.stop = record["reason"]
                self.pending = None
            elif kind == "withdraw":
                self.revoked.add(record["id"])
            elif kind != "prune":
                raise Blocked("Unknown event")
        self.current = self.versions[self.active]
        self.rules = self.current["rules"]

    def check_scope(self):
        require(self.stop is None, "Stopped by operator. Reset and collect fresh evidence")
        require(fingerprint([self.cfg, dependencies(self.cfg, self.folder), runtime()]) == self.scope,
                "Code, checker or dependency changed. Withhold and remeasure")

    def row(self, name, *, history=False):
        require(name in self.observed and name not in self.revoked, "Missing or withdrawn trial")
        event, pred = self.observed[name], self.predicted[name]
        if not history:
            require(pred["epoch"] == self.epoch, "Source belongs to an earlier epoch")
            require(stamp(self.tx.time) < event["due"], "Source due for review. Remeasure")
        decision = self.tx.get(pred["decision"])
        proof = self.tx.get(event["proof"])
        report = self.tx.get(event["report"])
        request = self.tx.get(pred["task"])
        require(proof == dict(task=pred["task"], report=event["report"], decision=pred["decision"],
                              version=pred["version"], scope=pred["scope"], observed=event["time"]),
                "Proof does not bind this observation")
        require(decision["task"] == pred["task"] and decision["version"] == pred["version"]
                and decision["candidate"] == pred["candidate"] and request["id"] == name
                and report["id"] == name and report["subject"] == event["subject"],
                "Observation, prediction or subject changed")
        require(set(report["outcomes"]) == set(self.cfg["actions"]) and
                all(type(v) is bool for v in report["outcomes"].values()), "Invalid outcome")
        return dict(id=name, task=request, pick=decision["pick"], votes=decision["votes"],
                    shadow=decision["shadow"], outcomes=report["outcomes"], why=report["why"],
                    verifier=report["verifier"], subject=event["subject"], time=event["time"], due=event["due"],
                    expires=event["expires"], proof=event["proof"], version=pred["version"])

    def voices(self, row, through):
        """Attribute choices only when the corresponding evidence existed at the cutoff."""
        if row["votes"]:
            return dict(stage="prediction", choices=row["votes"])
        entry = self.taught.get(row["id"])
        if not entry or entry[0] > through:
            return None
        when, version = entry
        expires = self.tx.db.execute("SELECT expires FROM artifacts WHERE digest=?", (version,)).fetchone()
        if not expires or expires[0] <= stamp(self.tx.time):
            return None
        frozen = self.tx.get(version)
        session = frozen["session"]
        if not session or row["id"] not in session["answers"]:
            return None
        require(dict(id=row["id"], proof=row["proof"]) in frozen["training"],
                "Teaching session does not bind this observation")
        answers = session["answers"][row["id"]]
        return dict(stage="teaching", utc=when, source=session["source"],
                    choices={k: a["choice"] for k, a in answers.items()})

    def lineage(self):
        version = self.active
        while version != self.epoch:
            branch = self.versions[version]
            yield branch
            version = branch["parent"]

    def ready(self) -> CheckedBatch:
        """Check the same dependencies on every live path, even while the parent serves."""
        self.check_scope()
        require("actions" in self.cfg, "Collect notes or configure a measurable decision first")
        for branch in self.lineage():
            version = branch["version"]
            signed = self.tx.get(branch["approval"])
            require(signed["candidate"] == version and signed["parent"] == branch["parent"],
                    "Approval does not match this policy")
            candidate = self.tx.get(branch["candidate_file"])
            require(candidate["plan"]["selected"]["rule"] == branch["rules"][-1]
                    and fingerprint(candidate) == version, "The approved rule changed")
            for name in branch["cases"]:
                self.row(name)
            receipt = signed["receipt"]
            if receipt["engine"] == "antt":
                require(verification.checked_tools() == receipt["tools"], "Verifier replacement")
                require(verification.sha(signed["program"].encode()) == receipt["program"],
                        "Changed certification program")
            else:
                require(not self.cfg["require_antt"], "Required AnTT evidence absent")
        training = self.rows()
        if not self.pending:
            return CheckedBatch(training, None, [])
        trial = self.tx.get(self.pending["candidate"])
        require(trial["parent"] == self.active and trial["scope"] == self.scope, "Stale parent")
        # Training skips revoked and due rows. A frozen candidate must keep every original one.
        require(trial["training"] == [dict(id=r["id"], proof=r["proof"]) for r in training],
                "Changed, withdrawn or due teaching evidence. Check the frozen candidate")
        return CheckedBatch(training, trial, self.rows(validation=True))

    def unclosed(self):
        return [name for name, p in self.predicted.items() if p["epoch"] == self.epoch
                and name not in self.observed and name not in self.revoked]

    def rows(self, validation=False):
        selected = []
        candidate = self.pending["candidate"] if validation and self.pending else None
        for name, event in self.observed.items():
            prediction = self.predicted[name]
            if event["seq"] <= self.since or prediction["version"] != self.active:
                continue
            if prediction["candidate"] != candidate:
                continue
            if not validation and (name in self.revoked or event["due"] <= stamp(self.tx.time)):
                continue
            selected.append(self.row(name))
        return selected

    def state(self):
        if "actions" not in self.cfg:
            self.check_scope()
            count = sum(1 for _ in notes.visible(self, stamp(self.tx.time)))
            return dict(phase="observing", active=self.active, notes=count, events=len(self.tx.events))
        batch = self.ready()
        rows = batch.training
        repeated = learning.opportunity(self.cfg, rows)
        return dict(phase="shadow" if self.pending else "burst" if repeated else "stasis",
                    active=self.active, rules=self.rules, opportunities=repeated,
                    training=len(rows), open_tasks=self.unclosed(),
                    candidate=self.pending["candidate"] if self.pending else None,
                    validation=len(batch.validation),
                    events=len(self.tx.events))


class Pilot:
    def __init__(self, directory, *, clock=now):
        self.store, self.clock = Journal(Path(directory)), clock

    @classmethod
    def init(cls, directory, settings=None, *, folder=None, clock=now):
        cfg, folder, scope = settings_for(settings, folder)
        store = Journal(Path(directory), create=True)
        with store.open(clock, write=True, initialize=True) as tx:
            epoch = fingerprint([scope, stamp(tx.time), "initial"])
            tx.add("init", config=cfg, folder=str(folder), scope=scope, epoch=epoch)
        return cls(directory, clock=clock)

    def configure(self, settings, *, folder=None):
        """Start a measurable decision. Notes remain history and never supply outcomes."""
        require(settings is not None, "Supply a decision")
        cfg, folder, scope = settings_for(settings, folder)
        with self.store.open(self.clock, write=True) as tx:
            v = View(tx)
            v.check_scope()
            require("actions" not in v.cfg, "This pilot already has a decision")
            epoch = fingerprint([tx.link, scope, stamp(tx.time)])
            tx.add("configure", config=cfg, folder=str(folder), scope=scope, epoch=epoch)
            return View(tx).state()

    def note(self, text, *, source="operator", outcome="unknown", tags=(), why=None, keep_days=None):
        with self.store.open(self.clock, write=True) as tx:
            return notes.capture(View(tx), text, source=source, outcome=outcome, tags=tags,
                                 why=why, keep_days=keep_days)

    def questions(self):
        with self.store.open(self.clock) as tx:
            return notes.questions(View(tx))

    def status(self):
        with self.store.open(self.clock) as tx:
            v = View(tx)
            try:
                return v.state()
            except (Blocked, OSError) as exc:
                return dict(phase="withheld", active=v.active, reason=str(exc), events=len(tx.events),
                            candidate=v.pending["candidate"] if v.pending else None)

    def recommend(self, request):
        """A fresh read does not create a training event or extend retention."""
        t = task(request)
        with self.store.open(self.clock) as tx:
            v = View(tx)
            v.ready()
            pick = learning.choose(v.cfg, v.rules, t)
            require(pick, "Conflicting lessons. Ask the operator")
            return dict(action=pick, description=v.cfg["actions"][pick], version=v.active,
                        matched=[rule for rule in v.rules if learning.matches(rule, t)])

    def predict(self, request, votes=None, cost=None, expected_version=None):
        """Commit the actual and shadow predictions before any outcome is filed."""
        t = task(request)
        with self.store.open(self.clock, write=True) as tx:
            v = View(tx)
            trial = v.ready().trial
            require(expected_version is None or expected_version == v.active, "Release changed")
            require(t["id"] not in v.predicted and t["id"] not in v.notes, "Task ID already used")
            votes = {} if votes is None else votes
            require(type(votes) is dict and set(votes) <= {"builder", "challenger", "solo", "retry"}
                    and all(x in v.cfg["actions"] or x is None for x in votes.values()),
                    "Unknown peer role or action")
            require(not v.pending or not votes, "Teachers cannot join shadow trials")
            if cost is not None:
                require(type(cost) is dict and set(cost) == {"calls", "input", "output", "elapsed_ms"}
                        and all(type(x) is int and x >= 0 for x in cost.values()), "Invalid cost receipt")
            pick = learning.choose(v.cfg, v.rules, t)
            require(pick, "Conflicting lessons. Ask the operator")
            candidate = v.pending["candidate"] if trial else None
            shadow = learning.predictions(v.cfg, v.rules, trial["plan"], t) if trial else {}
            expires = stamp(tx.time + timedelta(days=v.cfg["retain_days"]))
            source = tx.put(t, expires)
            decision = tx.put(dict(task=source, pick=pick, votes=votes, cost=cost,
                                   version=v.active, candidate=candidate, shadow=shadow), expires)
            tx.add("predict", id=t["id"], task=source, decision=decision, scope=v.scope,
                   version=v.active, epoch=v.epoch, candidate=candidate, expires=expires)
            return dict(id=t["id"], action=pick, version=v.active, decision=decision,
                        state="shadow" if trial else "active")

    def feedback(self, name, outcomes, *, subject, verifier, why="unknown", evidence=None):
        """A trusted operator or verifier, never a model turn, supplies the outcome."""
        identifier(name)
        identifier(subject)
        identifier(verifier)
        prose(why, 600)
        with self.store.open(self.clock, write=True) as tx:
            v = View(tx)
            v.ready()
            require(name in v.predicted and name not in v.observed and name not in v.revoked,
                    "Predict once before feedback")
            p = v.predicted[name]
            require(p["version"] == v.active and p["epoch"] == v.epoch and
                    p["candidate"] == (v.pending or {}).get("candidate"), "Outdated prediction")
            require(subject not in v.subjects, "This independently measured subject already counted")
            require(type(outcomes) is dict and set(outcomes) == set(v.cfg["actions"]) and
                    all(type(x) is bool for x in outcomes.values()), "Each action needs a Boolean outcome")
            require(len(encode(evidence)) <= 65536, "Private evidence exceeds 64 KiB")
            tx.get(p["decision"])
            tx.get(p["task"])
            expiry = p["expires"]
            observed = stamp(tx.time)
            due = min(expiry, stamp(tx.time + timedelta(days=v.cfg["review_days"])))
            report = tx.put(dict(id=name, outcomes=outcomes, subject=subject, why=why,
                                 verifier=verifier, evidence=evidence), expiry)
            proof = tx.put(dict(task=p["task"], report=report, decision=p["decision"], version=v.active,
                                scope=v.scope, observed=observed), expiry)
            tx.add("feedback", id=name, subject=subject, proof=proof, report=report, due=due, expires=expiry)
            fresh = View(tx)
            item = fresh.row(name)
            opportunity = learning.opportunity(v.cfg, fresh.rows()) if not v.pending else []
            return dict(id=name, picked=item["pick"], worked=learning.caught(item, item["pick"]),
                        opportunities=opportunity, proof=proof, due=due)

    def classroom(self, *, when_ready=False):
        """Return blinded tasks. For automatic teaching, wait for a viable comparison."""
        with self.store.open(self.clock) as tx:
            v = View(tx)
            rows = v.ready().training
            options = learning.opportunity(v.cfg, rows)
            available = not v.pending and not v.unclosed() and options
            if when_ready:
                # Don't spend a teaching turn until there is an old success to protect,
                # a possible non-regressing rule, and no prior votes on these cards.
                if (not available or any(r["votes"] for r in rows)
                        or not any(learning.caught(r, r["pick"]) for r in rows)
                        or not learning.propose(v.cfg, v.rules, rows, options)):
                    return None
                require(len(v.rules) < 32, "Review and consolidate this local policy")
            require(available, "No open teaching opportunity")
            return dict(version=v.active, description=v.cfg["description"], actions=v.cfg["actions"],
                        tasks=[r["task"] for r in rows])

    @staticmethod
    def _teach(v, rows, session):
        if session is None:
            return rows
        require(set(session) == {"cards", "answers", "source"} and
                session["cards"] == fingerprint(dict(version=v.active, description=v.cfg["description"],
                    actions=v.cfg["actions"], tasks=[r["task"] for r in rows])),
                "Teaching cards changed. Start with fresh predictions")
        identifier(session["source"])
        require(set(session["answers"]) == {r["id"] for r in rows}, "Incomplete teaching round")
        taught = []
        for row in rows:
            answers = session["answers"][row["id"]]
            require(not row["votes"] and set(answers) == {"builder", "challenger", "solo", "retry"},
                    "Keep exactly two independent proposals and two solo passes")
            for answer in answers.values():
                require(set(answer) == {"choice", "input", "output", "elapsed_ms"} and
                        (answer["choice"] is None or answer["choice"] in v.cfg["actions"]) and
                        all(type(answer[k]) is int and answer[k] >= 0
                            for k in ("input", "output", "elapsed_ms")), "Bad teaching response")
            taught.append(dict(row, votes={k: a["choice"] for k, a in answers.items()}))
        return taught

    def freeze(self, session=None):
        with self.store.open(self.clock, write=True) as tx:
            v = View(tx)
            rows = v.ready().training
            require(not v.pending and not v.unclosed(), "Finish pending work before a burst")
            require(len(v.rules) < 32, "Review and consolidate this local policy")
            plan = learning.burst(v.cfg, v.rules, self._teach(v, rows, session))
            training = [dict(id=r["id"], proof=r["proof"]) for r in rows]
            frozen = dict(parent=v.active, plan=plan, scope=v.scope, training=training,
                          session=session)
            candidate = tx.put(frozen, min(r["expires"] for r in rows))
            tx.add("freeze", candidate=candidate, parent=v.active)
            return dict(candidate=candidate, **plan)

    def _review(self, v, candidate):
        batch = v.ready()
        trial = batch.trial
        require(trial is not None, "No frozen candidate")
        require(v.pending["candidate"] == candidate, "Candidate changed")
        require(not v.unclosed(), "Finish every pending task first")
        validation = batch.validation
        require(0 < len(validation) <= 100, "Need 1 to 100 fresh shadow trials")
        training = batch.training
        taught = self._teach(v, training, trial["session"])
        require(learning.burst(v.cfg, v.rules, taught) == trial["plan"], "Candidate is not reproducible")
        for r in validation:
            require(learning.predictions(v.cfg, v.rules, trial["plan"], r["task"]) == r["shadow"]
                    and learning.choose(v.cfg, v.rules, r["task"]) == r["pick"],
                    "Replay differs from the sealed prediction")
        comparison = {tag: learning.score(validation, [r["shadow"][tag] for r in validation])
                      for tag in ("candidate", "feedback", "solo", "copy")}
        result = comparison["candidate"]
        # Reassess every prior case using today's parent. An older correct decision
        # may not be represented in this small shadow batch. Never count old gains twice.
        earlier = [v.row(name) for branch in v.lineage() for name in branch["cases"]]
        previous = [dict(r, pick=learning.choose(v.cfg, v.rules, r["task"])) for r in earlier]
        rules = v.rules + [trial["plan"]["selected"]["rule"]]
        prior = learning.score(previous, [learning.choose(v.cfg, rules, r["task"]) for r in previous])
        ready = (len(result["wins"]) >= v.cfg["min_gains"] and bool(result["preserved"])
                 and not any(s["losses"] or s["conflicts"] for s in (result, prior)))
        statement = ""
        if ready:
            statement = verification.render(v.cfg, v.rules, trial["plan"]["selected"]["rule"],
                                            validation, result["wins"], result["preserved"])
        rows = training + validation
        return dict(candidate=candidate, parent=v.active, comparison=comparison, prior=prior,
                    eligible=ready, program=statement, plan=trial["plan"],
                    cases=[r["id"] for r in rows],
                    validation=[r["proof"] for r in validation],
                    expires=min(r["expires"] for r in rows + earlier),
                    due=min(r["due"] for r in rows + earlier))

    def review(self, candidate, *, certify=True):
        """Preview only. Promotion recomputes this from frozen evidence under a lock."""
        with self.store.open(self.clock) as tx:
            v = View(tx)
            result = self._review(v, candidate)
            if result["eligible"] and certify and v.cfg["require_antt"]:
                result["receipt"] = verification.prove(result["program"])
            result["review_id"] = fingerprint(result)
            return result

    def approve(self, candidate, review_id, *, by):
        """Operator-only compare and swap, with a fresh cold proof when required."""
        identifier(by)
        with self.store.open(self.clock, write=True) as tx:
            v = View(tx)
            result = self._review(v, candidate)
            require(result["eligible"], "Reject this change. Keep the parent")
            if v.cfg["require_antt"]:
                result["receipt"] = verification.prove(result["program"])
            require(fingerprint(result) == review_id, "Review or certification changed. Review again")
            result.setdefault("receipt", dict(engine="empirical"))
            require(stamp(self.clock()) < result["due"], "Review expired during verification")
            v.check_scope()
            release = tx.put(dict(result, by=by, review_id=review_id), result["expires"])
            rules = v.rules + [result["plan"]["selected"]["rule"]]
            tx.add("release", version=candidate, parent=v.active, rules=rules,
                   cases=result["cases"], approval=release, candidate_file=candidate, by=by)
            View(tx).ready()
            return dict(version=candidate, parent=v.active, review_id=review_id,
                        rule=rules[-1], verified_by=result["receipt"]["engine"])

    def rollback(self, expected, *, by):
        with self.store.open(self.clock, write=True) as tx:
            v = View(tx)
            require(v.active == expected and v.current["parent"], "No matching release to roll back")
            return tx.add("rollback", version=v.current["parent"], previous=expected, by=identifier(by))

    def dismiss(self, candidate, *, by):
        with self.store.open(self.clock, write=True) as tx:
            v = View(tx)
            require(v.pending and v.pending["candidate"] == candidate, "Candidate changed")
            return tx.add("dismiss", candidate=candidate, version=v.active, by=identifier(by))

    def stop(self, reason, *, by):
        with self.store.open(self.clock, write=True) as tx:
            return tx.add("stop", by=identifier(by), reason=prose(reason, 160))

    def reset(self, *, by):
        """Start a fresh epoch. An operator reset never reactivates an old release."""
        with self.store.open(self.clock, write=True) as tx:
            v = View(tx)
            require(v.stop is not None, "Stop delivery before starting a new epoch")
            scope = fingerprint([v.cfg, dependencies(v.cfg, v.folder), runtime()])
            version = fingerprint([tx.link, scope, stamp(tx.time)])
            tx.add("reset", epoch=version, config=v.cfg, folder=str(v.folder),
                   scope=scope, by=identifier(by))
            return dict(version=version, rules=[])

    def withdraw(self, name, *, by):
        with self.store.open(self.clock, write=True) as tx:
            v = View(tx)
            require((name in v.predicted or name in v.notes) and name not in v.revoked,
                    "No removable observation")
            keys = ([v.notes[name]["body"]] if name in v.notes else
                    [v.predicted[name][k] for k in ("task", "decision")])
            if name in v.observed:
                keys.extend(v.observed[name][k] for k in ("report", "proof"))
            for key in keys:
                tx.db.execute("INSERT OR IGNORE INTO retired VALUES(?)", (key,))
                tx.db.execute("DELETE FROM artifacts WHERE digest=?", (key,))
            return tx.add("withdraw", id=name, by=identifier(by))

    def prune(self):
        with self.store.open(self.clock, write=True) as tx:
            return tx.add("prune", artifacts=tx.prune())

    def inspect(self, name, *, history=False):
        with self.store.open(self.clock) as tx:
            v = View(tx)
            if name in v.notes:
                if not history:
                    v.check_scope()
                require(name not in v.revoked, "Withdrawn note")
                event = v.notes[name]
                return dict(use="unverified_history", id=name, utc=event["time"], expires=event["expires"],
                            **v.tx.get(event["body"]))
            if not history:
                v.ready()
            row = v.row(name, history=history)
            return dict(use="history_only" if history else "verified_observation",
                        contributors=v.voices(row, stamp(tx.time)), **row)

    def timeline(self):
        with self.store.open(self.clock) as tx:
            return [{k: r[k] for k in ("seq", "kind", "time")} |
                    {k: r["data"][k] for k in ("id", "version", "candidate") if k in r["data"]}
                    for r in tx.events]

    def recall(self, query, *, before=None, budget=1800, encoder=None, notes=False):
        from .memory import retrieve
        with self.store.open(self.clock) as tx:
            return retrieve(View(tx), query, before=before, budget=budget, encoder=encoder, notes=notes)
