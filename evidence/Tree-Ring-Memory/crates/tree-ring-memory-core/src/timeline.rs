//! Bounded, exact-key observations. A semantic match may suggest a topic. It
//! cannot decide when a claim held or authorize its disclosure.
use crate::{MemoryEvent, SensitivityGuard, TreeRingError, TreeRingResult};
use chrono::{DateTime, Utc};
use serde::{Deserialize, Serialize};

/// Uses existing portable fields. No new store or opaque vector payload.
pub const EPISODE: &str = "tree-ring.episode.v1";
pub const MAX_CONTEXT_BYTES: usize = 6000;

#[derive(Debug, Clone, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct Window {
    pub valid_from: DateTime<Utc>,
    pub valid_until: DateTime<Utc>,
    pub review_at: DateTime<Utc>,
}

fn invalid(s: &str) -> TreeRingError {
    TreeRingError::Validation(s.into())
}

pub fn validate_key(topic: &str, project: &str, actor: &str) -> TreeRingResult<()> {
    if topic.is_empty()
        || topic.len() > 96
        || !topic.starts_with(|ch: char| ch.is_ascii_alphanumeric())
        || !topic
            .bytes()
            .all(|b| b.is_ascii_alphanumeric() || b"._-".contains(&b))
    {
        return Err(invalid("use a topic of 1–96 ASCII letters, digits, dots, underscores or hyphens, starting with a letter or digit"));
    }
    if [project, actor]
        .into_iter()
        .any(|s| s.trim().is_empty() || s.chars().count() > 256 || s.chars().any(char::is_control))
    {
        return Err(invalid("a project and agent profile are required"));
    }
    if SensitivityGuard::default().detect_text_sensitivity([topic, project, actor])? != "normal" {
        return Err(invalid("timeline requires a normal-sensitivity key"));
    }
    Ok(())
}

fn parse(text: &str) -> TreeRingResult<DateTime<Utc>> {
    DateTime::parse_from_rfc3339(text)
        .map(|t| t.to_utc())
        .map_err(|_| invalid("timeline timestamps require RFC 3339 with a time zone"))
}

struct Checked {
    window: Window,
    recorded: DateTime<Utc>,
    expiry: DateTime<Utc>,
}

/// Recheck the portable observation after imports as well as on creation.
/// A legacy record with an unrelated event type cannot become an observation.
fn check(e: &MemoryEvent) -> TreeRingResult<Checked> {
    let [topic] = e.tags.as_slice() else {
        return Err(invalid("one exact topic is required"));
    };
    validate_key(
        topic,
        e.project.as_deref().unwrap_or_default(),
        e.agent_profile.as_deref().unwrap_or_default(),
    )?;
    let normal = SensitivityGuard::default().detect_memory_event_sensitivity(e)? == "normal";
    if e.event_type != EPISODE
        || !matches!(e.scope.as_str(), "agent" | "project")
        || e.sensitivity != "normal"
        || !normal
        || e.retention != "forget_after_date"
        || e.operation_id.is_none()
        || e.source.ref_.trim().is_empty()
        || e.source.ref_.len() > 256
        || e.source.ref_.chars().any(char::is_control)
        || e.id.trim().is_empty()
        || e.id.len() > 256
        || e.id.chars().any(char::is_control)
        || e.summary.trim().is_empty()
        || e.summary == "[REDACTED]"
        || e.summary.len() > 512
        || e.summary.chars().any(char::is_control)
    {
        return Err(invalid("timeline requires a normal-sensitivity observation, a single line of up to 512 bytes and a source of up to 256 bytes"));
    }
    let window: Window =
        serde_json::from_str(&e.details).map_err(|_| invalid("invalid timeline window"))?;
    let expiry = parse(e.expires_at.as_deref().unwrap_or_default())?;
    let recorded = parse(&e.created_at)?;
    if window.valid_from >= window.valid_until
        || recorded >= window.review_at
        || window.review_at > expiry
    {
        return Err(invalid(
            "require valid-from < valid-until and recorded time < review-at <= expires-at",
        ));
    }
    Ok(Checked {
        window,
        recorded,
        expiry,
    })
}

/// Accept only well-formed typed events at a normal write boundary.
pub fn validate_observation(e: &MemoryEvent) -> TreeRingResult<()> {
    check(e).map(|_| ())
}

#[derive(Debug, Clone, Copy)]
pub struct Query {
    pub at: DateTime<Utc>,
    /// Optional later endpoint in the same series, snapshot and knowledge horizon.
    pub compare_to: Option<DateTime<Utc>>,
    pub known_by: DateTime<Utc>,
    pub max_bytes: usize,
}

#[derive(Debug, Clone, Copy, PartialEq, Eq, Serialize)]
#[serde(rename_all = "snake_case")]
pub enum Status {
    Ready,
    NoEvidence,
    Conflict,
    NeedsReview,
    OverBudget,
    Incomplete,
}

#[derive(Debug, Serialize)]
pub struct Packet {
    pub status: Status,
    pub used_bytes: usize,
    pub context: String,
}

impl Packet {
    pub fn withheld(status: Status) -> Self {
        Self {
            status,
            used_bytes: 0,
            context: String::new(),
        }
    }
}

#[derive(Serialize)]
struct Evidence<'a> {
    id: &'a str,
    project: &'a str,
    scope: &'a str,
    topic: &'a str,
    source_ref: &'a str,
    recorded_at: DateTime<Utc>,
    #[serde(flatten)]
    window: Window,
    expires_at: DateTime<Utc>,
    summary: &'a str,
}

enum Finding<'a> {
    Admissible(Evidence<'a>),
    Withheld(Status),
}

#[derive(Serialize)]
struct Point {
    at: DateTime<Utc>,
    source_index: usize,
}

#[derive(Serialize)]
struct Comparison<'a> {
    known_by: String,
    points: [Point; 2],
    sources: Vec<Evidence<'a>>,
}

fn select(
    records: &[MemoryEvent],
    at: DateTime<Utc>,
    known_by: DateTime<Utc>,
    now: DateTime<Utc>,
) -> TreeRingResult<Finding<'_>> {
    let mut candidate = None;
    let mut conflict = false;
    for e in records {
        if e.superseded_by.is_some() || e.event_type != EPISODE || e.sensitivity != "normal" {
            continue;
        }
        let Checked {
            window,
            recorded,
            expiry,
        } = check(e)?;
        if expiry <= now
            || recorded > known_by
            || at < window.valid_from
            || at >= window.valid_until
        {
            continue;
        }
        if e.review.needs_review || window.review_at <= now {
            return Ok(Finding::Withheld(Status::NeedsReview));
        }
        // Two live observations must be reconciled explicitly. Votes, recency
        // or similarity cannot override a contradiction or an ambiguous copy.
        conflict |= candidate.is_some();
        candidate = Some((e, window, recorded, expiry));
    }
    if conflict {
        return Ok(Finding::Withheld(Status::Conflict));
    }
    let Some((e, window, recorded, expiry)) = candidate else {
        return Ok(Finding::Withheld(Status::NoEvidence));
    };
    Ok(Finding::Admissible(Evidence {
        id: &e.id,
        project: e.project.as_deref().unwrap_or_default(),
        scope: &e.scope,
        topic: &e.tags[0],
        source_ref: &e.source.ref_,
        recorded_at: recorded,
        window,
        expires_at: expiry,
        summary: &e.summary,
    }))
}

/// Read only a complete, already scope-filtered series. The caller owns access
/// control and supplies the real clock, never the model or the requested date.
/// A comparison uses two instants from the same snapshot. It makes no claim
/// about events in between, continuity, the meaning of a change or its cause.
pub fn resolve(
    records: &[MemoryEvent],
    query: Query,
    now: DateTime<Utc>,
) -> TreeRingResult<Packet> {
    if query.known_by > now || query.max_bytes > MAX_CONTEXT_BYTES {
        return Err(invalid(
            "known-by must not be in the future and the budget cannot exceed 6000 bytes",
        ));
    }
    if query.compare_to.is_some_and(|later| later <= query.at) {
        return Err(invalid("compare-to must be strictly later than at"));
    }
    let before = match select(records, query.at, query.known_by, now)? {
        Finding::Withheld(status) => return Ok(Packet::withheld(status)),
        Finding::Admissible(ev) => ev,
    };
    let context = if let Some(later) = query.compare_to {
        let after = match select(records, later, query.known_by, now)? {
            Finding::Withheld(status) => return Ok(Packet::withheld(status)),
            Finding::Admissible(ev) => ev,
        };
        let mut sources = vec![before];
        if after.id != sources[0].id {
            sources.push(after);
        }
        let points = [
            Point {
                at: query.at,
                source_index: 0,
            },
            Point {
                at: later,
                source_index: sources.len() - 1,
            },
        ];
        // Give the cutoff a stable width even when the clock resolution varies.
        let known_by = query
            .known_by
            .to_rfc3339_opts(chrono::SecondsFormat::Nanos, true);
        serde_json::to_string(&Comparison {
            known_by,
            points,
            sources,
        })?
    } else {
        serde_json::to_string(&before)?
    };
    if context.len() > query.max_bytes {
        return Ok(Packet::withheld(Status::OverBudget));
    }
    Ok(Packet {
        status: Status::Ready,
        used_bytes: context.len(),
        context,
    })
}

/// A reviewed correction replaces one assertion in its entirety. It cannot
/// silently change subjects or turn a normal note into a dated observation.
pub fn compatible_correction(a: &MemoryEvent, b: &MemoryEvent) -> bool {
    match (a.event_type.as_str(), b.event_type.as_str()) {
        (EPISODE, EPISODE) => a.tags == b.tags && check(a).is_ok() && check(b).is_ok(),
        (EPISODE, _) | (_, EPISODE) => false,
        _ => true,
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    fn day(d: u32) -> DateTime<Utc> {
        parse(&format!("2026-01-{d:02}T00:00:00Z")).unwrap()
    }
    fn episode() -> MemoryEvent {
        let mut e = MemoryEvent::new("Route via Riga", "observation").unwrap();
        e.event_type = EPISODE.into();
        e.project = Some("logistics".into());
        e.agent_profile = Some("dispatch".into());
        e.scope = "agent".into();
        e.source.ref_ = "release-7".into();
        e.tags = vec!["route".into()];
        e.operation_id = Some("op-1".into());
        e.created_at = day(6).to_rfc3339();
        e.details = serde_json::to_string(&Window {
            valid_from: day(2),
            valid_until: day(5),
            review_at: day(10),
        })
        .unwrap();
        e.retention = "forget_after_date".into();
        e.expires_at = Some(day(15).to_rfc3339());
        e.validated().unwrap()
    }
    fn query() -> Query {
        Query {
            at: day(3),
            compare_to: None,
            known_by: day(6),
            max_bytes: MAX_CONTEXT_BYTES,
        }
    }

    #[test]
    fn late_arrival_review_and_expiry_use_independent_clocks() {
        let records = [episode()];
        for at in 1..=8 {
            for known in 1..=9 {
                for now in 9..=16 {
                    let q = Query {
                        at: day(at),
                        known_by: day(known),
                        ..query()
                    };
                    let p = resolve(&records, q, day(now)).unwrap();
                    let expected = if !(2..5).contains(&at) || known < 6 || now >= 15 {
                        Status::NoEvidence
                    } else if now >= 10 {
                        Status::NeedsReview
                    } else {
                        Status::Ready
                    };
                    assert_eq!(p.status, expected, "at={at},known={known},now={now}");
                    assert_eq!(!p.context.is_empty(), p.status == Status::Ready);
                }
            }
        }
        assert!(resolve(&records, query(), day(5)).is_err());
        assert!(resolve(
            &records,
            Query {
                max_bytes: 6001,
                ..query()
            },
            day(8)
        )
        .is_err());
    }

    #[test]
    fn matching_copies_do_not_vote_and_review_is_order_independent() {
        let mut copy = episode();
        copy.id = "copy".into();
        let mut review = episode();
        review.review.needs_review = true;
        assert_eq!(
            resolve(&[episode(), copy.clone()], query(), day(7))
                .unwrap()
                .status,
            Status::Conflict
        );
        for batch in [
            [copy.clone(), episode(), review.clone()],
            [review, episode(), copy],
        ] {
            let p = resolve(&batch, query(), day(7)).unwrap();
            assert_eq!(p.status, Status::NeedsReview);
            assert!(p.context.is_empty());
        }
    }

    #[test]
    fn malformed_windows_and_missing_sources_fail_validation() {
        let mut e = episode();
        e.details = "{}".into();
        assert!(e.validate().is_err());
        let mut e = episode();
        e.source.ref_.clear();
        assert!(e.validate().is_err());
        let mut e = episode();
        e.expires_at = None;
        assert!(e.validate().is_err());
        let mut e = episode();
        e.review.needs_review = true;
        assert_eq!(
            resolve(&[e], query(), day(8)).unwrap().status,
            Status::NeedsReview
        );
    }
}
