"""Optional acquisition step. Only the instance ID and timestamp are selected."""

import hashlib
import json
import sys
from pathlib import Path

import duckdb

REV = "c104f840cc67f8b6eec6f759ebc8b2693d585d4a"
SRC = (
    "https://huggingface.co/datasets/princeton-nlp/SWE-bench_Verified/resolve/"
    + REV
    + "/data/test-00000-of-00001.parquet"
)
p = Path(sys.argv[1])
rows = (
    duckdb.connect()
    .execute(
        "SELECT instance_id, created_at FROM read_parquet(?) ORDER BY created_at, instance_id",
        [str(p)],
    )
    .fetchall()
)
if len(rows) != 500 or len(dict(rows)) != 500 or any(not t.endswith("Z") for _, t in rows):
    raise SystemExit("Unexpected source")
d = {"source": SRC, "sha256": hashlib.sha256(p.read_bytes()).hexdigest(), "dates": dict(rows)}
dest = Path(__file__).resolve().with_name("dates.json")
if dest.exists() and json.loads(dest.read_text()) != d:
    raise SystemExit("Data changed, check revision")
dest.write_text(json.dumps(d, indent=1) + "\n")
