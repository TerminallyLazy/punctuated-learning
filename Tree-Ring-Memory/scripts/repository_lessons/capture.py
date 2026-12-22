"""Prepare a local Tree Ring replay and a draft. Requires reviewed source and a trusted Git, Cargo and Python.

No commands, interpreter names or file paths are read from the ledger. This tool
writes new evidence files only. Separate commands record and approve each result.
"""

import argparse
import hashlib
import json
import os
import subprocess
import sys
from datetime import UTC, datetime
from pathlib import Path

from catalog import CLI, REGISTRY, link
from checks import check
from identity import KEY, check_inferred

HERE = Path(__file__).resolve().parent
WRITER = CLI + "actions/remember.rs"


def sha256(path):
    with path.open("rb") as file:
        return hashlib.file_digest(file, "sha256").hexdigest()


def digest(data):
    return hashlib.sha256(
        json.dumps(
            data, sort_keys=True, ensure_ascii=False, separators=(",", ":")
        ).encode()
    ).hexdigest()


def dump(path, data):
    with path.open("x") as file:
        file.write(
            json.dumps(data, ensure_ascii=False, indent=2, sort_keys=True) + "\n"
        )


def probes(case=None):
    files = (
        ("checks.py", "identity.py") if case == KEY else ("checks.py", "host_turn.py")
    )
    return digest({name: sha256(HERE / name) for name in files})


def watched(case):
    # The first rules missed an edit on the write path. Keep the original
    # registry in catalog.py so that experiment remains reproducible.
    return REGISTRY[case]["watch"] + ([WRITER] if case == "continuity" else [])


def git(path, *args):
    return subprocess.check_output(
        ["git", "--no-replace-objects", "-C", path, *args], text=True
    ).strip()


def clean(path):
    if Path(git(path, "rev-parse", "--show-toplevel")).resolve() != path or git(
        path, "status", "--porcelain", "--untracked-files=all"
    ):
        raise RuntimeError("Run against a trusted clean checkout root")
    return git(path, "rev-parse", "HEAD")


class Reader:
    def __init__(self, binary, repo, store, host=None):
        self.binary = binary
        self.repo = repo
        self.store = store
        self.host = host

    def run(self, *args, body=None):
        cmd = [self.binary, "--repo", self.repo]
        if self.store is not None:
            cmd.extend(["--store", self.store])
        if self.host is not None:
            cmd.extend(["--a0lite", self.host])
        r = subprocess.run(
            [*cmd, *args],
            check=False,
            capture_output=True,
            text=True,
            timeout=90,
            input=json.dumps(body, ensure_ascii=False) if body is not None else "",
        )
        if r.returncode:
            raise RuntimeError((args[0], r.stderr[:300]))
        return json.loads(r.stdout)

    def manifest(self, revision, files):
        return self.run(
            "manifest",
            "--revision",
            revision,
            *[arg for path in files for arg in ("--path", path)],
        )["inputs"]

    def record(self, folder):
        draft = json.loads((folder / "trial.json").read_text())
        return self.run("record", "--proof", folder / "proof.json", body=draft)["id"]

    def approve(self, folder, lesson, expected, reviewer, contrast=None):
        options = ["--contrast", contrast] if contrast else []
        return self.run(
            "approve",
            "--lesson",
            lesson,
            "--expected",
            expected,
            "--proof",
            folder / "proof.json",
            "--by",
            reviewer,
            *options,
        )

    def read(self, lesson, allow=False):
        return self.run(
            "recall", "--lesson", lesson, *(["--allow-unchanged"] if allow else [])
        )


def write_trial(
    reader,
    report,
    folder,
    by,
    previous,
    files=None,
    review_days=30,
    retain_days=90,
    reviewed=False,
):
    """Use the recorded test time. Do not reset the age by importing old results."""
    case = report["case"]
    meta = REGISTRY[case]
    files = files if files is not None else watched(case)
    manifest = reader.manifest(report["revision"], files)
    # Reject retrospective reinterpretation of measured inputs.
    for path, identity in report.get("watch", {}).items():
        if identity is not None:
            identity = identity.replace(" blob ", " ")
        if path not in manifest or manifest[path] != identity:
            raise RuntimeError("measured file identity differs from the local snapshot")
    folder.mkdir(mode=0o700)
    dump(folder / "report.json", report)
    outcome = {True: "worked", False: "failed", None: "inconclusive"}[report["ok"]]
    common = {
        "lesson": case,
        "check": "trm." + case,
        "host_revision": report.get("host_revision"),
        "outcome": outcome,
        "revision": report["revision"],
        "observed_at": report["observed_at"],
    }
    proof = dict(
        **common,
        inputs=manifest,
        measurement=report["observed"],
        probe=report["probe"],
        report=sha256(folder / "report.json"),
    )
    dump(folder / "proof.json", proof)
    known = report["ok"] is not None
    trial = dict(
        **common,
        previous=previous,
        by=by,
        watch=files,
        receipt=sha256(folder / "proof.json"),
        source=link(case),
        tried=meta["tried"]
        + (" The writer supplied --project." if case == "continuity" else ""),
        observed=meta["after" if report["ok"] else "before"]
        if known
        else "The check could not establish its expected controls.",
        why=meta["why"] if reviewed and known else None,
        basis="source_report" if reviewed and known else "unknown",
        guidance=meta["lesson"] if report["ok"] else None,
        review_days=review_days,
        retain_days=retain_days,
    )
    dump(folder / "trial.json", trial)
    return trial


def build(repo):
    cmd = [
        "cargo",
        "build",
        "--locked",
        "-p",
        "tree-ring-memory-cli",
        "--features",
        "repository-lessons",
        "--bin",
        "tree-ring",
        "--bin",
        "tree-ring-lessons",
        "--message-format=json-render-diagnostics",
    ]
    records = subprocess.check_output(cmd, cwd=repo, text=True)
    names = {}
    for line in records.splitlines():
        data = json.loads(line)
        if data.get("executable") and data["reason"] == "compiler-artifact":
            names[data["target"]["name"]] = Path(data["executable"])
    return names["tree-ring"], names["tree-ring-lessons"]


def observe(case, repo, cli, host=None):
    rev = clean(repo)
    host_rev = clean(host) if case == "host" else None
    package_hash = sha256(cli)
    implementation = probes(case)
    extra = (repo, host, None) if case == "host" else ()
    try:
        result = check_inferred(cli) if case == KEY else check(case, cli, *extra)
    except (
        AssertionError,
        RuntimeError,
        ValueError,
        OSError,
        subprocess.SubprocessError,
        KeyError,
        IndexError,
    ) as error:
        # Do not save a traceback, a raw error, tool output, or a guessed cause.
        print(f"{case} control unavailable ({type(error).__name__})", file=sys.stderr)
        result = {"ok": None, "observed": "probe_unavailable"}
    if (
        clean(repo) != rev
        or (host_rev and clean(host) != host_rev)
        or probes(case) != implementation
        or sha256(cli) != package_hash
    ):
        raise RuntimeError("Subject or check changed during measurement")
    return dict(
        case=case,
        revision=rev,
        host_revision=host_rev,
        probe=implementation,
        observed_at=datetime.now(UTC).isoformat(),
        binary=package_hash,
        **result,
    )


def capture(repo, out, store, host, selected, by, extra_files=()):
    if extra_files and len(selected) != 1:
        raise ValueError("request additional watched files for a single check")
    if "host" in selected and not host:
        raise ValueError("pass --a0lite for the host check")
    if out.exists() or out.is_relative_to(repo) or (host and out.is_relative_to(host)):
        raise ValueError("choose a new evidence directory outside both checkouts")
    start = clean(repo)
    cli, ledger = build(repo)
    if start != clean(repo):
        raise RuntimeError("the checkout changed while building")
    reader = Reader(ledger, repo, store, host)
    previous = (
        {row["lesson"]: row["id"] for row in reader.run("scan")["lessons"]}
        if store
        else {}
    )
    out.mkdir(mode=0o700)
    ok = True
    for case in selected:
        report = observe(case, repo, cli, host)
        if report["revision"] != start:
            raise RuntimeError("build and tested commit differ")
        files = list(dict.fromkeys([*watched(case), *extra_files]))
        trial = write_trial(
            reader, report, out / case, by, previous.get(case), files=files
        )
        print(case, trial["outcome"], report["observed"], flush=True)
        ok = ok and report["ok"] is True
    return ok


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("run with assertions enabled")
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--repo", type=Path, default=Path.cwd())
    p.add_argument(
        "--store",
        type=Path,
        help="read a current predecessor without changing the ledger",
    )
    p.add_argument("--a0lite", type=Path)
    p.add_argument("--by", required=True)
    p.add_argument("--out", required=True, type=Path)
    p.add_argument("--case", choices=[*REGISTRY, "all"], required=True)
    p.add_argument(
        "--watch-file",
        action="append",
        default=[],
        help="additional reviewed relative file for one replay, repeatable",
    )
    a = p.parse_args()
    os.umask(0o077)
    ok = capture(
        a.repo.resolve(),
        a.out.resolve(),
        a.store.absolute() if a.store else None,
        a.a0lite.resolve() if a.a0lite else None,
        list(REGISTRY) if a.case == "all" else [a.case],
        a.by,
        a.watch_file,
    )
    raise SystemExit(0 if ok else 1)
