"""Smoke timing of the opt-in reader, including process launch on this machine."""

import json
import statistics
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from time import perf_counter

from fixture import cli, events, read, stamp


def trial(exe):
    results = []
    for rows in [2, 128, 512, 513]:
        with TemporaryDirectory() as home:
            root = Path(home)
            cli(exe, root, "timeline", "enable")
            entries = events(0)[:2]
            for i in range(rows - 2):
                old = dict(
                    entries[0], operation_id=f"old-{i}", id=f"exp-{i}", summary="Archive event"
                )
                dates = json.loads(old["details"])
                dates.update(valid_from="2024-11-01T00:00:00Z", valid_until="2024-12-01T00:00:00Z")
                old["details"] = json.dumps(dates)
                entries.append(old)
            header = dict(
                type="tree_ring_memory_export",
                schema_version=2,
                plugin_version="research",
                created_at=stamp("05-01"),
                memory_count=rows,
                sensitive_included=False,
            )
            file = root / "input.jsonl"
            file.write_text(
                json.dumps(header)
                + "\n"
                + "".join(json.dumps(dict(type="memory_event", memory=e)) + "\n" for e in entries)
            )
            cli(exe, root, "import", str(file))
            for compare in [False, True]:
                extra = ["--compare-to", stamp("02-20")] if compare else []
                times = []
                for i in range(13):
                    start = perf_counter()
                    packet = read(exe, root, "01-20", "04-02", *extra)
                    elapsed = 1e3 * (perf_counter() - start)
                    assert packet["status"] == ("ready" if rows <= 512 else "incomplete")
                    if i:
                        times.append(round(elapsed, 4))
                results.append(
                    dict(
                        rows=rows,
                        compare=compare,
                        status=packet["status"],
                        median_ms=round(statistics.median(times), 3),
                        max_ms=max(times),
                        times_ms=times,
                    )
                )
                print(
                    rows,
                    compare,
                    packet["status"],
                    results[-1]["median_ms"],
                    max(times),
                    flush=True,
                )
    return results


if __name__ == "__main__":
    result = trial(Path(sys.argv[1]).resolve())
    Path(sys.argv[2]).write_text(json.dumps(result, indent=2) + "\n")
