//! Explicit team observations. A change requests another measurement. Only a
//! reviewed outcome is eligible for a new, bounded, evidence-only brief.
use crate::{SensitivityGuard, TreeRingError, TreeRingResult};
use chrono::{DateTime, Duration, Utc};
use serde::{Deserialize, Serialize};
use sha2::{Digest, Sha256};
use std::collections::{BTreeMap, BTreeSet};

pub const MAX_INPUT: usize = 16384;
pub const MAX_CONTEXT: usize = 6000;
pub const MAX_WATCH: usize = 32;
pub type Manifest = BTreeMap<String, Option<String>>;

fn invalid(message: &str) -> TreeRingError {
    TreeRingError::Validation(message.into())
}

pub fn digest(bytes: &[u8]) -> String {
    format!("{:x}", Sha256::digest(bytes))
}

pub fn hex(value: &str, length: usize) -> bool {
    value.len() == length
        && value
            .bytes()
            .all(|b| b.is_ascii_digit() || (b'a'..=b'f').contains(&b))
}

fn text(value: &str, limit: usize) -> TreeRingResult<()> {
    if value.trim().is_empty()
        || value.trim() != value
        || value.len() > limit
        || value.chars().any(|ch| {
            ch.is_control() || matches!(ch,'\u{2028}'..='\u{202e}'|'\u{2066}'..='\u{2069}')
        })
        || SensitivityGuard::default().inspect(value).sensitivity != "normal"
    {
        return Err(invalid(
            "require short, single-line, normal-sensitivity text",
        ));
    }
    Ok(())
}

pub fn label(value: &str) -> TreeRingResult<()> {
    text(value, 80)?;
    if !value.starts_with(|c: char| c.is_ascii_alphanumeric())
        || !value
            .bytes()
            .all(|b| b.is_ascii_alphanumeric() || b"-_.".contains(&b))
    {
        return Err(invalid("invalid lesson, check or contributor label"));
    }
    Ok(())
}

pub fn validate_path(value: &str) -> TreeRingResult<()> {
    text(value, 256)?;
    if value.split('/').any(|part| {
        matches!(part, "" | "." | "..") || part.eq_ignore_ascii_case(".git") || part.trim() != part
    }) || value.contains(['\\', ':'])
        || value.starts_with('-')
    {
        return Err(invalid("use exact repository-relative file paths"));
    }
    Ok(())
}

#[derive(Debug, Clone, Copy, Serialize, Deserialize, PartialEq, Eq)]
#[serde(rename_all = "snake_case")]
pub enum Outcome {
    Worked,
    Failed,
    Inconclusive,
}

#[derive(Debug, Clone, Copy, Serialize, Deserialize, PartialEq, Eq)]
#[serde(rename_all = "snake_case")]
pub enum Basis {
    ControlledTest,
    SourceReport,
    Hypothesis,
    Unknown,
}

/// The recorder is a trusted local operator. Contributor names are attribution,
/// never credentials. Receipt is the SHA-256 of separate, reviewed evidence.
#[derive(Debug, Clone, Serialize, Deserialize, PartialEq, Eq)]
#[serde(deny_unknown_fields)]
pub struct Trial {
    pub lesson: String,
    pub previous: Option<String>,
    pub by: String,
    pub revision: String,
    pub observed_at: DateTime<Utc>,
    pub host_revision: Option<String>,
    pub watch: Vec<String>,
    pub check: String,
    pub receipt: String,
    pub source: String,
    pub outcome: Outcome,
    pub tried: String,
    pub observed: String,
    pub why: Option<String>,
    pub basis: Basis,
    pub guidance: Option<String>,
    pub review_days: u16,
    pub retain_days: u16,
}

impl Trial {
    pub fn validate(&self) -> TreeRingResult<()> {
        for field in [&self.lesson, &self.by, &self.check] {
            label(field)?;
        }
        if !hex(&self.revision, 40)
            || !hex(&self.receipt, 64)
            || self.previous.as_ref().is_some_and(|p| !hex(p, 64))
            || self.host_revision.as_ref().is_some_and(|h| !hex(h, 40))
        {
            return Err(invalid(
                "use full lowercase commit, receipt and predecessor identifiers",
            ));
        }
        if self.watch.is_empty()
            || self.watch.len() > MAX_WATCH
            || self.watch.iter().collect::<BTreeSet<_>>().len() != self.watch.len()
        {
            return Err(invalid("watch 1 to 32 distinct files"));
        }
        for path in &self.watch {
            validate_path(path)?;
        }
        text(&self.source, 200)?;
        text(&self.tried, 400)?;
        text(&self.observed, 480)?;
        if (self.basis == Basis::Unknown) != self.why.is_none() {
            return Err(invalid(
                "mark a missing explanation unknown, and label any proposed reason",
            ));
        }
        if let Some(why) = &self.why {
            text(why, 480)?;
        }
        if let Some(guide) = &self.guidance {
            text(guide, 480)?;
            if self.outcome == Outcome::Inconclusive {
                return Err(invalid("an inconclusive trial cannot prescribe guidance"));
            }
        }
        if !(1..=90).contains(&self.review_days)
            || self.retain_days <= self.review_days
            || self.retain_days > 365
        {
            return Err(invalid(
                "review in 1 to 90 days and expire later within 365 days",
            ));
        }
        if serde_json::to_vec(self)?.len() > MAX_INPUT {
            return Err(invalid("oversized trial"));
        }
        Ok(())
    }
}

#[derive(Debug, Clone, Serialize, Deserialize, PartialEq, Eq)]
#[serde(deny_unknown_fields)]
pub struct Observation {
    pub trial: Trial,
    pub inputs: Manifest,
    pub probe: String,
    pub measurement: String,
}

impl Observation {
    pub fn id(&self) -> TreeRingResult<String> {
        self.trial.validate()?;
        label(&self.measurement)?;
        if !hex(&self.probe, 64) {
            return Err(invalid("check implementation digest required"));
        }
        if self.inputs.len() != self.trial.watch.len()
            || self
                .trial
                .watch
                .iter()
                .any(|p| !self.inputs.contains_key(p))
            || self.inputs.values().all(Option::is_none)
            || self.inputs.values().flatten().any(|v| {
                let Some((mode, oid)) = v.split_once(' ') else {
                    return true;
                };
                !matches!(mode, "100644" | "100755") || !hex(oid, 40)
            })
        {
            return Err(invalid(
                "a manifest requires exact watched Git file identities",
            ));
        }
        Ok(digest(&serde_json::to_vec(&(
            "repository-lesson-v1",
            self,
        ))?))
    }
}

/// Compare the immediately preceding observation, never a convenient older win.
/// The comparison identifies an outcome change, not what caused it.
#[derive(Debug, Clone, Copy, Serialize, PartialEq, Eq)]
#[serde(rename_all = "snake_case")]
pub enum Comparison {
    First,
    PriorUnavailable,
    DifferentCheck,
    Inconclusive,
    Repeated,
    MeasurementChanged,
    Reversed,
}

pub fn compare(current: &Entry, previous: Option<&Entry>) -> Comparison {
    let a = &current.evidence;
    if a.trial.previous.is_none() {
        return Comparison::First;
    }
    let Some(prior) = previous else {
        return Comparison::PriorUnavailable;
    };
    let b = &prior.evidence;
    if a.trial.previous.as_ref() != Some(&prior.id) || a.trial.lesson != b.trial.lesson {
        return Comparison::PriorUnavailable;
    }
    if a.probe != b.probe || a.trial.check != b.trial.check {
        return Comparison::DifferentCheck;
    }
    if a.trial.outcome == Outcome::Inconclusive || b.trial.outcome == Outcome::Inconclusive {
        return Comparison::Inconclusive;
    }
    if a.trial.outcome != b.trial.outcome {
        return Comparison::Reversed;
    }
    if a.measurement != b.measurement {
        return Comparison::MeasurementChanged;
    }
    Comparison::Repeated
}

#[derive(Debug, Clone, Serialize, Deserialize, PartialEq, Eq)]
#[serde(deny_unknown_fields)]
pub struct Review {
    pub by: String,
    pub at: DateTime<Utc>,
    /// Explicitly designated contrary evidence, never a fallback rule.
    pub contrast: Option<String>,
}

#[derive(Debug, Clone, Serialize, Deserialize, PartialEq, Eq)]
#[serde(deny_unknown_fields)]
pub struct Suspension {
    pub by: String,
    pub at: DateTime<Utc>,
    pub reason: String,
}

#[derive(Debug, Clone, Serialize, Deserialize, PartialEq, Eq)]
#[serde(deny_unknown_fields)]
pub struct Entry {
    pub id: String,
    pub recorded_at: DateTime<Utc>,
    pub evidence: Observation,
    pub approval: Option<Review>,
    /// An explicit stop survives process exit, checkout rollback and test failure.
    /// Earlier decoders reject unknown fields, so they cannot serve a stopped row.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub suspension: Option<Suspension>,
}

impl Entry {
    pub fn review_at(&self) -> DateTime<Utc> {
        self.evidence.trial.observed_at + Duration::days(i64::from(self.evidence.trial.review_days))
    }
    pub fn expires_at(&self) -> DateTime<Utc> {
        self.evidence.trial.observed_at + Duration::days(i64::from(self.evidence.trial.retain_days))
    }
    pub fn validate(&self) -> TreeRingResult<()> {
        if self.evidence.id()? != self.id
            || self.evidence.trial.observed_at > self.recorded_at
            || self
                .evidence
                .trial
                .observed_at
                .checked_add_signed(Duration::days(365))
                .is_none()
        {
            return Err(invalid("invalid observation identity or date"));
        }
        if let Some(stop) = &self.suspension {
            label(&stop.by)?;
            if !matches!(
                stop.reason.as_str(),
                "safety" | "recheck" | "changed-check" | "failed-setup"
            ) || stop.at < self.recorded_at
                || stop.at >= self.expires_at()
                || self
                    .approval
                    .as_ref()
                    .is_some_and(|approval| approval.at > stop.at)
            {
                return Err(invalid(
                    "invalid suspension, use safety, recheck, changed-check or failed-setup",
                ));
            }
        }
        if let Some(approval) = &self.approval {
            label(&approval.by)?;
            if approval.at < self.recorded_at
                || approval.at >= self.review_at()
                || approval
                    .contrast
                    .as_ref()
                    .is_some_and(|x| !hex(x, 64) || x == &self.id)
                || self.evidence.trial.guidance.is_none()
            {
                return Err(invalid("invalid lesson review"));
            }
        }
        Ok(())
    }
    pub fn time_status(&self, now: DateTime<Utc>) -> Status {
        if now < self.recorded_at
            || self.suspension.as_ref().is_some_and(|s| s.at > now)
            || self.approval.as_ref().is_some_and(|a| a.at > now)
        {
            Status::ClockConflict
        } else if now >= self.expires_at() {
            Status::Expired
        } else if self.suspension.is_some() {
            Status::Suspended
        } else if now >= self.review_at() {
            Status::ReviewDue
        } else {
            Status::Ready
        }
    }
    pub fn supports_contrast(&self, earlier: &Entry, now: DateTime<Utc>) -> bool {
        let a = &self.evidence.trial;
        let b = &earlier.evidence.trial;
        earlier.recorded_at <= self.recorded_at
            && b.observed_at <= a.observed_at
            && earlier.time_status(now) == Status::Ready
            && self.id != earlier.id
            && a.lesson == b.lesson
            && a.check == b.check
            && self.evidence.probe == earlier.evidence.probe
            && a.outcome != b.outcome
            && b.outcome != Outcome::Inconclusive
            && a.outcome != Outcome::Inconclusive
    }
}

#[derive(Debug, Clone, Copy, PartialEq, Eq, Serialize)]
#[serde(rename_all = "snake_case")]
pub enum Status {
    Missing,
    Withdrawn,
    Expired,
    ReviewDue,
    ClockConflict,
    PendingReview,
    Suspended,
    ContrastUnavailable,
    ChangedInputs,
    DifferentHistory,
    RecheckRevision,
    DirtyCheckout,
    MissingHost,
    ChangedHost,
    OverBudget,
    Ready,
    UnchangedInputs,
}

/// One source. A historical contrast carries no recommendation.
fn source(entry: &Entry) -> serde_json::Value {
    let t = &entry.evidence.trial;
    serde_json::json!({
        "id":entry.id,"revision":t.revision,"host_revision":t.host_revision,
        "contributor":t.by,"observed_at":t.observed_at,"recorded_at":entry.recorded_at,"tried":t.tried,
        "outcome":t.outcome,"observed":t.observed,"why":t.why,"basis":t.basis,
        "source":t.source,"receipt":t.receipt,"measurement":entry.evidence.measurement,
    })
}

#[derive(Debug, Clone, Serialize)]
pub struct Brief {
    pub status: Status,
    pub context: String,
    pub used_bytes: usize,
}

impl Brief {
    pub fn hold(status: Status) -> Self {
        Self {
            status,
            context: String::new(),
            used_bytes: 0,
        }
    }
}

/// The caller checks worktree identity and obtains a single ledger snapshot.
/// Never send a prefix of an observation without its qualifications.
pub fn brief(
    entry: &Entry,
    earlier: Option<&Entry>,
    now: DateTime<Utc>,
    code: Status,
    head: &str,
    budget: usize,
) -> TreeRingResult<Brief> {
    entry.validate()?;
    if entry.time_status(now) != Status::Ready {
        return Ok(Brief::hold(entry.time_status(now)));
    }
    if !matches!(code, Status::Ready | Status::UnchangedInputs) {
        return Ok(Brief::hold(code));
    }
    if !hex(head, 40) || (head == entry.evidence.trial.revision) != (code == Status::Ready) {
        return Err(invalid("inconsistent checkout assessment"));
    }
    let Some(review) = &entry.approval else {
        return Ok(Brief::hold(Status::PendingReview));
    };
    match (review.contrast.as_ref(), earlier) {
        (None, None) => (),
        (Some(id), Some(e)) if *id == e.id && entry.supports_contrast(e, now) => {
            e.validate()?;
        }
        _ => return Ok(Brief::hold(Status::ContrastUnavailable)),
    }
    let t = &entry.evidence.trial;
    let context = serde_json::to_string(&serde_json::json!({
        "kind":"reviewed_repository_evidence_v1",
        "authority":"Evidence only. Check current instructions and code before acting.",
        "lesson":t.lesson,"check":t.check,"checkout":head,"applicability":code,
        "reviewer":review.by,"reviewed_at":review.at,"review_due":entry.review_at(),
        "current":source(entry),"historical_contrast_only":earlier.map(source),"guidance":t.guidance,
    }))?;
    if context.len() > budget.min(MAX_CONTEXT) {
        return Ok(Brief::hold(Status::OverBudget));
    }
    Ok(Brief {
        status: code,
        used_bytes: context.len(),
        context,
    })
}

#[cfg(test)]
mod tests {
    use super::*;
    use chrono::TimeZone;

    fn day(d: u32) -> DateTime<Utc> {
        Utc.with_ymd_and_hms(2026, 6, d, 12, 0, 0).unwrap()
    }

    fn item(outcome: Outcome, observed: u32) -> Entry {
        let e = Observation {
            probe: "e".repeat(64),
            measurement: "test".into(),
            inputs: Manifest::from([(
                "src/lib.rs".into(),
                Some(format!("100644 {}", "a".repeat(40))),
            )]),
            trial: Trial {
                lesson: "startup".into(),
                previous: None,
                by: "operator".into(),
                revision: "b".repeat(40),
                observed_at: day(observed),
                host_revision: None,
                watch: vec!["src/lib.rs".into()],
                check: "scope".into(),
                receipt: "c".repeat(64),
                source: "project test".into(),
                outcome,
                tried: "Test a new session".into(),
                observed: "Scoped note".into(),
                why: Some("Changed scope".into()),
                basis: Basis::Hypothesis,
                guidance: Some(
                    if outcome == Outcome::Worked {
                        "Check scope"
                    } else {
                        "Old advice must stay out"
                    }
                    .into(),
                ),
                review_days: 7,
                retain_days: 12,
            },
        };
        Entry {
            id: e.id().unwrap(),
            recorded_at: day(observed + 1),
            evidence: e,
            suspension: None,
            approval: Some(Review {
                by: "reviewer".into(),
                at: day(observed + 1),
                contrast: None,
            }),
        }
    }
    #[test]
    fn only_complete_approved_packets_fit() {
        let mut old = item(Outcome::Failed, 1);
        old.approval = None;
        let mut now = item(Outcome::Worked, 3);
        now.approval.as_mut().unwrap().contrast = Some(old.id.clone());
        let head = "b".repeat(40);
        let packet = brief(&now, Some(&old), day(7), Status::Ready, &head, MAX_CONTEXT).unwrap();
        assert!(packet.context.contains(&old.id));
        assert!(!packet.context.contains("Old advice"));
        assert!(packet.context.contains("hypothesis"));
        assert_eq!(packet.context.len(), packet.used_bytes);
        assert_eq!(
            brief(
                &now,
                Some(&old),
                day(7),
                Status::Ready,
                &head,
                packet.used_bytes
            )
            .unwrap()
            .context,
            packet.context
        );
        let limited = brief(
            &now,
            Some(&old),
            day(7),
            Status::Ready,
            &head,
            packet.used_bytes - 1,
        )
        .unwrap();
        assert_eq!(limited.status, Status::OverBudget);
        assert!(limited.context.is_empty());
        for (earlier, day_num) in [(Some(&old), 8), (None, 7)] {
            let held = brief(
                &now,
                earlier,
                day(day_num),
                Status::Ready,
                &head,
                MAX_CONTEXT,
            )
            .unwrap();
            assert_eq!(held.status, Status::ContrastUnavailable);
            assert_eq!(held.used_bytes, 0);
        }
        assert_eq!(
            brief(&old, None, day(5), Status::Ready, &head, MAX_CONTEXT)
                .unwrap()
                .status,
            Status::PendingReview
        );
    }
    #[test]
    fn deadlines_run_from_observation_even_on_a_late_write() {
        let item = item(Outcome::Worked, 1);
        assert_eq!(item.time_status(day(1)), Status::ClockConflict);
        assert_eq!(item.time_status(day(2)), Status::Ready);
        assert_eq!(item.time_status(day(8)), Status::ReviewDue);
        assert_eq!(item.time_status(day(13)), Status::Expired);
        for d in [1, 8, 13] {
            assert!(brief(
                &item,
                None,
                day(d),
                Status::Ready,
                &"b".repeat(40),
                MAX_CONTEXT
            )
            .unwrap()
            .context
            .is_empty())
        }
    }
    #[test]
    fn reject_ambiguous_evidence_and_sensitive_fields() {
        let original = item(Outcome::Worked, 1);
        let trial = original.evidence.trial;
        for bad in [
            "./path",
            "a/../b",
            "/abs",
            "a/.GiT/config",
            "src//b",
            "-p",
            "a:b",
            "a\\b",
        ] {
            assert!(validate_path(bad).is_err());
        }
        let mut t = trial.clone();
        t.outcome = Outcome::Inconclusive;
        assert!(t.validate().is_err());
        t.guidance = None;
        t.validate().unwrap();
        t.basis = Basis::Unknown;
        assert!(t.validate().is_err());
        t.why = None;
        t.validate().unwrap();
        t.source = "private diagnosis".into();
        assert!(t.validate().is_err());
        let mut t = trial;
        t.tried = "line\nanother".into();
        assert!(t.validate().is_err());
        t.tried = format!("ghp_{}", "a".repeat(32));
        assert!(t.validate().is_err());
    }
    #[test]
    fn no_implicit_authority_on_code_change_or_damaged_snapshot() {
        let mut item = item(Outcome::Worked, 2);
        let other = "d".repeat(40);
        for status in [
            Status::ChangedInputs,
            Status::DirtyCheckout,
            Status::DifferentHistory,
            Status::RecheckRevision,
            Status::MissingHost,
            Status::ChangedHost,
        ] {
            assert!(brief(&item, None, day(4), status, &other, MAX_CONTEXT)
                .unwrap()
                .context
                .is_empty());
        }
        assert!(brief(&item, None, day(4), Status::Ready, &other, MAX_CONTEXT).is_err());
        let opt = brief(
            &item,
            None,
            day(4),
            Status::UnchangedInputs,
            &other,
            MAX_CONTEXT,
        )
        .unwrap();
        assert!(opt.context.contains("unchanged_inputs"));
        item.evidence.trial.source = "tampered".into();
        assert!(brief(&item, None, day(4), Status::Ready, &other, MAX_CONTEXT).is_err());
    }

    #[test]
    fn changed_tests_cannot_establish_a_reversal() {
        let old = item(Outcome::Worked, 1);
        let mut new = item(Outcome::Failed, 2);
        assert_eq!(compare(&new, Some(&old)), Comparison::First);
        new.evidence.trial.previous = Some(old.id.clone());
        assert_eq!(compare(&new, None), Comparison::PriorUnavailable);
        assert_eq!(compare(&new, Some(&old)), Comparison::Reversed);
        new.evidence.probe = "f".repeat(64);
        assert_eq!(compare(&new, Some(&old)), Comparison::DifferentCheck);
        assert!(!new.supports_contrast(&old, day(4)));
        new.evidence.probe = old.evidence.probe.clone();
        new.evidence.trial.outcome = Outcome::Inconclusive;
        assert_eq!(compare(&new, Some(&old)), Comparison::Inconclusive);
        new.evidence.trial.outcome = Outcome::Worked;
        assert_eq!(compare(&new, Some(&old)), Comparison::Repeated);
        new.evidence.measurement = "changed".into();
        assert_eq!(compare(&new, Some(&old)), Comparison::MeasurementChanged);
    }
}
