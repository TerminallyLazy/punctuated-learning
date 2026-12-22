"""Named, checksummed public inputs. No dependency on logged-in services."""

import hashlib
import json
import subprocess
import sys
from pathlib import Path
from tempfile import NamedTemporaryFile

BASE = "https://huggingface.co/"
ENCODER = (
    BASE
    + "sentence-transformers/all-MiniLM-L6-v2/resolve/1110a243fdf4706b3f48f1d95db1a4f5529b4d41/"
)
CORPUS = (
    BASE
    + "datasets/xiaowu0162/longmemeval-cleaned/resolve/98d7416c24c778c2fee6e6f3006e7a073259d48f/"
)
INPUTS = {
    "data/s.json": (
        CORPUS + "longmemeval_s_cleaned.json",
        "d6f21ea9d60a0d56f34a05b609c79c88a451d2ae03597821ea3d5a9678c3a442",
    ),
    "models/mini.onnx": (
        ENCODER + "onnx/model_quint8_avx2.onnx",
        "b941bf19f1f1283680f449fa6a7336bb5600bdcd5f84d10ddc5cd72218a0fd21",
    ),
    "models/tokenizer.json": (
        ENCODER + "tokenizer.json",
        "be50c3628f2bf5bb5e3a7f17b1f74611b2561a3a27eeab05e5aa30f411572037",
    ),
}


def check(path, expected):
    with path.open("rb") as f:
        digest = hashlib.file_digest(f, "sha256").hexdigest()
    if digest != expected:
        raise ValueError(f"unexpected SHA-256 for {path} ({digest})")


def verify(root, fetch=False):
    for f, (url, digest) in INPUTS.items():
        dest = root / f
        if fetch and not dest.exists():
            dest.parent.mkdir(parents=True, exist_ok=True)
            with NamedTemporaryFile(dir=dest.parent) as tmp:
                subprocess.run(
                    [
                        "curl",
                        "--fail",
                        "--silent",
                        "--show-error",
                        "--location",
                        "--retry",
                        "2",
                        "--max-time",
                        "360",
                        url,
                        "--output",
                        tmp.name,
                    ],
                    check=True,
                )
                check(Path(tmp.name), digest)
                import shutil

                shutil.copyfile(tmp.name, dest)
        check(dest, digest)


def load(root):
    verify(root)
    return json.loads((root / "data/s.json").read_bytes())


def vocabulary(data):
    # First encounter in file order. Equal strings share arithmetic only.
    index = {}
    for record in data:
        index.setdefault(record["question"], len(index))
        for session in record["haystack_sessions"]:
            for t in session:
                index.setdefault(t["content"], len(index))
    return index


if __name__ == "__main__":
    verify(Path(sys.argv[1]), fetch=True)
    print("Three pinned inputs verified.")
