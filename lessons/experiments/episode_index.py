"""Create a fixed index of the public pilot only, without granting access to the ledger.

Requires a local private operator checkout and exactly the ten reviewed pilot heads.
Copies selected metadata, no operator-only drafts or historical recommendation text.
"""

import argparse
from collections import Counter
import json
from pathlib import Path
from capture import Reader, clean, dump
from cutoff_probe import REPAIRED


def create(reader, latest=False):
    folder = Path(__file__).resolve().parents[1] / "results"
    name = "latest.json" if latest else "current.json"
    snapshot = json.loads((folder / name).read_text())["lessons"]
    assert clean(reader.repo) == REPAIRED and len(snapshot) == 10
    output = {}
    for key, ref in snapshot.items():
        fresh = reader.read(key)
        assert fresh["status"] == "ready" and ref["id"] == fresh["id"]
        previous = None
        rows = []
        for event in reversed(reader.run("history", "--lesson", key)["attempts"]):
            entry = event["entry"]
            ev = entry["evidence"]
            t = ev["trial"]
            assert t["previous"] == previous and t["lesson"] == key
            assert t["by"] in ("codex-local", "codex-replay", "codex-audit")
            approval = entry.get("approval")
            stop = entry.get("suspension")
            rows.append(
                dict(
                    id=entry["id"],
                    previous=previous,
                    contributor=t["by"],
                    revision=t["revision"],
                    host=t.get("host_revision"),
                    measurement=ev["measurement"],
                    outcome=t["outcome"],
                    basis=t["basis"],
                    probe=ev["probe"],
                    observed_at=t["observed_at"],
                    recorded_at=entry["recorded_at"],
                    reviewed_at=approval["at"] if approval else None,
                    contrast=approval["contrast"] if approval else None,
                    stopped_at=stop["at"] if stop else None,
                )
            )
            previous = event["id"]
        assert len(rows) == ref["records"] and previous == fresh["id"]
        output[key] = rows
    stats = Counter(x["outcome"] for rows in output.values() for x in rows)
    assert sum(stats.values()) == (64 if latest else 61)
    return dict(checkout=REPAIRED, outcomes=dict(stats), series=output)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("enable assertions")
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument(
        "--latest",
        action="store_true",
        help="include the three controlled explanations",
    )
    for name in ["repo", "store", "ledger", "host", "out"]:
        p.add_argument("--" + name, type=Path, required=True)
    a = p.parse_args()
    index = create(
        Reader(
            a.ledger.resolve(), a.repo.resolve(), a.store.absolute(), a.host.resolve()
        ),
        latest=a.latest,
    )
    print(index["outcomes"])
    dump(a.out, index)
