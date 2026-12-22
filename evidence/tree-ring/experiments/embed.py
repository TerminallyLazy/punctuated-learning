"""Local CPU encoding for the public benchmark. Never applied to user data."""

import argparse
import concurrent.futures
import hashlib
import os
import time
from pathlib import Path

import numpy as np
import onnxruntime as ort
import tokenizers
from inputs import load, vocabulary

SHARD = 1000
D = 384
WIDTHS = (256, 48)
CACHE = "single-v1"


def init_worker(root):
    global tok, encoder
    tok = tokenizers.Tokenizer.from_file(str(root / "models/tokenizer.json"))
    tok.no_padding()
    tok.no_truncation()
    opts = ort.SessionOptions()
    opts.intra_op_num_threads = 1
    opts.inter_op_num_threads = 1
    encoder = ort.InferenceSession(
        str(root / "models/mini.onnx"), opts, providers=["CPUExecutionProvider"]
    )


def encode(body):
    # Encode one text at a time, so dynamic quantization does not see its neighbors.
    seq = np.asarray([[101, *body, 102]], dtype=np.int64)
    X = encoder.run(
        ["last_hidden_state"],
        dict(input_ids=seq, attention_mask=np.ones_like(seq), token_type_ids=np.zeros_like(seq)),
    )[0]
    v = X[0].mean(axis=0)
    return v / np.maximum(np.linalg.norm(v), 1e-9)


def shard_path(root, offset):
    return root / CACHE / f"{offset:06}.npz"


def checksum(texts):
    h = hashlib.sha256()
    for s in texts:
        b = s.encode("utf8")
        h.update(len(b).to_bytes(8, "big") + b)
    return h.hexdigest()


def run(job):
    root, offset, texts = job
    p = shard_path(root, offset)
    key = checksum(texts)
    if p.exists():
        with np.load(p, allow_pickle=False) as a:
            if str(a["key"]) == key and a["vec"].shape == (len(texts), 2, D):
                return (offset, len(texts), "cached")
    lengths = np.zeros(len(texts), dtype=np.int32)
    vec = np.zeros((len(texts), len(WIDTHS), D), dtype=np.float32)
    for i, s in enumerate(texts):
        ids = tok.encode(s, add_special_tokens=False).ids
        lengths[i] = len(ids)
        vec[i, 0] = encode(ids[: WIDTHS[0] - 2])
        vec[i, 1] = vec[i, 0] if len(ids) <= WIDTHS[1] - 2 else encode(ids[: WIDTHS[1] - 2])
    assert np.isfinite(vec).all()
    temp = p.with_suffix(f".{os.getpid()}.npz")
    np.savez(temp, vec=vec, lengths=lengths, key=key)
    temp.replace(p)
    return offset, len(texts), "new"


def matrix(root, index):
    texts = list(index)
    vectors = np.empty((len(texts), len(WIDTHS), D), np.float32)
    lengths = np.empty(len(texts), np.int32)
    for offset in range(0, len(texts), SHARD):
        with np.load(shard_path(root, offset), allow_pickle=False) as f:
            chunk = texts[offset : offset + SHARD]
            if str(f["key"]) != checksum(chunk):
                raise ValueError("stale vector cache")
            vectors[offset : offset + len(chunk)] = f["vec"]
            lengths[offset : offset + len(chunk)] = f["lengths"]
    return vectors, lengths


def main():
    p = argparse.ArgumentParser()
    p.add_argument("work", type=Path)
    p.add_argument("--jobs", type=int, default=3)
    a = p.parse_args()
    root = a.work
    (root / CACHE).mkdir(exist_ok=True)
    texts = list(vocabulary(load(root)))
    print(f"Unique texts including queries {len(texts)}", flush=True)
    t = time.monotonic()
    with concurrent.futures.ProcessPoolExecutor(
        max_workers=a.jobs, initializer=init_worker, initargs=(root,)
    ) as pool:
        chunks = ((root, i, texts[i : i + SHARD]) for i in range(0, len(texts), SHARD))
        n = 0
        for start, count, status in pool.map(run, chunks):
            n += count
            print(n, status, round(time.monotonic() - t, 1), "s", flush=True)


if __name__ == "__main__":
    main()
