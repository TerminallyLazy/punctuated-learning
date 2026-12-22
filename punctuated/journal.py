"""One local operator. A transaction holds the writer lock across a state transition."""
from __future__ import annotations

import contextlib
from datetime import datetime
import os
from pathlib import Path
import sqlite3
import stat

from .contracts import decode, encode, fingerprint, require, sha, stamp


class Journal:
    def __init__(self, directory: Path, *, create=False):
        folder = Path(directory).expanduser()
        require(not folder.is_symlink(), "Use a private state directory")
        if create:
            folder.mkdir(mode=0o700, parents=True, exist_ok=False)
        self.root = folder.resolve(strict=True)
        s = self.root.stat()
        require(stat.S_ISDIR(s.st_mode) and s.st_uid == os.getuid() and not s.st_mode & 0o077,
                "Use an operator-owned directory with mode 0700")
        self.path = self.root / "pilot.sqlite3"
        if create:
            with contextlib.closing(sqlite3.connect(self.path)) as db:
                self.path.chmod(0o600)
                db.executescript("""
                    CREATE TABLE events (
                        seq INTEGER PRIMARY KEY,
                        kind TEXT NOT NULL,
                        utc TEXT NOT NULL,
                        body BLOB NOT NULL,
                        link TEXT NOT NULL
                    );
                    CREATE TABLE artifacts (
                        digest TEXT PRIMARY KEY,
                        content BLOB NOT NULL,
                        expires TEXT
                    );
                    CREATE TABLE retired (digest TEXT PRIMARY KEY);
                """)
        self.check_path()

    def check_path(self):
        folder = self.root.lstat()
        file = self.path.lstat()
        require(stat.S_ISDIR(folder.st_mode) and not folder.st_mode & 0o077 and
                stat.S_ISREG(file.st_mode) and file.st_nlink == 1 and not file.st_mode & 0o077 and
                file.st_uid == folder.st_uid == os.getuid(), "Missing or unsafe pilot database")

    @contextlib.contextmanager
    def open(self, clock, *, write=False, initialize=False):
        self.check_path()
        mode = "rw" if write else "ro"
        with contextlib.closing(sqlite3.connect(
            self.path.as_uri() + "?mode=" + mode, uri=True, timeout=10, isolation_level=None
        )) as db:
            db.execute("PRAGMA trusted_schema=OFF")
            db.execute("PRAGMA secure_delete=ON")
            db.execute("BEGIN IMMEDIATE" if write else "BEGIN")
            try:
                transaction = Transaction(db, clock())
                if initialize:
                    require(write and not transaction.events, "Pilot already initialized")
                else:
                    require(transaction.events and transaction.events[0]["kind"] == "init",
                            "Missing pilot initialization. Keep delivery stopped")
                yield transaction
                db.commit()
            except BaseException:
                db.rollback()
                raise


class Transaction:
    def __init__(self, db: sqlite3.Connection, when: datetime):
        self.db = db
        self.time = when
        self.events = []
        self.link = "0" * 64
        latest = ""
        for seq, kind, utc, body, link in db.execute("SELECT * FROM events ORDER BY seq"):
            event = dict(seq=seq, kind=kind, time=utc, data=decode(body), previous=self.link)
            require(seq == len(self.events) + 1 and latest <= utc and link == fingerprint(event),
                    "Event log is incomplete or changed")
            self.link = link
            self.events.append(event)
            latest = utc
        require(latest <= stamp(when), "Clock moved backwards")

    def add(self, kind: str, **data) -> dict:
        e = dict(seq=len(self.events) + 1, kind=kind, time=stamp(self.time),
                 data=data, previous=self.link)
        self.link = fingerprint(e)
        self.db.execute("INSERT INTO events VALUES(?,?,?,?,?)",
                        (e["seq"], kind, e["time"], encode(data), self.link))
        self.events.append(e)
        return data

    def put(self, content, expires: str | None) -> str:
        raw = encode(content)
        require(len(raw) <= 2**22, "Artifact too large")
        key = sha(raw)
        require(not self.db.execute("SELECT 1 FROM retired WHERE digest=?", (key,)).fetchone(),
                "An expired artifact cannot be reused")
        self.db.execute("INSERT OR IGNORE INTO artifacts VALUES(?,?,?)", (key, raw, expires))
        require(self.get(key) == content, "Stored artifact differs")
        return key

    def get(self, key: str):
        match = self.db.execute("SELECT content,expires FROM artifacts WHERE digest=?", (key,)).fetchone()
        require(match is not None, "Missing or retired source")
        raw, expires = match
        require(not expires or stamp(self.time) < expires, "Evidence expired")
        require(sha(raw) == key, "Evidence digest mismatch")
        return decode(raw)

    def prune(self) -> int:
        cut = stamp(self.time)
        self.db.execute("INSERT INTO retired SELECT digest FROM artifacts WHERE expires <= ?", (cut,))
        return self.db.execute("DELETE FROM artifacts WHERE expires <= ?", (cut,)).rowcount
