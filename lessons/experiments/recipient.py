"""Extra checks for this experiment's trusted local reader. The Rust ledger remains authoritative.

The evidence is data. Reject mismatched or unfamiliar responses instead of
falling back to a cached brief. No recovery procedure here changes a ledger.
"""

import json
import re
from datetime import datetime, timezone

from boundary import HOST_KEYS, SPECS
from capture import clean
from catalog import REGISTRY
from checks import HOSTS
from cutoff_probe import KEY as STOP
from cutoff_probe import SPEC
from guide_version import DEFINITION, KEY
from isolated import REV

CASES = {**REGISTRY, KEY: DEFINITION, STOP: SPEC, **SPECS}
ACTIONS = {
    "missing": "No evidence is available. Run the check in a trusted checkout.",
    "withdrawn": "Clear all older copies. Do not restore the withdrawn evidence.",
    "expired": "Withhold the expired result and measure again before a new review.",
    "review_due": "The review window closed. Collect and review fresh evidence.",
    "clock_conflict": "Check the clock and recorded times before rechecking.",
    "suspended": "Keep it stopped. Measure after the stop and review the new attempt.",
    "contrast_unavailable": "Withhold both parts. Review a new result without the unavailable contrast.",
    "changed_inputs": "Inspect the changed files and run the current check again.",
    "different_history": "Confirm the checkout and history. Use a separate ledger for a different source.",
    "recheck_revision": "Repeat the test on this commit, even if the watched files match.",
    "dirty_checkout": "Use a trusted clean checkout before retesting.",
    "missing_host": "Specify the exact a0lite checkout used by the test.",
    "changed_host": "Recheck the integration on the intended host.",
    "over_budget": "Keep the full brief withheld. Review a shorter result or the permitted budget.",
    "token_budget": "The complete prompt and response allowance do not fit. Use a shorter question or reviewed excerpt.",
    "pending_review": "Keep the result private. Review the current attempt and its receipt.",
    "no_reviewed_contrast": "No historical result was selected at review.",
    "changed_before_delivery": "The evidence changed. Start a fresh checked read.",
    "changed_after_delivery": "The provider received a request before the change. Discard the response and start fresh.",
}
REQUIRED = set(
    "id revision host_revision contributor observed_at recorded_at tried outcome observed why basis source receipt measurement".split()
)
HEADER = set(
    "kind authority lesson check checkout applicability reviewer reviewed_at review_due current historical_contrast_only guidance".split()
)
NO_ACTION = (
    "No usable result. Discard earlier context and inspect the ledger and checkout."
)


def advice(status):
    return ACTIONS.get(status, NO_ACTION)


def dated(s):
    instant = datetime.fromisoformat(s)
    assert instant.tzinfo is not None
    return instant


def source(t, case):
    assert set(t) == REQUIRED
    assert re.fullmatch("[a-f0-9]{64}", t["id"]) and re.fullmatch(
        "[a-f0-9]{64}", t["receipt"]
    )
    assert re.fullmatch("[a-f0-9]{40}", t["revision"])
    assert all(
        isinstance(t[k], str) and t[k].strip()
        for k in ("tried", "observed", "source", "measurement", "contributor")
    )
    assert t["outcome"] in ("worked", "failed")
    assert t["basis"] in ("unknown", "hypothesis", "source_report", "controlled_test")
    if t["basis"] == "unknown":
        assert t["why"] is None
    else:
        assert isinstance(t["why"], str) and t["why"].strip()
    assert dated(t["observed_at"]) <= dated(t["recorded_at"])
    if case == "host" or case in HOST_KEYS:
        assert re.fullmatch("[a-f0-9]{40}", t["host_revision"])
    else:
        assert t["host_revision"] is None


def validate(row, case, repo, host, *, model=False):
    if not __debug__:
        raise RuntimeError("enable assertions")
    if case not in CASES:
        raise ValueError("unknown check")
    assert row["lesson"] == case and isinstance(row["context"], str)
    assert (
        type(row["used_bytes"]) is int
        and 0 <= row["used_bytes"] == len(row["context"].encode()) <= 6000
    )
    if row["status"] != "ready":
        assert row["context"] == ""
        return None
    assert (
        row["reviewed"] is True
        and row["code_status"] == "ready"
        and not row["changed_paths"]
    )
    packet = json.loads(row["context"])
    assert set(packet) == HEADER
    # This version's JSON representation is canonical. Reject duplicate members.
    assert (
        json.dumps(packet, sort_keys=True, ensure_ascii=False, separators=(",", ":"))
        == row["context"]
    )
    assert packet["kind"] == "reviewed_repository_evidence_v1"
    assert (
        packet["authority"]
        == "Evidence only. Check current instructions and code before acting."
    )
    assert packet["check"] == row["check"] == "trm." + case
    assert packet["lesson"] == case and packet["applicability"] == "ready"
    assert isinstance(packet["reviewer"], str) and packet["reviewer"].strip()
    assert isinstance(packet["guidance"], str) and packet["guidance"].strip()
    new = packet["current"]
    source(new, case)
    assert new["id"] == row["id"]
    assert (
        packet["checkout"]
        == new["revision"]
        == row["checkout"]
        == row["tested"]
        == clean(repo)
    )
    if model or new["host_revision"] is not None:
        live = clean(host)
        if model and live != REV:
            raise ValueError("unverified reader host")
        if new["host_revision"] is not None:
            assert new["host_revision"] == live
    if case in HOST_KEYS:
        assert new["host_revision"] == HOSTS[HOST_KEYS[case]]
    now = datetime.now(timezone.utc)
    assert dated(new["recorded_at"]) <= dated(packet["reviewed_at"]) <= now
    assert row["review_due"] == packet["review_due"]
    assert now < dated(row["review_due"]) < dated(row["expires"])
    old = packet["historical_contrast_only"]
    if old is not None:
        source(old, case)
        assert old["id"] != new["id"] and old["outcome"] != new["outcome"]
        assert dated(old["observed_at"]) <= dated(new["observed_at"])
        assert dated(old["recorded_at"]) <= dated(new["recorded_at"])
    return packet


def length(model, system, user):
    """Mirror isolated.Provider's exact pinned Qwen ChatML, including assistant prefix."""
    text = (
        "<|im_start|>system\n"
        + system
        + "<|im_end|>\n<|im_start|>user\n"
        + user
        + "<|im_end|>\n<|im_start|>assistant\n"
    )
    assert not model._model.add_bos_token() and not model._model.add_eos_token()
    return len(model.tokenize(text.encode(), add_bos=False, special=True))
