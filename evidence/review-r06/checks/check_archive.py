"""Offline audit of the 64 exported attempts. Never grant live use from this archive."""
import json
from collections import Counter
from hashlib import sha256
from pathlib import Path
import sys

if not __debug__:
    raise RuntimeError("Use Python without -O")
ROOT = Path.cwd()
sys.path.insert(0, str(ROOT / "lessons/experiments"))
from proof_archive import OUT, as_saved, read, verify


def audit(repo=None):
    archive = read(OUT)
    count = verify(archive, repo=repo)
    trials = [item["description"] for item in archive.values()]
    citations = Counter(t["source"] for t in trials)
    urls = {key: n for key, n in citations.items()
            if key.startswith("https://github.com/TerminallyLazy/Tree-Ring-Memory/pull/")}
    compact = 0
    for item in archive.values():
        t, p, r = (item[k] for k in ("description", "proof", "report"))
        assert sha256(as_saved(p)).hexdigest() == t["receipt"]
        assert sha256(as_saved(r)).hexdigest() == p["report"]
        assert r["observed"] == p["measurement"]
        changed = json.dumps(p, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()
        assert json.loads(changed) == p
        compact += sha256(changed).hexdigest() != t["receipt"]
    return dict(attempts=count, lessons=len({t["lesson"] for t in trials}),
                catalog_pull_requests=len(urls), catalog_citations=sum(urls.values()),
                other_citations=count - sum(urls.values()),
                proof_digests_matching=count, report_digests_matching=count,
                changed_digests_after_compact_serialization=compact,
                same_result_code_and_prose=sum(r["proof"]["measurement"] == r["description"]["observed"]
                                               for r in archive.values()),
                live_permissions_granted=0)


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, help="Optional separate historical Tree Ring checkout")
    args = parser.parse_args()
    print(json.dumps(audit(args.repo), indent=2, sort_keys=True))
