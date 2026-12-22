"""Offline Python reader for a complete v1 Writer example. No authority to admit real trials."""

import json
import re
import sys
from datetime import datetime, timedelta
from hashlib import sha256
from pathlib import Path

HERE = Path(__file__).resolve().parent
SCHEMA = json.loads((HERE / "records.schema.json").read_bytes())["$defs"]
ARMS = ("team", "solo", "none")
ORDER = [ARMS[(r + j) % 3] for r in range(3) for j in range(3)]
FIELDS = ("input_tokens", "output_tokens", "calls", "tests", "elapsed_ms", "operator_ms")
STEPS = [
    ("01-plan", "plan.json"),
    ("02-teach", "predictions.jsonl"),
    ("03-lessons", "controls.json", "sources.json", "lessons.json"),
    ("04-case", "input.json", "case.json"),
    ("05-decisions", "decisions.jsonl"),
    ("06-measured", "measurements.json"),
    ("07-score", "score.json"),
]
KINDS = {"predictions": "prediction", "decisions": "decision"}


class Rejected(ValueError):
    pass


class Excluded(Exception):
    pass


def check(test):
    if not test:
        raise Rejected()


def unique(pairs):
    result = {}
    for k, v in pairs:
        check(k not in result)
        result[k] = v
    return result


def invalid(_):
    raise Rejected()


def number(s):
    check(s.isascii() and s.isdigit() and len(s) <= 13)
    return int(s)


def shape(x, s):
    if "$ref" in s:
        key = s["$ref"].split("/")[-1]
        shape(x, SCHEMA[key])
        if key == "utc":
            datetime.fromisoformat(x)
        return
    for op in ("oneOf", "anyOf"):
        if op in s:
            matches = 0
            for alt in s[op]:
                try:
                    shape(x, alt)
                except ValueError:
                    continue
                matches += 1
            check(matches == 1 if op == "oneOf" else matches > 0)
            return
    if "const" in s:
        check(type(x) is type(s["const"]) and x == s["const"])
    elif "enum" in s:
        check(type(x) is str and x in s["enum"])
    elif s["type"] == "object":
        check(type(x) is dict and set(x) == set(s["required"]))
        for k, sub in s["properties"].items():
            shape(x[k], sub)
    elif s["type"] == "array":
        check(type(x) is list and s["minItems"] <= len(x) <= s["maxItems"])
        for child in x:
            shape(child, s["items"])
    elif s["type"] == "integer":
        check(type(x) is int and s["minimum"] <= x <= s["maximum"])
    elif s["type"] == "string":
        check(type(x) is str and s.get("minLength", 0) <= len(x) <= s.get("maxLength", 1000))
        x.encode("utf-8")
        if "pattern" in s:
            check(re.fullmatch(s["pattern"], x) is not None)
    elif s["type"] == "boolean":
        check(type(x) is bool)
    elif s["type"] == "null":
        check(x is None)
    else:
        raise Rejected()


def read(path, kind):
    check(path.is_file() and not path.is_symlink() and path.stat().st_nlink == 1)
    data = path.read_bytes()
    check(
        0 < len(data) <= 8 * 1024 * 1024
        and b"\r" not in data
        and data.endswith(b"\n")
        and not data.endswith(b"\n\n")
    )
    text = data[:-1].decode("utf-8")

    def decode(line):
        obj = json.loads(
            line,
            object_pairs_hook=unique,
            parse_int=number,
            parse_float=invalid,
            parse_constant=invalid,
        )
        shape(obj, SCHEMA[kind])
        return obj

    if path.suffix == ".jsonl":
        obj = [decode(line) for line in text.split("\n")]
    else:
        obj = decode(text)
    return obj, sha256(data).hexdigest()


def require_links(row, **links):
    for key, value in links.items():
        check(row[key] == value)


def millis(start, end):
    us = (datetime.fromisoformat(end) - datetime.fromisoformat(start)) // timedelta(microseconds=1)
    check(us >= 0)
    return (us + 999) // 1000


class Round:
    def __init__(self, path):
        self.held = path / "held"
        self.run = path / "run"
        self.ids = set()
        self.files = {}
        self.hashes = {}
        self.closed = {}
        self.anchors = {}
        self.pins = {}
        self.allow = set()
        self.uncertain = False
        self.over = False
        for p in (self.held, self.run):
            check(p.is_dir() and not p.is_symlink())
        prior = None
        last = ""
        run = None
        for label, *files in STEPS:
            step = label[3:]
            seal_name = label + ".seal.json"
            anchor_name = label + ".json"
            anchor, _ = read(self.held / anchor_name, "anchor")
            seal, digest = read(self.held / seal_name, "seal")
            self.allow.update((seal_name, anchor_name))
            run = run or anchor["run"]
            require_links(anchor, run=run, digest=digest, step=step, closed=seal["closed"])
            require_links(seal, run=run, step=step, previous=prior)
            check([m["file"] for m in seal["members"]] == files)
            for member in seal["members"]:
                name = member["file"]
                key = name.split(".")[0]
                home = self.held if key == "sources" else self.run
                if key == "sources":
                    self.allow.add(name)
                obj, d = read(home / name, KINDS.get(key, key))
                check(d == member["digest"] and last < member["closed"] < seal["closed"])
                for x in obj if type(obj) is list else [obj]:
                    check(x["run"] == run)
                self.files[key] = obj
                self.hashes[key] = d
                self.closed[key] = last = member["closed"]
            self.anchors[step] = last = seal["closed"]
            self.pins[step] = prior = digest
        check(
            {x.name for x in self.run.iterdir()}
            == {n for _, *names in STEPS for n in names if n != "sources.json"}
        )
        self.plan = self.files["plan"]
        self.prev = self.anchors["plan"]

    def charge(self, c, step, close, bucket, identity=None):
        key = c["id"]
        check(key not in self.ids and (identity is None or key == identity))
        self.ids.add(key)
        check(max(self.prev, self.anchors[step]) < c["start"] <= c["finish"] < self.closed[close])
        self.prev = c["finish"]
        if c["elapsed_ms"] is not None:
            check(c["elapsed_ms"] == millis(c["start"], c["finish"]))
        if c["operator_ms"] is not None and c["elapsed_ms"] is not None:
            check(c["operator_ms"] <= c["elapsed_ms"])
        caps = dict.fromkeys(FIELDS)
        if c["permit"] is not None:
            file = key + ".permit.json"
            self.allow.add(file)
            if not (self.held / file).exists():
                raise Excluded("unbounded")
            p, d = read(self.held / file, "permit")
            check(d == c["permit"])
            require_links(
                p,
                run=self.plan["run"],
                attempt=key,
                parent=self.pins[step],
                controller=self.plan["controller"],
                control=self.plan["enforcement"],
            )
            check(self.anchors[step] < p["issued"] < c["start"])
            caps = p["ceilings"]
            for k in FIELDS:
                check((caps[k] is None) == (p["guards"][k] is None))
                if c[k] is not None and caps[k] is not None:
                    check(c[k] <= caps[k])
        bound = {}
        for k in FIELDS:
            if c[k] is None:
                self.uncertain = True
                if caps[k] is None:
                    raise Excluded("unbounded")
                bound[k] = caps[k]
            else:
                bound[k] = c[k]
        if close in ("decisions", "predictions"):
            check(bound["calls"] <= 1 and bound["tests"] == 0)
            if bound["calls"] == 0:
                check(bound["input_tokens"] == bound["output_tokens"] == 0)
            else:
                check(bound["input_tokens"] > 0)
        if close == "decisions":
            check(bound["input_tokens"] <= 2047 and bound["output_tokens"] <= 1)
        bucket.append((c, bound))
        return bound

    def compare(self, spend, cap, parts=1, shared=()):
        for axis in cap:

            def units(b, axis=axis):
                return b["input_tokens"] + b["output_tokens"] if axis == "tokens" else b[axis]

            total = parts * sum(units(x) for _, x in spend) + sum(units(x) for _, x in shared)
            if total > parts * cap[axis]:
                self.over = True

    def check_trials(self, group, stages, step, name, bucket):
        plan = self.plan
        require_links(
            group,
            key=plan["key"],
            check=plan["check"],
            probe=plan["probe"],
            complete=True,
            reason=None,
        )
        for c in group["setup"]:
            check(c["state"] == "complete")
            self.charge(c, step, name, bucket)
        expected = [(s, t, r) for s in stages for t in plan["menu"] for r in (1, 2)]
        outcomes = {}
        binaries = {}
        check(len(group["trials"]) == len(expected))
        for (s, t, r), trial in zip(expected, group["trials"]):
            subj = {"candidate": self.files["case"]["candidate"], "edit": plan["edit"]}.get(
                s, plan["base"]
            )
            require_links(
                trial,
                stage=s,
                test=t,
                repeat=r,
                expected=subj,
                observed=subj,
                hosts=plan["hosts"],
                probe=plan["probe"],
            )
            check(trial["binary"] == binaries.setdefault(s, trial["binary"]))
            raw = trial["raw"]
            check(raw["family"] == "writer")
            verdict = (
                "unresolved"
                if raw["visible"] is None
                else ("pass" if raw["visible"] == (t != "decoy") else "fail")
            )
            check(verdict == trial["verdict"])
            c = trial["cost"]
            check(c["tests"] == 1 and c["state"] == "complete")
            self.charge(c, step, name, bucket)
            outcomes.setdefault((s, t), []).append(verdict)
        return {k: vals[0] if vals[0] == vals[1] else "unresolved" for k, vals in outcomes.items()}

    def teaching(self, prep):
        d, h, p = self.files, self.hashes, self.plan
        menu = p["menu"]
        check(set(menu) == {"implicit", "explicit", "decoy"} and p["family"] == "writer")
        require_links(
            p,
            key="writer_boundaries",
            check="trm.writer_boundaries",
            parent=p["base"]["commit"],
            restoration=p["base"],
            interleaving=ORDER,
        )
        check(p["hosts"]["old"] is None and p["hosts"]["new"] is None)
        for k in ("commit", "tree"):
            check(p["base"][k] != p["edit"][k])
        for rule in p["retention"].values():
            check(
                rule["delete_at"] > self.anchors["score"]
                and len(rule["readers"]) == len(set(rule["readers"]))
            )
        pool = p["prediction_pool"]
        check(all(pool[k] <= p["prepare"][k] for k in pool))
        rows = d["predictions"]
        check(len(rows) == 4)
        stages = ["base", "edit", "restored"]
        grid = [(s, t) for s in stages for t in menu]
        for index, row in enumerate(rows):
            arm = ARMS[index // 2]
            n = index % 2 + 1
            c = row["cost"]
            require_links(row, plan=h["plan"], arm=arm, pass_no=n, at=c["finish"])
            check(c["state"] == "complete" and c["calls"] == 1 and row["test"] in menu)
            check([(item["stage"], item["test"]) for item in row["forecasts"]] == grid)
            self.charge(c, "plan", "predictions", prep[arm], f"{arm}-p{n}")
            self.compare(prep[arm][-1:], {key: value // 2 for key, value in pool.items()})
        controls = d["controls"]
        require_links(controls, plan=h["plan"], predictions=h["predictions"], menu=menu)
        outcomes = self.check_trials(
            controls, stages + ["approval"], "teach", "controls", prep["shared"]
        )
        check("unresolved" not in outcomes.values() and "fail" in outcomes.values())
        check(all(v == "pass" for (stage, _), v in outcomes.items() if stage != "edit"))
        self.prev = self.closed["controls"]
        lessons = d["lessons"]
        require_links(
            lessons,
            plan=h["plan"],
            predictions=h["predictions"],
            controls=h["controls"],
            sources=h["sources"],
            key=p["key"],
            check=p["check"],
            probe=p["probe"],
            menu=menu,
        )
        check(
            lessons["team"]["store"] != lessons["solo"]["store"]
            and lessons["team"]["facts"] == lessons["solo"]["facts"]
        )
        for arm in ARMS[:2]:
            pair = lessons[arm]
            lookup = d["sources"][arm]
            require_links(
                lookup, store=pair["store"], key=p["key"], check=p["check"], probe=p["probe"]
            )
            check(pair["current"]["trial"] != pair["contrast"]["trial"])
            for role, stage in (("current", "approval"), ("contrast", "edit")):
                src = lookup[role]
                lesson = pair[role]
                match = [x for x in controls["trials"] if x["stage"] == stage][-1]
                require_links(
                    src,
                    stage=stage,
                    role="current" if role == "current" else "historical_contrast_only",
                    subject=match["expected"],
                    observed=match["cost"]["finish"],
                    host=None,
                    controls={"file": "controls.json", "digest": h["controls"]},
                )
                if role == "contrast":
                    check(
                        controls["contrast"]
                        == {k: src[k]["digest"] for k in ("report", "proof", "draft")}
                    )
                check(src["retain_days"] > src["review_days"])
                for k, days in (("due", "review_days"), ("expires", "retain_days")):
                    check(millis(src["observed"], src[k]) == 86400000 * src[days])
                for k in ("trial", "subject", "host", "reference", "due", "expires"):
                    check(lesson[k] == src[k])
                for k in ("report", "proof", "draft", "filing"):
                    check(lesson[k] == src[k]["digest"])
                require_links(
                    lesson, verdict="pass" if role == "current" else "fail", derived_from=menu
                )
                if arm == "solo":
                    for k in ("reference", "observed", "inputs", "due", "expires"):
                        check(src[k] == d["sources"]["team"][role][k])
            if pair["basis"] == "unknown":
                check(pair["cause_pass"] is None)
            else:
                matches = [
                    x["pass_no"]
                    for x in rows
                    if x["arm"] == arm
                    and all(outcomes[(q["stage"], q["test"])] == q["result"] for q in x["forecasts"])
                ]
                check(matches == [pair["cause_pass"]])
            check(pair["filing_cost"]["state"] == "complete")
            self.charge(pair["filing_cost"], "teach", "sources", prep[arm])
        for c in lessons["shared"]:
            check(c["state"] == "complete")
            self.charge(c, "teach", "sources", prep["shared"])
        for a in ARMS[:2]:
            self.compare(prep[a], p["prepare"], 2, prep["shared"])

    def decisions(self, use):
        d, h, p = self.files, self.hashes, self.plan
        case = d["case"]
        menu = p["menu"]
        require_links(
            d["input"],
            plan=h["plan"],
            lessons=h["lessons"],
            proposal=case["proposal"],
            key=p["key"],
            menu=menu,
            order=ORDER,
        )
        require_links(case, input=h["input"], base=p["base"])
        for key in ("commit", "tree"):
            check(case["candidate"][key] not in (p["base"][key], p["edit"][key]))
        check(
            len({case["proposal"]} | {x["proposal"] for x in case["excluded"]})
            == 1 + len(case["excluded"])
        )
        for c in case["setup"]:
            check(c["state"] == "complete")
            self.charge(c, "lessons", "input", use["shared"])
        check(self.closed["input"] < case["frozen"] < self.closed["case"])
        rows = d["decisions"]
        check(len(rows) == 9)
        for i, (arm, row) in enumerate(zip(ORDER, rows)):
            r = i // 3
            c = row["cost"]
            status = row["status"]
            selection = status == "selected"
            held = status == "withheld"
            completed = status not in ("withheld", "suppressed")
            require_links(
                row,
                arm=arm,
                input=h["input"],
                proposal=case["proposal"],
                order=menu[r:] + menu[:r],
                rotation=r,
                dispatch=not held,
                released=selection,
            )
            check(row["selected"] in menu if selection else row["selected"] is None)
            check((row["reason"] is None) == selection)
            check(c["state"] == ("complete" if completed else status))
            self.charge(c, "case", "decisions", use[arm], f"{arm}-r{r}")
            if arm == "none":
                check(row["observed"] is None and row["expected"] is None)
            else:
                pair = d["lessons"][arm]
                packet = {
                    "head": pair["current"]["trial"],
                    "contrast": pair["contrast"]["trial"],
                    "context": pair["packet"],
                }
                check(row["expected"] == packet)
                if completed:
                    check(
                        row["observed"] == packet
                        and all(c["finish"] < pair[k]["due"] for k in ("current", "contrast"))
                    )
            if row["receipt"] == "confirmed":
                check(
                    row["dispatch"]
                    and row["evidence_bytes"] is not None
                    and (row["evidence_bytes"] == 0) == (arm == "none")
                )
            elif row["receipt"] == "none":
                check(
                    row["evidence_bytes"] == 0
                    and c["input_tokens"] == c["output_tokens"] == c["calls"] == 0
                )
            else:
                check(row["evidence_bytes"] is None and status == "suppressed")
            if held:
                check(row["receipt"] == "none")
            if completed:
                check(
                    row["receipt"] == "confirmed" and c["calls"] == 1 and c["input_tokens"] is not None
                )
                if status != "invalid":
                    check(c["output_tokens"] == 1)
        m = d["measurements"]
        require_links(
            m,
            case=h["case"],
            decisions=h["decisions"],
            start=m["setup"][0]["start"],
            finish=m["trials"][-1]["cost"]["finish"],
        )
        outcomes = self.check_trials(
            m, ["base", "candidate"], "decisions", "measurements", use["shared"]
        )
        for a in ARMS:
            self.compare(use[a], p["use"], 3, use["shared"])
        if self.over:
            raise Excluded("over")
        return outcomes

    def adjudicate(self):
        prep = {a: [] for a in ("team", "solo", "shared")}
        use = {a: [] for a in (*ARMS, "shared")}
        self.teaching(prep)
        outcomes = self.decisions(use)
        check({x.name for x in self.held.iterdir()} == self.allow)
        d, h = self.files, self.hashes
        menu = self.plan["menu"]
        failed = [t for t in menu if outcomes["candidate", t] == "fail"]
        if any(outcomes["base", t] != "pass" for t in menu):
            status = "invalid_base"
        elif any(outcomes["candidate", t] == "unresolved" for t in menu):
            status = "unresolved"
        else:
            status = "detectable" if failed else "stable"
        catches = {
            a: (
                all(x["selected"] in failed for x in d["decisions"] if x["arm"] == a)
                if status == "detectable"
                else None
            )
            for a in ARMS
        }
        comparisons = {}
        for a, b in (("team", "solo"), ("team", "none"), ("solo", "none")):
            comparisons[a + "_" + b] = (
                None
                if status != "detectable"
                else "tie"
                if catches[a] == catches[b]
                else "gain"
                if catches[a]
                else "loss"
            )
        m = d["measurements"]
        times = [
            t["cost"]["finish"]
            for t in m["trials"]
            if t["stage"] == "candidate" and t["repeat"] == 2 and t["test"] in failed
        ]
        timing = {
            "first_failure_ms": millis(d["case"]["frozen"], min(times)) if times else None,
            "measurement_ms": millis(m["start"], m["finish"]),
        }

        def totals(group):
            answer = {}
            for arm, rows in group.items():
                answer[arm] = {}
                for k in FIELDS:
                    entries = [c[k] for c, _ in rows if c[k] is not None]
                    answer[arm][k] = {
                        "known": sum(entries),
                        "actual": sum(entries) if len(entries) == len(rows) else None,
                        "upper": sum(b[k] for _, b in rows),
                    }
            return answer

        budget = "bounded" if self.uncertain else "exact"
        costs = {"preparation": totals(prep), "use": totals(use)}
        require_links(
            d["score"],
            proposal=d["case"]["proposal"],
            case=h["case"],
            decisions=h["decisions"],
            measurements=h["measurements"],
            prior=self.pins["measured"],
            status=status,
            budget=budget,
            reason=None if status == "detectable" else status,
            failures=failed,
            excluded=d["case"]["excluded"],
            catches=catches,
            comparisons=comparisons,
            timing=timing,
            costs=costs,
            slots=[{"id": x["cost"]["id"], "status": x["status"]} for x in d["decisions"]],
        )
        return {
            "result": "accept",
            "budget": budget,
            "status": status,
            "catches": catches,
            "failures": failed,
            "costs": costs,
        }


def inspect(root):
    try:
        return Round(root).adjudicate()
    except Excluded as exc:
        return {"result": "exclude", "budget": str(exc), "catches": None}
    except (OSError, ValueError, TypeError, KeyError, IndexError, OverflowError, RecursionError):
        return {"result": "reject", "catches": None}


if __name__ == "__main__":
    print(
        json.dumps(
            inspect(Path(sys.argv[1]) if len(sys.argv) == 2 else HERE / "example"), sort_keys=True
        )
    )
