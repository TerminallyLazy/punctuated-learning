"""Public, familiar Writer exercise. All store assignments are simulated.
Approved excerpts come from the public rehearsal. No claims about team quality.
"""

import json
from hashlib import sha256
from pathlib import Path

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parents[1] / "lessons/results/rehearsal.json"
PROFILE = HERE / "profile.json"
ORDER = ["team", "solo", "none", "solo", "none", "team", "none", "team", "solo"]
DESCRIPTION = "A familiar change adjusts how a writer assigns a project name to a saved note."


def encode(x):
    return json.dumps(x, separators=(",", ":"), ensure_ascii=False, allow_nan=False)


def closed(x):
    return (encode(x) + "\n").encode()


def fingerprint(x):
    return sha256(closed(x)).hexdigest()


def public_data():
    raw = SOURCE.read_bytes()
    if (
        sha256(raw).hexdigest()
        != "f79d3e770296bf2933335cf79a0e8e88f2542bd10f95b0691e670c71b05917b1"
    ):
        raise ValueError("changed public source")
    data = json.loads(raw)
    assert data["current"]["id"] == data["procedure"]["id"] == data["reason"]["id"]
    assert data["reason"]["basis"] == "controlled_test"
    assert data["current"]["revision"] != data["earlier"]["revision"]
    return data


def measured(x, ref):
    return {
        "revision": x["revision"],
        "observed_at": x["observed_at"],
        "host": x["host_revision"],
        "reference": ref,
        "observed": x["quote"],
    }


def prepare(equivalent=False, key="writer_boundaries", description=DESCRIPTION):
    """Create toy bindings once at freeze. Delivery and reference reads are counted separately."""
    profile = json.loads(PROFILE.read_bytes())
    source = public_data()
    current = measured(source["current"], "run/current")
    current["tried"] = source["procedure"]["quote"]
    past = measured(source["earlier"], "run/contrast")
    records = {}
    packets = {}
    pairs = {}
    for arm in ("team", "solo"):
        # The comparison is illustrative. No new causal attribution was approved.
        cause = source["reason"]["quote"] if arm == "team" or equivalent else None
        record = {
            "current": current.copy(),
            "historical": past.copy(),
            "cause_for_E": cause,
            "controlled": cause is not None,
        }
        packet = {
            "head": source["current"]["id"],
            "contrast": source["earlier"]["id"],
            "B": dict(current),
            "E": dict(past),
            "why": cause,
        }
        packet_bytes = encode(packet).encode()
        packets[arm] = packet_bytes
        binding = {
            "head": packet["head"],
            "contrast": packet["contrast"],
            "context": sha256(packet_bytes).hexdigest(),
        }
        records[arm] = dict(record, binding=binding.copy())
        pairs[arm] = binding
    # Source IDs coincide across arms here on purpose. Equal IDs do not authorize substitution.
    profile_sha = sha256(PROFILE.read_bytes()).hexdigest()
    data = {
        "kind": "input",
        "v": 1,
        "run": "diagnostic-09",
        "plan": fingerprint({"profile": profile_sha, "exercise": True}),
        "lessons": fingerprint(pairs),
        "proposal": "known-writer",
        "description": description,
        "key": key,
        "menu": [x[0] for x in profile["menus"][key]],
        "order": ORDER.copy(),
    }
    frozen = dict(data, input=fingerprint(data), pairs=pairs, profile=profile_sha)
    return frozen, records, packets


def compose(frozen, slot, packet):
    """Sender implementation. The independent checker in guard.py does not use this code."""
    policy = json.loads(PROFILE.read_bytes())
    if slot.arm == "none":
        if packet is not None:
            raise ValueError("unexpected evidence")
        excerpt = policy["absent"]
    else:
        body = json.loads(packet)
        why = policy["unknown"] if body["why"] is None else {"why": body["why"]}
        excerpt = encode({"current": body["B"], "historical": body["E"], "cause_for_E": why})
    choices = policy["menus"][frozen["key"]]
    i = slot.rotation
    lines = [
        f"{letter}. {test} | {explain}"
        for letter, (test, explain) in zip("ABC", choices[i:] + choices[:i], strict=True)
    ]
    user = (
        policy["evidence"]
        + "\n"
        + excerpt
        + "\n\n"
        + policy["proposal"]
        + "\n"
        + encode(frozen["description"])
        + "\n\n"
        + policy["question"]
        + "\n"
        + "\n".join(lines)
        + "\n"
        + policy["abstain"]
    )
    return [{"role": "system", "content": policy["system"]}, {"role": "user", "content": user}]


def format_messages(messages):
    """Same framing as the pinned local observer. Never save this value."""
    return (
        "".join("<|im_start|>" + m["role"] + "\n" + m["content"] + "<|im_end|>\n" for m in messages)
        + "<|im_start|>assistant\n"
    ).encode()
