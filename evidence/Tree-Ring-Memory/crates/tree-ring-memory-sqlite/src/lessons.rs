//! Private per-checkout team ledger. This is intentionally a different SQLite
//! file, absent from generic recall, FTS, backup, bridge and timeline routes.
use crate::sqlite_error_from_rusqlite as database;
use chrono::{DateTime, Utc};
use rusqlite::{params, Connection, OpenFlags, OptionalExtension, TransactionBehavior};
use serde::Serialize;
use std::{path::Path, time::Duration};
use tree_ring_memory_core::{
    lessons::{digest, hex, label, Entry, Observation, Review, Status, Suspension},
    TreeRingError, TreeRingResult,
};
use uuid::Uuid;

fn reject(message: &str) -> TreeRingError {
    TreeRingError::Validation(message.into())
}

const SCHEMA:&str="
    CREATE TABLE binding(version INTEGER NOT NULL CHECK(version=2), checkout TEXT PRIMARY KEY) STRICT;
    CREATE TABLE trials(
      serial INTEGER PRIMARY KEY,
      lesson TEXT NOT NULL,
      id TEXT NOT NULL UNIQUE,
      state TEXT NOT NULL CHECK(state IN ('recorded','withdrawn','expired')),
      expiry INTEGER,
      body TEXT,
      CHECK ((state='recorded' AND body IS NOT NULL AND expiry IS NOT NULL) OR
             (state!='recorded' AND body IS NULL AND expiry IS NULL))
    ) STRICT;
    CREATE INDEX series ON trials(lesson,serial DESC);
    CREATE INDEX deadlines ON trials(expiry) WHERE expiry IS NOT NULL;
";

// A pre-stop receipt must not become current via a later import, even when
// the original body has expired. Keep only the latest cutoff for each key.
// Format 2 prevents earlier clients from serving or recording stale proofs.
const CUTOFFS: &str = "
    CREATE TABLE cutoffs(
        lesson TEXT PRIMARY KEY,
        observed_after TEXT NOT NULL
    ) STRICT;
";

fn cutoff(db: &Connection, lesson: &str) -> TreeRingResult<Option<DateTime<Utc>>> {
    let value: Option<String> = db
        .query_row(
            "SELECT observed_after FROM cutoffs WHERE lesson=?1",
            [lesson],
            |row| row.get(0),
        )
        .optional()
        .map_err(database)?;
    value
        .map(|raw| raw.parse().map_err(|_| reject("invalid suspension cutoff")))
        .transpose()
}

fn set_cutoff(db: &Connection, lesson: &str, at: DateTime<Utc>) -> TreeRingResult<()> {
    if cutoff(db, lesson)?.is_some_and(|prior| prior > at) {
        return Err(reject("clock precedes the last safety stop"));
    }
    db.execute("INSERT INTO cutoffs VALUES(?1,?2) ON CONFLICT(lesson) DO UPDATE SET observed_after=excluded.observed_after",
        params![lesson,at.to_rfc3339()]).map_err(database)?;
    Ok(())
}

// More than this many series require an explicit single-key query. No partial scan.
const MAX_SERIES: usize = 256;
const MAX_HISTORY: usize = 512;

pub struct Ledger {
    db: Connection,
}

#[derive(Debug, Clone, Serialize)]
pub struct Row {
    pub lesson: String,
    pub id: String,
    #[serde(rename = "time_status")]
    pub state: Status,
    #[serde(skip_serializing_if = "Option::is_none")]
    pub entry: Option<Entry>,
}

#[derive(Debug, Clone)]
pub struct Snapshot {
    pub head: Row,
    pub previous: Option<Entry>,
    pub contrast: Option<Entry>,
    pub comparison: Option<tree_ring_memory_core::lessons::Comparison>,
}

fn connect(path: &Path, write: bool) -> TreeRingResult<Connection> {
    let mode = if write {
        OpenFlags::SQLITE_OPEN_READ_WRITE
    } else {
        OpenFlags::SQLITE_OPEN_READ_ONLY
    };
    let db = Connection::open_with_flags(
        path,
        mode | OpenFlags::SQLITE_OPEN_NOFOLLOW | OpenFlags::SQLITE_OPEN_NO_MUTEX,
    )
    .map_err(database)?;
    db.busy_timeout(Duration::from_secs(5)).map_err(database)?;
    db.execute_batch("PRAGMA trusted_schema=OFF; PRAGMA temp_store=MEMORY;")
        .map_err(database)?;
    if write {
        db.execute_batch("PRAGMA secure_delete=ON; PRAGMA synchronous=FULL;")
            .map_err(database)?;
    }
    Ok(db)
}

type Stored = (String, String, String, Option<i64>, Option<String>);

fn stored(row: &rusqlite::Row<'_>) -> rusqlite::Result<Stored> {
    Ok((
        row.get(0)?,
        row.get(1)?,
        row.get(2)?,
        row.get(3)?,
        row.get(4)?,
    ))
}

fn decode(values: Stored, now: DateTime<Utc>) -> TreeRingResult<Row> {
    let (lesson, id, kind, expiry, body) = values;
    label(&lesson)?;
    if !hex(&id, 64) {
        return Err(reject("malformed ledger key"));
    }
    let (state, entry) = match (kind.as_str(), expiry, body) {
        ("withdrawn", None, None) => (Status::Withdrawn, None),
        ("expired", None, None) => (Status::Expired, None),
        ("recorded", Some(until), Some(raw)) => {
            let item: Entry =
                serde_json::from_str(&raw).map_err(|_| reject("invalid stored evidence"))?;
            item.validate()?;
            if item.id != id
                || item.evidence.trial.lesson != lesson
                || item.expires_at().timestamp_micros() != until
            {
                return Err(reject("ledger identity does not match evidence"));
            }
            match item.time_status(now) {
                Status::Expired => (Status::Expired, None),
                status => (status, Some(item)),
            }
        }
        _ => return Err(reject("invalid ledger row")),
    };
    Ok(Row {
        lesson,
        id,
        state,
        entry,
    })
}

fn lookup(
    db: &Connection,
    lesson: &str,
    id: Option<&str>,
    now: DateTime<Utc>,
) -> TreeRingResult<Option<Row>> {
    label(lesson)?;
    db.query_row(
        "SELECT lesson,id,state,expiry,body FROM trials
                  WHERE lesson=?1 AND (?2 IS NULL OR id=?2) ORDER BY serial DESC LIMIT 1",
        params![lesson, id],
        stored,
    )
    .optional()
    .map_err(database)?
    .map(|data| decode(data, now))
    .transpose()
}

fn snapshot(db: &Connection, lesson: &str, now: DateTime<Utc>) -> TreeRingResult<Option<Snapshot>> {
    let Some(head) = lookup(db, lesson, None, now)? else {
        return Ok(None);
    };
    let contrast = if let Some(id) = head
        .entry
        .as_ref()
        .and_then(|e| e.approval.as_ref())
        .and_then(|r| r.contrast.as_deref())
    {
        lookup(db, lesson, Some(id), now)?.and_then(|row| row.entry)
    } else {
        None
    };
    let current = head.entry.as_ref().filter(|_| head.state == Status::Ready);
    let previous = match current.and_then(|item| item.evidence.trial.previous.as_deref()) {
        Some(id) => lookup(db, lesson, Some(id), now)?
            .filter(|r| matches!(r.state, Status::Ready | Status::Suspended))
            .and_then(|row| row.entry),
        None => None,
    };
    let comparison =
        current.map(|entry| tree_ring_memory_core::lessons::compare(entry, previous.as_ref()));
    Ok(Some(Snapshot {
        head,
        previous,
        contrast,
        comparison,
    }))
}

impl Ledger {
    /// Call only on a newly created empty private file.
    pub fn initialize(path: &Path, checkout: &str) -> TreeRingResult<Self> {
        if !hex(checkout, 64)
            || std::fs::metadata(path)
                .map(|m| m.len() != 0)
                .unwrap_or(true)
        {
            return Err(reject(
                "lesson initialization requires a fresh private file",
            ));
        }
        let mut db = connect(path, true)?;
        let tx = db
            .transaction_with_behavior(TransactionBehavior::Immediate)
            .map_err(database)?;
        tx.execute_batch(SCHEMA).map_err(database)?;
        tx.execute_batch(CUTOFFS).map_err(database)?;
        tx.execute("INSERT INTO binding VALUES(2,?1)", [checkout])
            .map_err(database)?;
        tx.commit().map_err(database)?;
        Ok(Self { db })
    }

    pub fn open(path: &Path, checkout: &str, write: bool) -> TreeRingResult<Self> {
        let db = connect(path, write)?;
        let bound: bool = db
            .query_row(
                "SELECT count(*)=1 AND min(version)=2 AND min(checkout)=?1 FROM binding",
                [checkout],
                |r| r.get(0),
            )
            .map_err(database)?;
        if !bound || !hex(checkout, 64) {
            return Err(reject("checkout or ledger version mismatch"));
        }
        db.prepare("SELECT lesson,observed_after FROM cutoffs LIMIT 0")
            .map_err(database)?;
        Ok(Self { db })
    }

    /// Only the original, unambiguous prototype can opt in. Version 1
    /// markers cannot establish a cutoff, so they require a new ledger.
    pub fn upgrade_v1(path: &Path, checkout: &str) -> TreeRingResult<()> {
        let mut db = connect(path, true)?;
        let tx = db
            .transaction_with_behavior(TransactionBehavior::Exclusive)
            .map_err(database)?;
        let bound: bool = tx
            .query_row(
                "SELECT count(*)=1 AND min(version)=1 AND min(checkout)=?1 FROM binding",
                [checkout],
                |row| row.get(0),
            )
            .map_err(database)?;
        if !bound || !hex(checkout, 64) {
            return Err(reject(
                "upgrade requires a version 1 ledger for this checkout",
            ));
        }
        let ambiguous:bool=tx.query_row("SELECT EXISTS (SELECT 1 FROM trials
              WHERE state!='recorded' OR body IS NULL OR json_type(body,'$.suspension') IS NOT NULL)",
            [],|row|row.get(0)).map_err(database)?;
        if ambiguous {
            return Err(reject(
                "version 1 markers lack a reliable cutoff, initialize a separate ledger",
            ));
        }
        tx.execute_batch(CUTOFFS).map_err(database)?;
        // Preserve the original binding, including its version=1 constraint.
        tx.execute_batch(
            "ALTER TABLE binding RENAME COLUMN version TO initial_version;
            ALTER TABLE binding ADD COLUMN version INTEGER NOT NULL DEFAULT 2 CHECK(version=2);",
        )
        .map_err(database)?;
        tx.commit().map_err(database)?;
        Ok(())
    }

    /// The expected predecessor and insertion are serialized. A retry of the
    /// exact same head returns the original ID and does not extend retention.
    pub fn record(&mut self, observation: Observation) -> TreeRingResult<String> {
        let id = observation.id()?;
        let tx = self
            .db
            .transaction_with_behavior(TransactionBehavior::Immediate)
            .map_err(database)?;
        let now = Utc::now();
        let lesson = &observation.trial.lesson;
        let head = lookup(&tx, lesson, None, now)?;
        if head
            .as_ref()
            .is_some_and(|row| row.id == id && row.entry.is_some())
        {
            tx.commit().map_err(database)?;
            return Ok(id);
        }
        if head.as_ref().map(|r| &r.id) != observation.trial.previous.as_ref() {
            return Err(reject(
                "predecessor changed, read the latest attempt before recording",
            ));
        }
        if cutoff(&tx, lesson)?.is_some_and(|stop| observation.trial.observed_at <= stop) {
            return Err(reject(
                "take a fresh measurement after suspension or withdrawal",
            ));
        }
        let entry = Entry {
            id: id.clone(),
            recorded_at: now,
            evidence: observation,
            approval: None,
            suspension: None,
        };
        entry.validate()?;
        tx.execute(
            "INSERT INTO trials(lesson,id,state,expiry,body) VALUES(?1,?2,'recorded',?3,?4)",
            params![
                entry.evidence.trial.lesson,
                id,
                entry.expires_at().timestamp_micros(),
                serde_json::to_string(&entry)?
            ],
        )
        .map_err(database)?;
        tx.commit().map_err(database)?;
        Ok(id)
    }

    /// Persist the stop before starting an uncertain replay. No prior text is
    /// erased or automatically reinstated. Approval requires a new observation.
    pub fn suspend(
        &mut self,
        lesson: &str,
        expected: &str,
        by: &str,
        reason: &str,
    ) -> TreeRingResult<()> {
        let tx = self
            .db
            .transaction_with_behavior(TransactionBehavior::Immediate)
            .map_err(database)?;
        let now = Utc::now();
        let mut item = lookup(&tx, lesson, None, now)?
            .and_then(|r| r.entry)
            .filter(|e| e.id == expected)
            .ok_or_else(|| reject("suspension requires the current, retained attempt"))?;
        if let Some(stop) = &item.suspension {
            if stop.by != by || stop.reason != reason {
                return Err(reject("already suspended by a different request"));
            }
        } else {
            item.suspension = Some(Suspension {
                by: by.into(),
                at: now,
                reason: reason.into(),
            });
            item.validate()?;
            set_cutoff(&tx, lesson, now)?;
            tx.execute(
                "UPDATE trials SET body=?1 WHERE id=?2",
                params![serde_json::to_string(&item)?, expected],
            )
            .map_err(database)?;
        }
        tx.commit().map_err(database)?;
        Ok(())
    }

    /// Approval is conditional on the exact visible attempt. The caller checks
    /// the clean tested commit, host and evidence digest before this operation.
    pub fn approve(
        &mut self,
        lesson: &str,
        expected: &str,
        reviewer: &str,
        contrast: Option<String>,
    ) -> TreeRingResult<()> {
        label(reviewer)?;
        let tx = self
            .db
            .transaction_with_behavior(TransactionBehavior::Immediate)
            .map_err(database)?;
        let now = Utc::now();
        let mut item = lookup(&tx, lesson, None, now)?
            .and_then(|r| r.entry)
            .filter(|e| {
                e.id == expected && e.approval.is_none() && e.time_status(now) == Status::Ready
            })
            .ok_or_else(|| reject("requires a current unreviewed observation"))?;
        if cutoff(&tx, lesson)?.is_some_and(|stop| item.evidence.trial.observed_at <= stop) {
            return Err(reject("this result predates a safety stop"));
        }
        if let Some(id) = contrast.as_deref() {
            let older = lookup(&tx, lesson, Some(id), now)?.and_then(|r| r.entry);
            if !older.is_some_and(|e| item.supports_contrast(&e, now)) {
                return Err(reject(
                    "contrast must be a live contrary result for this same check",
                ));
            }
        }
        item.approval = Some(Review {
            by: reviewer.into(),
            at: now,
            contrast,
        });
        item.validate()?;
        tx.execute(
            "UPDATE trials SET body=?1 WHERE id=?2",
            params![serde_json::to_string(&item)?, expected],
        )
        .map_err(database)?;
        tx.commit().map_err(database)?;
        Ok(())
    }

    pub fn snapshot(&self, lesson: &str) -> TreeRingResult<Option<Snapshot>> {
        let tx = self.db.unchecked_transaction().map_err(database)?;
        let out = snapshot(&tx, lesson, Utc::now())?;
        tx.commit().map_err(database)?;
        Ok(out)
    }

    pub fn scan(&self) -> TreeRingResult<Vec<Snapshot>> {
        let tx = self.db.unchecked_transaction().map_err(database)?;
        let now = Utc::now();
        let mut items = Vec::new();
        {
            let mut keys = tx
                .prepare("SELECT DISTINCT lesson FROM trials ORDER BY lesson LIMIT ?1")
                .map_err(database)?;
            let values = keys
                .query_map([MAX_SERIES + 1], |r| r.get::<_, String>(0))
                .map_err(database)?;
            for k in values {
                if items.len() == MAX_SERIES {
                    return Err(reject(
                        "too many lessons for one scan, request a single key",
                    ));
                }
                if let Some(view) = snapshot(&tx, &k.map_err(database)?, now)? {
                    items.push(view)
                }
            }
        }
        tx.commit().map_err(database)?;
        Ok(items)
    }

    pub fn history(&self, lesson: &str) -> TreeRingResult<Vec<Row>> {
        label(lesson)?;
        let mut statement=self.db.prepare("SELECT lesson,id,state,expiry,body FROM trials WHERE lesson=?1 ORDER BY serial DESC LIMIT ?2").map_err(database)?;
        let rows = statement
            .query_map(params![lesson, MAX_HISTORY + 1], stored)
            .map_err(database)?;
        let now = Utc::now();
        let mut history = Vec::new();
        for row in rows {
            if history.len() == MAX_HISTORY {
                return Err(reject("over 512 history entries, narrow the series"));
            }
            history.push(decode(row.map_err(database)?, now)?)
        }
        Ok(history)
    }

    /// Clear all evidence and retain only a new per-key withdrawal marker.
    pub fn withdraw(&mut self, lesson: &str, expected: &str) -> TreeRingResult<String> {
        let tx = self
            .db
            .transaction_with_behavior(TransactionBehavior::Immediate)
            .map_err(database)?;
        let row = lookup(&tx, lesson, None, Utc::now())?.ok_or_else(|| reject("unknown lesson"))?;
        if row.id != expected || row.state == Status::Withdrawn {
            return Err(reject("withdrawal requires the current head"));
        }
        let id = digest(Uuid::new_v4().as_bytes());
        set_cutoff(&tx, lesson, Utc::now())?;
        tx.execute("DELETE FROM trials WHERE lesson=?1", [lesson])
            .map_err(database)?;
        tx.execute(
            "INSERT INTO trials(lesson,id,state) VALUES(?1,?2,'withdrawn')",
            params![lesson, id],
        )
        .map_err(database)?;
        tx.commit().map_err(database)?;
        Ok(id)
    }

    /// Expiry is checked on reads even if cleanup has never run. Preserve the
    /// key and ID so deletion cannot expose an older successful observation.
    pub fn prune(&mut self, apply: bool) -> TreeRingResult<usize> {
        let now = Utc::now().timestamp_micros();
        if apply {
            self.db
                .execute(
                    "UPDATE trials SET body=NULL,expiry=NULL,state='expired' WHERE expiry<=?1",
                    [now],
                )
                .map_err(database)
        } else {
            self.db
                .query_row(
                    "SELECT count(*) FROM trials WHERE expiry<=?1",
                    [now],
                    |row| row.get(0),
                )
                .map_err(database)
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use std::sync::{Arc, Barrier};
    use tempfile::NamedTempFile;
    use tree_ring_memory_core::lessons::{Basis, Manifest, Outcome, Trial};

    fn observation() -> Observation {
        Observation {
            probe: "f".repeat(64),
            measurement: "test".into(),
            trial: Trial {
                lesson: "owner".into(),
                previous: None,
                by: "operator".into(),
                revision: "1".repeat(40),
                observed_at: Utc::now(),
                host_revision: None,
                watch: vec!["AGENTS.md".into()],
                check: "owner".into(),
                receipt: "3".repeat(64),
                source: "owner edit acceptance probe".into(),
                outcome: Outcome::Worked,
                tried: "Insert text before the marker".into(),
                observed: "Owner text intact".into(),
                why: None,
                basis: Basis::Unknown,
                guidance: Some("Probe a new root separately".into()),
                review_days: 3,
                retain_days: 5,
            },
            inputs: Manifest::from([(
                "AGENTS.md".into(),
                Some(format!("100644 {}", "4".repeat(40))),
            )]),
        }
    }
    fn new() -> (NamedTempFile, Ledger) {
        let f = NamedTempFile::new().unwrap();
        let db = Ledger::initialize(f.path(), &"a".repeat(64)).unwrap();
        (f, db)
    }

    #[test]
    fn duplicate_delivery_preserves_time_and_a_racing_successor_loses() {
        let (file, mut db) = new();
        let e = observation();
        let id = db.record(e.clone()).unwrap();
        let before = db.history("owner").unwrap()[0].entry.clone();
        assert_eq!(db.record(e.clone()).unwrap(), id);
        assert_eq!(db.history("owner").unwrap()[0].entry, before);
        let barrier = Arc::new(Barrier::new(2));
        let threads: Vec<_> = ["worker-a", "worker-b"]
            .into_iter()
            .map(|by| {
                let start = barrier.clone();
                let path = file.path().to_owned();
                let mut next = e.clone();
                next.trial.previous = Some(id.clone());
                next.trial.by = by.into();
                std::thread::spawn(move || {
                    let mut writer = Ledger::open(&path, &"a".repeat(64), true).unwrap();
                    start.wait();
                    writer.record(next).is_ok()
                })
            })
            .collect();
        assert_eq!(
            threads
                .into_iter()
                .map(|t| t.join().unwrap() as usize)
                .sum::<usize>(),
            1
        );
        assert_eq!(db.history("owner").unwrap().len(), 2);
        assert!(db.record(e).is_err());
        assert!(db.approve("owner", &id, "review", None).is_err());
        assert!(db.withdraw("owner", &id).is_err());
    }

    #[test]
    fn expired_head_cannot_resurrect_an_older_approved_attempt() {
        let (_file, mut db) = new();
        let mut e = observation();
        let id = db.record(e.clone()).unwrap();
        db.approve("owner", &id, "review", None).unwrap();
        e.trial.previous = Some(id);
        e.trial.observed_at -= chrono::Duration::days(9);
        let expired = db.record(e).unwrap();
        assert_eq!(db.prune(false).unwrap(), 1);
        assert_eq!(db.prune(true).unwrap(), 1);
        assert_eq!(db.prune(true).unwrap(), 0);
        let head = db.snapshot("owner").unwrap().unwrap().head;
        assert_eq!(head.id, expired);
        assert_eq!(head.state, Status::Expired);
        assert!(head.entry.is_none());
        assert!(db.approve("owner", &expired, "review", None).is_err());
        assert_eq!(db.history("owner").unwrap().len(), 2);
    }

    #[test]
    fn withdrawal_clears_series_and_rejects_a_replayed_creation() {
        let (f, mut db) = new();
        let e = observation();
        let id = db.record(e.clone()).unwrap();
        assert!(Ledger::open(f.path(), &"f".repeat(64), false).is_err());
        assert!(Ledger::open(f.path(), &"a".repeat(64), false)
            .unwrap()
            .withdraw("owner", &id)
            .is_err());
        let marker = db.withdraw("owner", &id).unwrap();
        assert!(db.record(e.clone()).is_err());
        let view = db.scan().unwrap();
        assert!(view[0].head.entry.is_none());
        assert_eq!(view[0].head.state, Status::Withdrawn);
        assert_eq!(view[0].head.id, marker);
        let bytes = std::fs::read(f.path()).unwrap();
        assert!(!String::from_utf8_lossy(&bytes).contains("Owner text intact"));
    }

    #[test]
    fn compare_only_a_live_opposite_outcome_of_the_same_check() {
        let (_f, mut db) = new();
        let mut e = observation();
        let earlier = db.record(e.clone()).unwrap();
        e.trial.previous = Some(earlier.clone());
        let next = db.record(e.clone()).unwrap();
        assert!(db
            .approve("owner", &next, "review", Some(earlier.clone()))
            .is_err());
        e.trial.previous = Some(next.clone());
        e.trial.outcome = Outcome::Failed;
        let failed = db.record(e).unwrap();
        db.approve("owner", &failed, "review", Some(earlier.clone()))
            .unwrap();
        let v = db.snapshot("owner").unwrap().unwrap();
        assert_eq!(v.contrast.unwrap().id, earlier);
        assert_eq!(
            v.head.entry.unwrap().evidence.trial.outcome,
            Outcome::Failed
        );
        assert!(db.approve("owner", &failed, "new-review", None).is_err());
    }

    #[test]
    fn large_ledgers_reject_incomplete_listing_and_keep_exact_lookup_available() {
        let (_file, db) = new();
        let insert = |lesson: &str, n: usize| {
            db.db
                .execute(
                    "INSERT INTO trials(lesson,id,state) VALUES(?1,printf('%064x',?2),'expired')",
                    params![lesson, n],
                )
                .unwrap();
        };
        for n in 1..=MAX_SERIES {
            insert(&format!("key-{n}"), n);
        }
        assert_eq!(db.scan().unwrap().len(), MAX_SERIES);
        for n in 1..=MAX_HISTORY {
            insert("another", MAX_SERIES + n);
        }
        assert!(db.scan().is_err());
        assert_eq!(db.history("another").unwrap().len(), MAX_HISTORY);
        let total = MAX_SERIES + MAX_HISTORY + 1;
        insert("another", total);
        assert!(db.history("another").is_err());
        let head = db.snapshot("another").unwrap().unwrap().head;
        assert_eq!(head.id, format!("{total:064x}"));
        assert_eq!(head.state, Status::Expired);
        assert!(head.entry.is_none());
    }

    #[test]
    fn suspension_cannot_be_bypassed_by_a_later_backfill_or_expired_body() {
        let (_file, mut db) = new();
        let first = observation();
        let origin = db.record(first.clone()).unwrap();
        db.suspend("owner", &origin, "operator", "safety").unwrap();
        let mut candidate = observation();
        candidate.trial.previous = Some(origin.clone());
        let current = db.record(candidate).unwrap();
        let mut stale = first.clone();
        stale.trial.previous = Some(current.clone());
        assert!(
            db.record(stale.clone()).is_err(),
            "a pre-stop proof must not replace a fresh recheck"
        );
        db.approve("owner", &current, "reviewer", None).unwrap();
        // Simulate removal of an expired payload, without changing the trusted clock.
        db.db
            .execute(
                "UPDATE trials SET body=NULL,expiry=NULL,state='expired' WHERE id=?1",
                [origin],
            )
            .unwrap();
        assert!(db.record(stale).is_err());
        let marker = db.withdraw("owner", &current).unwrap();
        assert_eq!(db.snapshot("owner").unwrap().unwrap().head.id, marker);
        let mut replay = first;
        replay.trial.previous = Some(marker.clone());
        assert!(db.record(replay).is_err());
        let mut new = observation();
        new.trial.previous = Some(marker);
        assert!(db.record(new).is_ok());
    }

    #[test]
    fn upgrade_is_explicit_checkout_specific_and_rejects_missing_cutoffs() {
        let key = "b".repeat(64);
        for marker in [false, true] {
            let f = NamedTempFile::new().unwrap();
            let old = connect(f.path(), true).unwrap();
            old.execute_batch(&SCHEMA.replace("CHECK(version=2)", "CHECK(version=1)"))
                .unwrap();
            old.execute("INSERT INTO binding VALUES(1,?1)", [&key])
                .unwrap();
            if marker {
                old.execute(
                    "INSERT INTO trials(lesson,id,state) VALUES('owner',?1,'expired')",
                    ["f".repeat(64)],
                )
                .unwrap();
            }
            drop(old);
            assert!(Ledger::open(f.path(), &key, true).is_err());
            assert!(Ledger::upgrade_v1(f.path(), &"a".repeat(64)).is_err());
            assert_eq!(Ledger::upgrade_v1(f.path(), &key).is_ok(), !marker);
            assert!(Ledger::upgrade_v1(f.path(), &key).is_err());
            assert_eq!(Ledger::open(f.path(), &key, false).is_ok(), !marker);
            let db = connect(f.path(), false).unwrap();
            let version: u16 = db
                .query_row("SELECT version FROM binding", [], |row| row.get(0))
                .unwrap();
            assert_eq!(version, if marker { 1 } else { 2 });
        }
    }
}
