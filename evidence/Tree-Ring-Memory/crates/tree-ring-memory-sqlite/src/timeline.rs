use crate::{
    policy, schema, search, sqlite_error_from_rusqlite, write, MemoryRetriever, SQLiteMemoryStore,
    SQLITE_SCHEMA_VERSION, TIMELINE_SCHEMA_VERSION,
};
use chrono::Utc;
use rusqlite::params;
use std::time::Duration;
use tree_ring_memory_core::{
    timeline::{self, Packet, Query, Status, EPISODE},
    TreeRingError, TreeRingResult,
};

pub(crate) fn require_format(db: &rusqlite::Connection) -> TreeRingResult<()> {
    if schema::ensure_supported_schema_version(db)? != TIMELINE_SCHEMA_VERSION {
        return Err(TreeRingError::Validation("timeline disabled. Stop older readers and run tree-ring timeline enable on a disposable or backed-up store first".into()));
    }
    Ok(())
}

impl SQLiteMemoryStore {
    /// Offline store-format change. A v3 reader could otherwise display a
    /// statement without checking its applicability or review deadline.
    pub fn set_timeline_enabled(&mut self, enabled: bool) -> TreeRingResult<i64> {
        let context = self.write_context.clone();
        write::retry_locked(|| {
            let tx = self
                .connection
                .transaction_with_behavior(rusqlite::TransactionBehavior::Immediate)
                .map_err(sqlite_error_from_rusqlite)?;
            let operation = if enabled {
                "timeline_enable"
            } else {
                "timeline_disable"
            };
            if let policy::AuthorizationOutcome::Denied(e) =
                policy::authorize_coordinator_action(&tx, &context, operation, None)?
            {
                tx.commit().map_err(sqlite_error_from_rusqlite)?;
                return Err(e);
            }
            let previous = schema::ensure_supported_schema_version(&tx)?;
            let next = if enabled {
                TIMELINE_SCHEMA_VERSION
            } else {
                SQLITE_SCHEMA_VERSION
            };
            if previous != next {
                if enabled {
                    // Keep the event type literal in sync with the partial
                    // index in the lookup so SQLite can use it.
                    tx.execute_batch(&format!(
                        "CREATE INDEX tree_ring_episode_v1_key ON memories(
                        project,scope,json_extract(tags_json,'$[0]'),agent_profile
                    ) WHERE event_type='{EPISODE}'"
                    ))
                    .map_err(sqlite_error_from_rusqlite)?;
                } else {
                    let remaining: bool = tx
                        .query_row(
                            "SELECT EXISTS(SELECT 1 FROM memories WHERE event_type=?1)",
                            [EPISODE],
                            |row| row.get(0),
                        )
                        .map_err(sqlite_error_from_rusqlite)?;
                    if remaining {
                        return Err(TreeRingError::Validation("dated observations remain, including possibly retired records. No changes made".into()));
                    }
                    tx.execute_batch("DROP INDEX tree_ring_episode_v1_key")
                        .map_err(sqlite_error_from_rusqlite)?;
                }
                tx.pragma_update(None, "user_version", next)
                    .map_err(sqlite_error_from_rusqlite)?;
            }
            tx.commit().map_err(sqlite_error_from_rusqlite)?;
            Ok(next)
        })
    }
}

/// Exactly one partition. Shared project observations are an explicit choice,
/// never a fallback for a missing or restricted agent observation.
pub struct TimelineKey<'a> {
    pub project: &'a str,
    pub agent_profile: &'a str,
    pub shared: bool,
    pub topic: &'a str,
}

impl MemoryRetriever<'_> {
    pub fn read_timeline(&self, key: &TimelineKey<'_>, query: Query) -> TreeRingResult<Packet> {
        require_format(&self.store.connection)?;
        timeline::validate_key(key.topic, key.project, key.agent_profile)?;
        self.with_recall_timeout(Duration::from_secs(3), |_| {
            // Collect all surviving observations for this key in one snapshot.
            // Never return a plausible answer based on a truncated candidate set.
            const MAX_ROWS: usize = 512;
            let scope = if key.shared { "project" } else { "agent" };
            let sql = format!(
                "SELECT raw_json FROM memories WHERE project=?1 AND scope=?2
                AND (?2='project' OR agent_profile=?3) AND event_type='{EPISODE}'
                AND sensitivity='normal' AND superseded_by IS NULL {}
                AND json_extract(tags_json,'$[0]')=?4 LIMIT ?5",
                search::CURRENT
            );
            let mut statement = self
                .store
                .connection
                .prepare(&sql)
                .map_err(sqlite_error_from_rusqlite)?;
            let rows = statement
                .query_map(
                    params![
                        key.project,
                        scope,
                        key.agent_profile,
                        key.topic,
                        MAX_ROWS + 1
                    ],
                    search::event_from_row,
                )
                .map_err(sqlite_error_from_rusqlite)?;
            let events = search::collect_rows(rows)?;
            if events.len() > MAX_ROWS {
                return Ok(Packet::withheld(Status::Incomplete));
            }
            timeline::resolve(&events, query, Utc::now())
        })
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::{SQLiteMemoryStore, SessionRecallScope};
    use chrono::Duration as Days;
    use tree_ring_memory_core::{timeline::Window, MemoryEvent};

    fn episode(offset: i64) -> MemoryEvent {
        let now = Utc::now();
        let mut e = MemoryEvent::new("Monday", "observation").unwrap();
        e.event_type = EPISODE.into();
        e.scope = "agent".into();
        e.project = Some("atlas".into());
        e.agent_profile = Some("a0lite".into());
        e.tags = vec!["digest".into()];
        e.operation_id = Some(e.id.clone());
        e.source.ref_ = "agenda".into();
        e.created_at = (now - Days::days(60)).to_rfc3339();
        e.retention = "forget_after_date".into();
        e.expires_at = Some((now + Days::days(offset)).to_rfc3339());
        e.details = serde_json::to_string(&Window {
            valid_from: now - Days::days(60),
            valid_until: now - Days::days(10),
            review_at: now + Days::days(offset - 1),
        })
        .unwrap();
        e.validated().unwrap()
    }
    fn key() -> TimelineKey<'static> {
        TimelineKey {
            project: "atlas",
            agent_profile: "a0lite",
            shared: false,
            topic: "digest",
        }
    }
    fn query() -> Query {
        let now = Utc::now();
        Query {
            at: now - Days::days(20),
            compare_to: None,
            known_by: now - Days::days(15),
            max_bytes: 1000,
        }
    }

    #[test]
    fn expiry_applies_before_maintenance_even_for_historical_queries() {
        let temp = tempfile::tempdir().unwrap();
        let mut db = SQLiteMemoryStore::open(temp.path().join("memory.sqlite")).unwrap();
        db.set_timeline_enabled(true).unwrap();
        let expired = episode(-1);
        db.put(&expired).unwrap();
        let p = MemoryRetriever::new(&db)
            .read_timeline(&key(), query())
            .unwrap();
        assert_eq!(p.status, Status::NoEvidence);
        assert!(db.get(&expired.id).unwrap().is_some());
        assert_eq!(db.lifecycle(Some("atlas"), true).unwrap().deleted, 1);
        assert!(db.get(&expired.id).unwrap().is_none());
        let dated = episode(7);
        db.put(&dated).unwrap();
        let r = MemoryRetriever::new(&db);
        assert_eq!(
            r.read_timeline(&key(), query()).unwrap().status,
            Status::Ready
        );
        let scope = SessionRecallScope {
            project: "atlas",
            project_alias: None,
            agent_profile: "a0lite",
            workflow_id: "job",
            session_id: "next",
        };
        for q in [None, Some("Monday")] {
            assert!(r
                .recall_for_session_timeout(q, &scope, 5, Duration::from_secs(2))
                .unwrap()
                .is_empty());
        }
    }

    #[test]
    fn dated_rows_are_inventory_only_on_blank_and_historical_keyword_searches() {
        let temp = tempfile::tempdir().unwrap();
        let mut db = SQLiteMemoryStore::open(temp.path().join("memory.sqlite")).unwrap();
        db.set_timeline_enabled(true).unwrap();
        let observation = episode(7);
        db.put(&observation).unwrap();
        let note = MemoryEvent::new("Monday", "lesson").unwrap();
        db.put(&note).unwrap();
        for history in [false, true] {
            assert_eq!(db.list_all(history).unwrap().len(), 2);
            let visible = MemoryRetriever::new(&db)
                .recall_with_options(
                    "Monday",
                    &crate::RecallOptions {
                        include_superseded: history,
                        ..Default::default()
                    },
                )
                .unwrap();
            assert_eq!(visible.len(), 1);
            assert_eq!(visible[0].memory.id, note.id);
            for text in ["", "Monday"] {
                let results = db.search_text(text, history).unwrap();
                assert_eq!(results.as_slice(), std::slice::from_ref(&note));
            }
        }
    }

    #[test]
    fn candidate_overflow_refuses_partial_resolution_after_owner_filtering() {
        let temp = tempfile::tempdir().unwrap();
        let mut db = SQLiteMemoryStore::open(temp.path().join("memory.sqlite")).unwrap();
        db.set_timeline_enabled(true).unwrap();
        let mut records = Vec::new();
        for i in 0..513 {
            let mut e = episode(30);
            e.agent_profile = Some("peer".into());
            e.operation_id = Some(i.to_string());
            records.push(e);
        }
        db.put_many(&records).unwrap();
        db.put(&episode(30)).unwrap();
        let r = MemoryRetriever::new(&db);
        let other = TimelineKey {
            agent_profile: "peer",
            ..key()
        };
        assert_eq!(
            r.read_timeline(&key(), query()).unwrap().status,
            Status::Ready
        );
        let p = r.read_timeline(&other, query()).unwrap();
        assert_eq!(p.status, Status::Incomplete);
        assert!(p.context.is_empty());
    }
}
