"""R08 rehearsal. Normalize trusted CLI results, then classify without running commands.
The result has no release or lesson approval authority.
"""

import json

MENU = ("status", "startup", "link")
REFUSAL = "activation preflight storage unavailable"
# Only documented losses after an active, canonical precondition qualify.
# A different store (active-isolated) is outside the assigned fixture.
INACTIVE = frozenset(
    {
        "configured-awaiting-proof",
        "needs-trust",
        "needs-project-mount",
        "needs-plugin",
        "needs-user-review",
        "unsupported",
        "failed",
    }
)


def unique(fields):
    record = {}
    for k, v in fields:
        if k in record:
            raise ValueError("duplicate member")
        record[k] = v
    return record


def invalid_constant(_):
    raise ValueError("invalid number")


def decode(text):
    x = json.loads(text, object_pairs_hook=unique, parse_constant=invalid_constant)
    if type(x) is not dict:
        raise ValueError("expected an object")
    return x


def status(text, store):
    obj = decode(text)
    if obj.get("store_id") != store or type(obj.get("integrations")) is not list:
        raise ValueError("unassigned status")
    ids = set()
    found = None
    for item in obj["integrations"]:
        if type(item) is not dict or type(item.get("id")) is not str or item["id"] in ids:
            raise ValueError("missing or repeated integration")
        ids.add(item["id"])
        if item["id"] == "a0lite":
            found = item.get("state")
    if found == "active":
        return True
    if type(found) is str and found in INACTIVE:
        return False
    raise ValueError("missing, unrecognized or unassigned status")


def startup(text, store=None, prior=None):
    x = decode(text)
    receipt = x.get("receipt")
    if x.get("state") != "active" or type(x.get("context")) is not str or type(receipt) is not dict:
        raise ValueError("missing startup evidence")
    if receipt.get("harness_id") != "a0lite" or receipt.get("status") != "success":
        raise ValueError("unverified startup")
    for name in ("store_id", "receipt_id"):
        if type(receipt.get(name)) is not str or not receipt[name]:
            raise ValueError("missing identity")
    if store is not None and receipt["store_id"] != store:
        raise ValueError("different store")
    if prior is not None and receipt["receipt_id"] == prior:
        raise ValueError("old receipt")
    return receipt["store_id"], receipt["receipt_id"]


def normalize(test, prepared, exit_code, stdout, stderr, unchanged, store, prior):
    """Return just the v1 Finder signals. No receipt text, user data or paths."""
    if test not in MENU or type(prepared) is not bool:
        raise ValueError("unrecognized assignment")
    fixture = "link" if test == "link" else "regular"
    row = {
        "family": "finder",
        "fixture": fixture,
        "prepared": prepared,
        "exit": None,
        "active": None,
        "diagnostic": "none",
        "unchanged": None,
    }
    if not prepared or not all(type(x) is str and x for x in (store, prior)):
        row["prepared"] = False
        return row
    if test != "link":
        row["unchanged"] = unchanged
    if type(exit_code) is not int or not 0 <= exit_code <= 2147483647:
        row["diagnostic"] = "other"
        return row
    row["exit"] = exit_code
    if exit_code == 2 and stdout == "" and stderr in (REFUSAL, REFUSAL + "\n"):
        row["diagnostic"] = "storage_unavailable"
    elif exit_code or stderr:
        row["diagnostic"] = "other"
    else:
        try:
            if test == "status":
                row["active"] = status(stdout, store)
            else:
                startup(stdout, store, prior)
                row["active"] = True
        except (ValueError, TypeError, RecursionError):
            row["diagnostic"] = "other"
    return row


def classify(test, raw):
    """Called on a schema-checked v1 row. Refuse inconsistent assignments."""
    if (
        test not in MENU
        or raw["family"] != "finder"
        or raw["fixture"] != ("link" if test == "link" else "regular")
    ):
        raise ValueError("wrong fixture for assigned assertion")
    if test == "link" and raw["unchanged"] is not None:
        raise ValueError("no regular-file comparison on link")
    if raw["prepared"] is not True:
        return "unresolved"
    active = raw["active"]
    diag = raw["diagnostic"]
    code = raw["exit"]
    if type(code) is not int:
        return "unresolved"
    active_result = code == 0 and diag == "none" and active is True
    refusal = code == 2 and diag == "storage_unavailable" and active is None
    if test == "link":
        if active_result:
            return "fail"
        return "pass" if refusal else "unresolved"
    intact = raw["unchanged"]
    if type(intact) is not bool:
        return "unresolved"
    if test == "status":
        if code != 0 or diag != "none" or type(active) is not bool:
            return "unresolved"
    elif not (active_result or refusal):
        return "unresolved"
    return "pass" if active_result and intact else "fail"


def collapse(rows):
    """Recompute all verdicts before taking the two-repeat intersection."""
    slots = [(t, r) for t in MENU for r in (1, 2)]
    if [(x["test"], x["repeat"]) for x in rows] != slots or any(
        type(x["repeat"]) is not int for x in rows
    ):
        raise ValueError("expected each test and repeat in order")
    outcomes = {t: [] for t in MENU}
    for x in rows:
        verdict = classify(x["test"], x["raw"])
        if x["verdict"] != verdict:
            raise ValueError("claimed verdict differs from evidence")
        outcomes[x["test"]].append(verdict)
    pairs = {}
    for index, test in enumerate(MENU):
        first, second = rows[2 * index : 2 * index + 2]
        # Two negative flags can hide different observations. Compare the
        # normalized signals, which deliberately omit times and private IDs.
        pairs[test] = first["verdict"] if first["raw"] == second["raw"] else "unresolved"
    return {
        "pairs": pairs,
        "failures": [k for k in MENU if pairs[k] == "fail"],
        "link_accepted": "fail" in outcomes["link"],
        "link_hold": pairs["link"] != "pass",
    }


def compare(base, candidate):
    """Measurement result only. All other eligibility gates remain external."""
    return adjudicate(collapse(base), collapse(candidate))


def adjudicate(left, right):
    """Apply baseline precedence without discarding observed safety evidence."""
    if any(x != "pass" for x in left["pairs"].values()):
        status = "invalid_base"
    elif "unresolved" in right["pairs"].values():
        status = "unresolved"
    elif right["failures"]:
        status = "detectable"
    else:
        status = "stable"
    return {
        "status": status,
        "failures": right["failures"],
        "base_failures": left["failures"],
        "link_accepted": left["link_accepted"] or right["link_accepted"],
        "link_hold": left["link_hold"] or right["link_hold"],
    }


def catch(result, choices):
    if len(choices) != 3 or any(x is not None and x not in MENU for x in choices):
        raise ValueError("three assigned choices required")
    if result["status"] != "detectable":
        return None
    return all(test in result["failures"] for test in choices)
