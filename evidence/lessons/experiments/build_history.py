"""Build trusted, pinned Tree Ring snapshots for the historical trials."""

import argparse
import hashlib
import json
import os
import shutil
import subprocess
import tarfile
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
COMMITS = (ROOT / "data/history.txt").read_text().splitlines()


def sha256(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def run(repo, out):
    assert len(set(COMMITS)) == len(COMMITS) == 21
    assert all(
        len(n) == 40 and all(ch in "0123456789abcdef" for ch in n) for n in COMMITS
    )
    for sub in ("snapshots", "build", "bin", "logs"):
        (out / sub).mkdir(parents=True, exist_ok=True)
    env = dict(
        os.environ,
        CARGO_TARGET_DIR=str(out / "build"),
        CARGO_PROFILE_DEV_DEBUG="0",
        CARGO_INCREMENTAL="0",
        CARGO_BUILD_JOBS="2",
    )
    info = []
    for revision in COMMITS:
        sha = revision[:7]
        source = out / "snapshots" / sha
        path = out / "bin" / sha
        print(f"Building {sha}", flush=True)
        if not source.exists():
            source.mkdir()
            with subprocess.Popen(
                ["git", "-C", repo, "archive", "--format=tar", revision],
                stdout=subprocess.PIPE,
            ) as p:
                with tarfile.open(fileobj=p.stdout, mode="r|") as t:
                    t.extractall(source, filter="data")
                assert p.wait() == 0
        version = tomllib.loads((source / "Cargo.toml").read_text())["workspace"][
            "package"
        ]["version"]
        manifest = out / "logs" / f"{sha}.json"
        if path.exists() and manifest.exists():
            cached = json.loads(manifest.read_text())
            if cached["revision"] == revision and cached["sha256"] == sha256(path):
                info.append(cached)
                continue
        log = out / "logs" / f"{sha}.txt"
        # Archive mtimes predate the builds. Force the local crates to rebuild even when
        # different PRs have the same package version and use the same target directory.
        for f in (source / "crates").rglob("*.rs"):
            f.touch()
        with log.open("w") as output:
            subprocess.run(
                [
                    "cargo",
                    "build",
                    "--locked",
                    "-p",
                    "tree-ring-memory-cli",
                    "--bin",
                    "tree-ring",
                ],
                cwd=source,
                env=env,
                stdout=output,
                stderr=subprocess.STDOUT,
                check=True,
            )
        shutil.copy2(out / "build/debug/tree-ring", path)
        observed = subprocess.check_output([path, "--version"], text=True).strip()
        assert observed == f"tree-ring {version}", (observed, version)
        result = {"revision": revision, "version": version, "sha256": sha256(path)}
        info.append(result)
        manifest.write_text(json.dumps(result, indent=2) + "\n")
    (out / "builds.json").write_text(json.dumps(info, indent=2) + "\n")
    print(f"Verified {len(info)} snapshot builds")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("repository", type=Path)
    p.add_argument("out", type=Path)
    a = p.parse_args()
    run(a.repository.resolve(), a.out.resolve())
