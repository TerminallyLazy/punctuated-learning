"""Offline counterexamples for review. No model calls, candidates or live data."""
from graphlib import CycleError, TopologicalSorter
from hashlib import sha256
import json
from pathlib import Path

if not __debug__:
    raise RuntimeError("Run with assertions enabled")
target = Path("review-fresh/design/2026-12-21-tree-ring-repository-lessons-design.md")
assert sha256(target.read_bytes()).hexdigest() == "2367ae3de252d7ad7ed27515083126ebd982d4ce93ef46009f3c4c2a63e9424a"
lines = target.read_text().splitlines()
assert "Close all four rows before testing" in lines[281]
assert "before selecting a future case" in lines[282]
assert "Only then take the next eligible" in lines[283]
assert "same measurement code for teaching" in lines[295]
assert "Verify the chain and all nine rows before building" in lines[329]
assert "measure.py --case CASE" in lines[329]

# This is a manual dependency model under a literal single command interpretation.
# A shared implementation with distinct callers need not have this cycle.
deps = {
    "plan": [],
    "predictions": ["plan"],
    "teaching results": ["predictions", "decisions"],
    "lesson approvals": ["teaching results"],
    "proposal": ["lesson approvals"],
    "decisions": ["proposal"],
    "candidate results": ["decisions"],
    "paired score": ["candidate results"],
}
try:
    list(TopologicalSorter(deps).static_order())
except CycleError as exc:
    cycle = exc.args[1]
    assert set(cycle) == {"teaching results", "lesson approvals", "proposal", "decisions"}
else:
    raise AssertionError("Expected the single-command interpretation to block.")
deps["teaching results"] = ["predictions"]
order = list(TopologicalSorter(deps).static_order())
assert order == list(deps)
assert "decisions" in deps["candidate results"]

results = Path("lessons/results")
observed = json.loads((results / "quote_inflight.json").read_text())["turns"]
delivery = json.loads((results / "quote_delivery.json").read_text())
assert len(delivery["turns"]) == 14
assert sum(t["provider_requests"] for t in delivery["turns"]) == delivery["requests"] == 2
approved = [t["stage"] for t in delivery["turns"] if t["provider_requests"]]
assert approved == ["Reviewed result", "New review"]
assert len(observed) == 7 and sum(t["requests"] for t in observed) == 2
received = [t["stage"] for t in observed if t["requests"]]
assert received == ["Exact budget", "Stop after receipt"]
late = next(t for t in observed if t["stage"] == "Stop after receipt")
assert late["events"] == ["request_received", "prompt_parsed", "stop_committed", "generated"]
assert late["evidence_bytes"] > 0 and late["shown"] is False
# Only the after-receipt sequence is an archived observation. Below are two
# hypothetical schedules of the proposed study with all other row fields held fixed.
def row(stop, verified):
    assert 0 < stop < 5 and 0 < verified < 5
    return dict(start=0, completion=5, dispatched=True, receipt="confirmed",
                evidence_bytes=late["evidence_bytes"], calls=1, release=False,
                reason="suspended at final check", status="suppressed")


def stale_at_verification(stop, verified):
    if stop is None or verified is None or stop == verified:
        return None
    return stop < verified


assert row(2, 3) == row(3, 2)
assert stale_at_verification(2, 3) is True
assert stale_at_verification(3, 2) is False
assert stale_at_verification(3, 3) is None
assert stale_at_verification(None, 3) is None

choices = [json.loads(x) for x in (results / "selection.jsonl").read_text().splitlines()]
assert len(choices) == 54
released = 0
for r in choices:
    option = r["response"].strip()
    if option in ("A", "B", "C"):
        released += 1
        index = "ABC".index(option)
        assert r["options"][index] == r["selected"]
        wrong = r["options"][(index + 1) % 3]
        assert wrong in r["options"] and wrong != r["selected"]
    else:
        assert r["selected"] is None
assert released > 0
print(json.dumps({
    "manual_dependency_model": {
        "single_command_cycle": cycle,
        "separate_entry_points_allow": order,
    },
    "recorded_inflight_events": late["events"],
    "recorded_evidence_bytes": late["evidence_bytes"],
    "delivery": {"cases": len(delivery["turns"]), "requests": 2, "at": approved},
    "timing": {"cases": len(observed), "requests": 2, "at": received},
    "hypothetical_study": {
        "same_summary_with_opposite_order": True,
        "stale_at_verification_when_stop_first": True,
        "stale_at_verification_when_receipt_first": False,
        "indeterminate": None,
    },
    "archived_selections": len(choices),
    "verified_position_mappings": released,
    "deliberately_wrong_mappings_passing_menu_membership": released,
}, indent=2))
