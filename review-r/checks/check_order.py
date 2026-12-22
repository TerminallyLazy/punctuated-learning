"""Narrow offline model of the two pre-build decisions. No candidate code runs."""
from copy import deepcopy
from hashlib import sha256
from json import dumps

if not __debug__:
    raise RuntimeError("Run without -O")


def encode(record):
    return (dumps(record, sort_keys=True, separators=(",", ":")) + "\n").encode()


def digest(data):
    return sha256(data).hexdigest()


def rows_digest(rows):
    return digest(b"".join(map(encode, rows)))


def require(test, reason):
    if not test:
        raise ValueError(reason)


PASSES = [(c, n) for c in ("team", "solo") for n in (1, 2)]
NAMES = ("team", "solo", "none")
SLOTS = [(NAMES[(turn + rotation) % 3], rotation)
         for rotation in range(3) for turn in range(3)]


def check(request, build):
    """Use only the fields relevant to order. The integer times are synthetic ticks."""
    mode = request["mode"]
    if mode == "teach":
        require(set(request) == {"mode", "plan", "predictions", "seal", "repo"},
                "unexpected teaching input")
        p, rows, held = (request[k] for k in ("plan", "predictions", "seal"))
        require(set(p) == {"base", "edit", "restore", "key", "probe"}, "unknown plan field")
        require(set(held) == {"plan", "predictions", "plan_tick", "predictions_tick"},
                "unexpected teaching seal")
        require(digest(encode(p)) == held["plan"], "plan changed")
        require(rows_digest(rows) == held["predictions"], "predictions changed")
        require(sorted((r["condition"], r["pass"]) for r in rows) == sorted(PASSES),
                "need two distinct passes per condition")
        for r in rows:
            require(set(r) == {"condition","pass","plan","tick","forecast"}, "extra prediction field")
            require(r["plan"] == held["plan"] and
                    held["plan_tick"] < r["tick"] < held["predictions_tick"], "wrong plan or time")
        require(p["restore"] == p["base"] and p["edit"][0] != p["base"][0]
                and p["edit"][1] != p["base"][1], "invalid contrast")
        require(request["repo"] == [p["base"], p["edit"], p["base"]], "unexpected subject")
        return build("teaching")
    require(mode == "candidate", "unknown mode")
    require(set(request) == {"mode", "case", "decisions", "seal", "base", "candidate"},
            "unexpected candidate input")
    case, rows, held = (request[k] for k in ("case", "decisions", "seal"))
    require(held and set(held) == {"case","decisions","log_tick"}, "unsealed")
    require(held["case"] == digest(encode(case)) and held["decisions"] == rows_digest(rows),
            "changed case or log")
    require((request["base"],request["candidate"]) == (case["base"],case["candidate"]),
            "wrong candidate or base")
    require([(r["condition"], r["rotation"]) for r in rows] == SLOTS,
            "missing, duplicate or disordered slots")
    require(all(case["tick"] < r["tick"] < held["log_tick"] and r["input"] == case["input"]
                for r in rows), "late or unbound decision")
    return build("candidate")


def fixture(base, edit, probe, key):
    plan = dict(base=base, edit=edit, restore=base, key=key, probe=probe)
    frozen = digest(encode(plan))
    predictions = [
        dict(condition=c, **{"pass":n}, plan=frozen, tick=i+2, forecast=("base", "edit", "restore"))
        for i, (c,n) in enumerate(PASSES)
    ]
    seal = dict(plan=frozen, predictions=rows_digest(predictions), plan_tick=1, predictions_tick=6)
    return dict(mode="teach", plan=plan, predictions=predictions, seal=seal, repo=[base,edit,base])


def main():
    teach = fixture(["B","tree B"],["E","tree E"],"probe v1","writer")
    case = dict(base="B", candidate="future", tick=10, input="blinded")
    decisions = [dict(condition=c, rotation=n, tick=i+11, input=case["input"])
                 for i,(c,n) in enumerate(SLOTS)]
    seal = dict(case=digest(encode(case)), decisions=rows_digest(decisions), log_tick=20)
    candidate = dict(mode="candidate", case=case, base="B", candidate="future",
                     decisions=decisions, seal=seal)
    allowed, forbidden, rejected = [], [], []
    check(teach, allowed.append)
    check(candidate, allowed.append)
    assert allowed == ["teaching", "candidate"]
    def reject(r, label):
        try:
            check(r, forbidden.append)
        except ValueError:
            rejected.append(label)
        else:
            raise AssertionError("accepted " + label)

    for k in ("candidate", "decisions", "case"):
        reject({**teach, k:candidate[k]}, "teaching with "+k)
    modified = deepcopy(teach)
    modified["plan"]["edit"] = ["different", "tree E"]
    reject(modified, "replaced edit in closed plan")
    reject(dict(teach,repo=["B","other","B"]), "wrong subject")
    for field in ("edit", "restore"):
        m = deepcopy(teach)
        index = 1 if field == "edit" else 2
        m["repo"][index] = [m["repo"][index][0],"wrong tree"]
        reject(m, "wrong "+field+" tree")
    for field in ("edit","restore"):
        m=deepcopy(teach)
        m["plan"][field]=["other commit","tree B"]
        m["repo"][1 if field=="edit" else 2]=m["plan"][field]
        m["seal"]["plan"]=digest(encode(m["plan"]))
        for row in m["predictions"]:
            row["plan"]=m["seal"]["plan"]
        m["seal"]["predictions"]=rows_digest(m["predictions"])
        reject(m, "unchanged edit tree" if field=="edit" else "new commit for restoration")
    for label in ("missing prediction","duplicate pass","late prediction","future field","altered prediction"):
        m = deepcopy(teach)
        rows = m["predictions"]
        if label=="missing prediction":
            rows.pop()
        elif label=="duplicate pass":
            rows[1]=rows[0]
        elif label=="late prediction":
            rows[0]["tick"]=7
        elif label=="future field":
            rows[0]["candidate"]="future"
        else:
            rows[0]["forecast"]=[]
        if label!="altered prediction":
            m["seal"]["predictions"]=rows_digest(rows)
        reject(m,label)
    reject(dict(candidate,seal=None), "unsealed decisions")
    reject(dict(candidate,candidate="different"), "wrong private target")
    for label in ("eight rows","ten rows","duplicate slot","swapped slots","late row","changed log"):
        m=deepcopy(candidate)
        rows=m["decisions"]
        if label=="eight rows":
            rows.pop()
        elif label=="ten rows":
            rows.append(rows[0])
        elif label=="duplicate slot":
            rows[1]=rows[0]
        elif label=="swapped slots":
            rows[0],rows[1]=rows[1],rows[0]
        elif label=="late row":
            rows[-1]["tick"]=20
        else:
            rows[0]["tick"]=12
        if label!="changed log":
            m["seal"]["decisions"]=rows_digest(rows)
        reject(m,label)
    assert not forbidden and len(rejected)==22
    print(dumps({"scope":"order-only model, no build or model inference",
                 "valid_paths":allowed, "rejected_before_callback":rejected,
                 "callbacks_for_rejected_inputs":len(forbidden)},indent=2))


if __name__ == "__main__":
    main()
