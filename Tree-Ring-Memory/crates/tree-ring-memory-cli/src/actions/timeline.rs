//! Opt-in operator commands. No changes to host hooks, their capture authority,
//! the startup budget or the proof carried by a host receipt.
use super::{
    remember::{store_event_idempotently, RememberReport},
    ActionResult,
};
use chrono::{DateTime, Utc};
use tree_ring_memory_core::{
    timeline::{Packet, Query, Window, EPISODE, MAX_CONTEXT_BYTES},
    MemoryEvent,
};
use tree_ring_memory_sqlite::{MemoryRetriever, SQLiteMemoryStore, TimelineKey};

#[derive(Debug, clap::Args)]
pub struct Key {
    /// Stable, exact subject within one project and scope.
    topic: String,
    #[arg(long)]
    project: String,
    #[arg(long)]
    pub agent_profile: String,
    /// Choose the project partition instead of this agent's private series.
    #[arg(long)]
    shared: bool,
}

#[derive(Debug, clap::Args)]
pub struct Record {
    #[command(flatten)]
    pub key: Key,
    /// A single observation, at most 512 UTF-8 bytes.
    summary: String,
    /// Inclusive start of the period described (RFC 3339).
    #[arg(long)]
    valid_from: DateTime<Utc>,
    /// Exclusive end of the period described (RFC 3339).
    #[arg(long)]
    valid_until: DateTime<Utc>,
    /// Stop disclosing until reviewed and replaced (RFC 3339).
    #[arg(long)]
    review_at: DateTime<Utc>,
    /// Stop recall and make eligible for expiry maintenance (RFC 3339).
    #[arg(long)]
    expires_at: DateTime<Utc>,
    #[arg(long)]
    source_ref: String,
    #[arg(long)]
    operation_id: String,
}

#[derive(Debug, clap::Args)]
pub struct Read {
    #[command(flatten)]
    key: Key,
    /// Which instant the evidence should describe (RFC 3339).
    #[arg(long)]
    at: DateTime<Utc>,
    /// Optionally compare to a later instant at the same cutoff and byte budget.
    #[arg(long)]
    compare_to: Option<DateTime<Utc>>,
    /// Only surviving observations recorded by this instant. Defaults to now.
    #[arg(long)]
    known_by: Option<DateTime<Utc>>,
    /// Budget for the whole decoded context field, including provenance.
    #[arg(long,default_value_t=MAX_CONTEXT_BYTES)]
    max_bytes: usize,
}

#[derive(Debug, clap::Subcommand)]
pub enum Timeline {
    /// Offline opt-in. Older binaries cannot reopen this store. Close them first.
    Enable,
    /// Return a store to v3 only if no dated observations remain. Deletes nothing.
    Disable,
    /// Record one bounded observation, agent-scoped unless --shared.
    Record(Record),
    /// Read one time or compare two times in the same topic and scope.
    Read(Read),
}

pub fn record(store: &mut SQLiteMemoryStore, request: Record) -> ActionResult<RememberReport> {
    let mut event = MemoryEvent::new(request.summary, "observation").map_err(|e| e.to_string())?;
    event.event_type = EPISODE.into();
    event.scope = if request.key.shared {
        "project".into()
    } else {
        "agent".into()
    };
    event.project = Some(request.key.project);
    event.agent_profile = Some(request.key.agent_profile);
    event.operation_id = Some(request.operation_id);
    event.tags = vec![request.key.topic];
    event.details = serde_json::to_string(&Window {
        valid_from: request.valid_from,
        valid_until: request.valid_until,
        review_at: request.review_at,
    })
    .map_err(|e| e.to_string())?;
    event.retention = "forget_after_date".into();
    event.expires_at = Some(request.expires_at.to_rfc3339());
    event.source.ref_ = request.source_ref;
    event.validate().map_err(|e| e.to_string())?;
    let (memory, created) = store_event_idempotently(store, &event)?;
    Ok(RememberReport { memory, created })
}

pub fn read(store: &SQLiteMemoryStore, request: &Read) -> ActionResult<Packet> {
    let key = TimelineKey {
        project: &request.key.project,
        agent_profile: &request.key.agent_profile,
        shared: request.key.shared,
        topic: &request.key.topic,
    };
    let query = Query {
        at: request.at,
        compare_to: request.compare_to,
        known_by: request.known_by.unwrap_or_else(Utc::now),
        max_bytes: request.max_bytes,
    };
    MemoryRetriever::new(store)
        .read_timeline(&key, query)
        .map_err(|e| e.to_string())
}
