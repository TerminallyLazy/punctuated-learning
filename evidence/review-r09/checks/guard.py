"""R09 reference check. Operates on already approved public fixture fields.
Neither the expected message nor the provider answer belongs in the decision log.
"""

import json
import re
from dataclasses import dataclass
from hashlib import sha256
from pathlib import Path

HERE = Path(__file__).resolve().parent
PROFILE_ID = "72edb1085063acc2a82f091c191b0448b6c857dec488f6e8a717fc407c9da1e7"
ARMS = ("team", "solo", "none")
FIELDS = ("revision", "observed_at", "host", "reference", "observed")


class Reject(ValueError):
    """Failure codes never interpolate untrusted data."""


def require(ok, code):
    if not ok:
        raise Reject(code)


def digest(data):
    return sha256(data).hexdigest()


def profile():
    content = (HERE / "profile.json").read_bytes()
    require(digest(content) == PROFILE_ID, "profile_changed")
    return json.loads(content)


def scalar(s):
    require(type(s) is str and s and "<|" not in s and "\x00" not in s, "invalid_text")
    try:
        return json.dumps(s, ensure_ascii=False, allow_nan=False).encode("utf-8")
    except UnicodeError:
        raise Reject("invalid_text") from None


@dataclass(frozen=True)
class Assignment:
    """The caller cannot choose the input hash, slot, order or evidence store."""

    run: str
    proposal: str
    input_digest: str
    key: str
    ordinal: int
    arm: str
    rotation: int
    order: tuple
    packet: tuple | None

    @property
    def id(self):
        return f"{self.arm}-r{self.rotation}"

    def binding(self):
        if self.packet is None:
            return None
        return dict(zip(("head", "contrast", "context"), self.packet, strict=True))


def assign(frozen, ordinal):
    """Use an independently obtained specification, never the row being checked."""
    require(type(ordinal) is int and 0 <= ordinal < 9, "unknown_slot")
    require(frozen["profile"] == PROFILE_ID, "wrong_profile")
    key = frozen["key"]
    choices = profile()["menus"].get(key)
    require(choices and [c[0] for c in choices] == frozen["menu"], "wrong_menu")
    cycle = [ARMS[(i // 3 + i % 3) % 3] for i in range(9)]
    require(frozen["order"] == cycle, "wrong_assignment")
    arm = cycle[ordinal]
    rotation = ordinal // 3
    order = tuple(frozen["menu"][(rotation + i) % 3] for i in range(3))
    packet = None
    if arm != "none":
        row = frozen["pairs"][arm]
        packet = (row["head"], row["contrast"], row["context"])
    return Assignment(
        frozen["run"],
        frozen["proposal"],
        frozen["input"],
        key,
        ordinal,
        arm,
        rotation,
        order,
        packet,
    )


def role(source, current):
    keys = FIELDS + (("tried",) if current else ())
    require(set(source) == set(keys), "wrong_fields")
    terms = []
    for key in keys:
        v = source[key]
        val = b"null" if key == "host" and v is None else scalar(v)
        terms.append(scalar(key) + b":" + val)
    return b"{" + b",".join(terms) + b"}"


def expected(frozen, slot, trusted_pair):
    """Independent reconstruction from fixed slot and protected fields, without caller text."""
    spec = profile()
    require(slot == assign(frozen, slot.ordinal), "wrong_slot")
    if slot.arm == "none":
        block = spec["absent"].encode()
        count = 0
    else:
        source = trusted_pair(slot.arm)
        require(source["binding"] == slot.binding(), "wrong_source")
        current = role(source["current"], True)
        past = role(source["historical"], False)
        cause = source["cause_for_E"]
        if cause is None:
            why = scalar(spec["unknown"])
        else:
            require(source["controlled"] is True, "unreviewed_cause")
            why = b'{"why":' + scalar(cause) + b"}"
        block = (
            b'{"current":' + current + b',"historical":' + past + b',"cause_for_E":' + why + b"}"
        )
        count = len(block)
    options = dict(spec["menus"][slot.key])
    lines = [
        spec["evidence"].encode(),
        block,
        b"",
        spec["proposal"].encode(),
        scalar(frozen["description"]),
        b"",
        spec["question"].encode(),
    ]
    for i, code in enumerate(slot.order):
        lines.append(f"{chr(65 + i)}. {code} | {options[code]}".encode())
    lines.append(spec["abstain"].encode())
    body = b"\n".join(lines)
    return spec["system"].encode(), body, count


def frame(system, user):
    return (
        b"<|im_start|>system\n"
        + system
        + b"<|im_end|>\n<|im_start|>user\n"
        + user
        + b"<|im_end|>\n<|im_start|>assistant\n"
    )


def check_messages(canonical, messages):
    system, user, _ = canonical
    require(type(messages) is list and len(messages) == 2, "wrong_envelope")
    for actual, name, target in zip(messages, ("system", "user"), (system, user), strict=True):
        require(type(actual) is dict and set(actual) == {"role", "content"}, "wrong_envelope")
        require(actual["role"] == name and type(actual["content"]) is str, "wrong_role")
        try:
            require(actual["content"].encode("utf-8") == target, "wrong_message")
        except UnicodeError:
            raise Reject("wrong_message") from None


def receive(canonical, body):
    """Observe the HTTP body independently of both the caller and the formatter."""

    def unique(items):
        require(len(dict(items)) == len(items), "duplicate_key")
        return dict(items)

    def reject_constant(_):
        raise Reject("bad_body")

    require(type(body) is bytes and 1 <= len(body) <= 30000, "bad_body")
    try:
        data = json.loads(
            body.decode("utf-8"), object_pairs_hook=unique, parse_constant=reject_constant
        )
    except Reject:
        raise
    except (UnicodeError, ValueError, RecursionError):
        raise Reject("bad_body") from None
    require(type(data) is dict and not data.get("tools"), "bad_body")
    messages = data.get("messages")
    try:
        check_messages(canonical, messages)
    except Reject as failure:
        if str(failure) != "wrong_message":
            raise
        receipt = "mismatch"
    else:
        receipt = "confirmed"
    # These public examples have a single, independently delimited evidence line.
    # Do not guess an exposure if the delimiter or the surrounding frame changed.
    try:
        actual = messages[1]["content"].encode("utf-8")
        label, evidence, rest = actual.split(b"\n", 2)
    except (AttributeError, KeyError, TypeError, UnicodeError, ValueError):
        return "mismatch", None
    if (
        messages[0] != {"role": "system", "content": canonical[0].decode()}
        or messages[1].get("role") != "user"
        or set(messages[1]) != {"role", "content"}
        or label != profile()["evidence"].encode()
        or rest != canonical[1].split(b"\n", 2)[2]
    ):
        return "mismatch", None
    count = 0 if evidence == profile()["absent"].encode() else len(evidence)
    return receipt, count


def before_send(assignment, offered, canonical, messages, formatted, tokens, packet_size):
    """No transmission on a mismatched assignment, wrong text or excess size."""
    require(assignment == offered, "wrong_assignment")
    system, user, count = canonical
    check_messages(canonical, messages)
    require(
        type(count) is int and (count == 0 if assignment.arm == "none" else 1 <= count <= 6000),
        "excerpt_budget",
    )
    require(type(formatted) is bytes and formatted == frame(system, user), "wrong_frame")
    require(type(tokens) is int and 1 <= tokens <= 2047, "context_budget")
    require(
        type(packet_size) is int
        and (packet_size == 0 if assignment.arm == "none" else 1 <= packet_size <= 6000),
        "packet_budget",
    )
    return count


def at_entry(canonical, seen):
    """Recheck the exact bytes handed to the model after transport and formatting."""
    require(type(seen) is bytes and seen == frame(*canonical[:2]), "entry_mismatch")
    return digest(seen)


def decode(text, generated):
    """Run only after the final evidence and delivery checks. No reply text returned."""
    if type(generated) is not int or generated != 1 or type(text) is not str:
        return "invalid", None
    token = text.strip(" \t\r\n\v\f")
    if token == "D":
        return "abstain", None
    if token not in ("A", "B", "C"):
        return "invalid", None
    return "selected", ord(token) - ord("A")


def release(slot, render, text, generated, *, dispatched, confirmed, final_ok):
    """Trusted decoder owns the position. Never reverse-map a supplied ID."""
    status, index = "withheld", None
    if dispatched:
        status = "suppressed"
        if confirmed and final_ok and type(render) is str and re.fullmatch("[a-f0-9]{64}", render):
            status, index = decode(text, generated)
    released = status == "selected"
    return {
        "status": status,
        "released": released,
        "render_sha256": render if released else None,
        "option_index": index,
        "selected": slot.order[index] if released else None,
    }


def audit(row, frozen, ordinal, trusted_pair):
    """R09 semantic checks in addition to closed schema, seals, spend and timing checks."""
    slot = assign(frozen, ordinal)
    require(type(row["v"]) is int and row["v"] == 2 and row["kind"] == "decision", "wrong_version")
    require(type(row["rotation"]) is int and row["rotation"] == slot.rotation, "wrong_rotation")
    require(
        (row["run"], row["arm"], row["proposal"], row["input"], row["cost"]["id"])
        == (slot.run, slot.arm, slot.proposal, slot.input_digest, slot.id),
        "wrong_slot",
    )
    require(row["order"] == list(slot.order), "wrong_order")
    require(row["expected"] == slot.binding(), "wrong_binding")
    if slot.arm == "none":
        require(row["observed"] is None, "unexpected_source")
    if row["status"] != "selected":
        require(row["status"] in ("withheld", "suppressed", "abstain", "invalid"), "wrong_status")
        require(
            row["released"] is False
            and row["selected"] is row["render_sha256"] is row["option_index"] is None,
            "unreleased_data",
        )
        return None
    require(row["observed"] == slot.binding(), "wrong_observation")
    require(
        row["released"] is True
        and row["dispatch"] is True
        and row["receipt"] == "confirmed"
        and row["reason"] is None
        and row["cost"]["calls"] == 1
        and row["cost"]["output_tokens"] == 1,
        "incomplete_selection",
    )
    proof = expected(frozen, slot, trusted_pair)
    require(row["render_sha256"] == digest(frame(*proof[:2])), "wrong_render")
    require(row["evidence_bytes"] == proof[2], "wrong_exposure")
    i = row["option_index"]
    require(type(i) is int and i in (0, 1, 2), "bad_position")
    # Recompute from the frozen menu without trusting the row's ID or order.
    result = frozen["menu"][(ordinal // 3 + i) % 3]
    require(row["selected"] == result, "wrong_mapping")
    return result
