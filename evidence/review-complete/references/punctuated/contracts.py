"""Boundaries shared by the CLI, agent adapters and local operator."""
from __future__ import annotations

import hashlib
import json
import os
import re
import stat
from datetime import UTC, datetime
from pathlib import Path
from typing import Any


class Blocked(ValueError):
    """Refuse an action when the required evidence cannot be established."""


def require(ok: bool, why: str) -> None:
    if not ok:
        raise Blocked(why)


def now() -> datetime:
    return datetime.now(UTC)


def stamp(when: datetime) -> str:
    require(when.utcoffset() == UTC.utcoffset(None), "Use UTC timestamps")
    return when.isoformat(timespec="microseconds")


def encode(value: Any) -> bytes:
    return (json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False,
                       allow_nan=False) + "\n").encode("utf-8")


def decode(data: bytes) -> Any:
    def unique(pairs):
        require(len(pairs) == len(dict(pairs)), "Duplicate JSON field")
        return dict(pairs)

    def invalid(_):
        raise Blocked("Invalid number")

    return json.loads(data.decode("utf-8"), object_pairs_hook=unique, parse_constant=invalid)


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def fingerprint(value: Any) -> str:
    return sha(encode(value))


def file_hash(path: Path) -> str:
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def read_json(path: Path):
    require(path.is_file() and not path.is_symlink() and path.stat().st_size <= 2**22,
            "Expected a regular JSON file up to 4 MiB")
    return decode(path.read_bytes())


def identifier(value: str) -> str:
    require(type(value) is str and re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9_.:/-]{0,95}", value),
            "Expected a short identifier")
    return value


def prose(value: str, size: int = 420) -> str:
    require(type(value) is str and value.strip() and len(value.encode()) <= size and
            all(ch.isprintable() for ch in value), f"Expected printable text up to {size} bytes")
    return value.strip()


def task(data: dict) -> dict:
    require(type(data) is dict and set(data) == {"id", "signals", "summary"},
            "A task requires id, summary and signals")
    terms = data["signals"]
    require(type(terms) is list and 1 <= len(terms) <= 32, "Supply 1 to 32 observable signals")
    clean = sorted({identifier(k).lower() for k in terms})
    require(len(clean) == len(terms), "Repeated signal")
    return dict(id=identifier(data["id"]), summary=prose(data["summary"]), signals=clean)


def config(data: dict) -> dict:
    required = {"name", "description", "actions", "default"}
    optional = {"trigger", "watch", "review_days", "retain_days", "min_gains", "concepts",
                "require_antt", "require_peer"}
    require(type(data) is dict and required <= data.keys() <= required | optional,
            "Missing or unknown pilot settings")
    settings = dict(trigger=dict(misses=3, window=5), review_days=30, retain_days=90,
                    watch=[], min_gains=2, concepts={}, require_antt=True, require_peer=False)
    settings.update(data)
    identifier(settings["name"])
    prose(settings["description"])
    menu = settings["actions"]
    require(type(menu) is dict and 2 <= len(menu) <= 16, "Define 2 to 16 named actions")
    for name, text in menu.items():
        identifier(name)
        prose(text, 192)
    require(settings["default"] in menu, "Unknown default action")
    trigger = settings["trigger"]
    require(type(trigger) is dict and set(trigger) == {"misses", "window"} and
            all(type(n) is int for n in trigger.values()) and
            2 <= trigger["misses"] <= trigger["window"] <= 100, "Invalid trigger")
    require(all(type(settings[k]) is int for k in ("review_days", "retain_days", "min_gains"))
            and 1 <= settings["review_days"] < settings["retain_days"] <= 365
            and 1 <= settings["min_gains"] <= 20, "Invalid dates or gains")
    require(all(type(settings[k]) is bool for k in ("require_antt", "require_peer")),
            "Use Boolean proof and peer requirements")
    watch = settings["watch"]
    require(type(watch) is list and len(watch) <= 128 and
            all(type(p) is str and p for p in watch) and len(watch) == len(set(watch)),
            "Invalid dependency paths")
    require(type(settings["concepts"]) is dict, "Expected named concepts")
    for k, terms in settings["concepts"].items():
        identifier(k)
        require(type(terms) is list and len(terms) <= 32, "Invalid synonyms")
        for word in terms:
            identifier(word)
    return settings


SKIP = {"__pycache__", ".git", ".venv", "target", "node_modules"}


def members(path: Path):
    """Avoid descending into dependency caches or silently skipping unreadable files."""
    if not path.is_dir():
        yield path
        return

    def fail(error):
        raise error

    for directory, folders, files in os.walk(path, topdown=True, onerror=fail):
        folders[:] = sorted(set(folders) - SKIP)
        for folder in folders:
            require(not (Path(directory) / folder).is_symlink(), "A watched directory is a link")
        for name in sorted(set(files) - SKIP):
            yield Path(directory) / name


def watched_file(path: Path):
    """Bind local file identity as well as content, including an ordinary edit and undo."""
    def state():
        info = path.lstat()
        require(stat.S_ISREG(info.st_mode), "Expected a regular, unlinked dependency")
        return (info.st_dev, info.st_ino, info.st_mode, info.st_size, info.st_mtime_ns, info.st_ctime_ns)

    before = state()
    content = file_hash(path)
    require(state() == before, "Dependency changed during the check")
    return before, content


def dependencies(cfg: dict, folder: Path) -> dict:
    """Read only explicitly watched sources. Git is optional."""
    tracked = {}
    for item in cfg["watch"]:
        path = folder / item
        require(not path.is_symlink() and path.exists(), "Missing or linked dependency")
        entries = [(str(child.relative_to(path)), watched_file(child)) for child in members(path)]
        require(entries, "Empty watched directory")
        tracked[item] = fingerprint(entries)
    return tracked
