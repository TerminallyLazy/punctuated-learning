//! Explicit, local team evidence. There is no automatic hook or agent write route.
mod checkout;
mod private;

use checkout::Repo;
use chrono::{DateTime, Utc};
use clap::{Parser, Subcommand};
use serde::Deserialize;
use serde_json::{json, Value};
use std::{
    fs::File,
    io::{self, Read},
    path::{Path, PathBuf},
    process::ExitCode,
};
use tree_ring_memory_core::{
    lessons::{
        brief, digest, hex, label, Brief, Manifest, Observation, Outcome, Status, Trial,
        MAX_CONTEXT, MAX_INPUT,
    },
    TreeRingError, TreeRingResult as Result,
};
use tree_ring_memory_sqlite::lessons::{Ledger, Snapshot};

fn fail(message: &str) -> TreeRingError {
    TreeRingError::Validation(message.into())
}

#[derive(Parser)]
#[command(
    name = "tree-ring-lessons",
    about = "Review or recall repository-bound team evidence. Use trusted local inputs only."
)]
struct Args {
    /// Exact Git checkout root.
    #[arg(long)]
    repo: PathBuf,
    /// Absolute path of a private ledger directory outside the working tree.
    #[arg(long)]
    store: Option<PathBuf>,
    /// Trusted a0lite checkout, required for host-dependent approvals and recall.
    #[arg(long)]
    a0lite: Option<PathBuf>,
    #[command(subcommand)]
    action: Action,
}

#[derive(Subcommand)]
enum Action {
    /// Create a new owner-only directory. Never opens an existing store.
    Init,
    /// Explicitly upgrade a prototype ledger without prior stops or removed rows. Close older clients first.
    UpgradeV1,
    /// Get file identities for an operator's test receipt. No ledger needed.
    Manifest {
        #[arg(long)]
        revision: String,
        #[arg(long = "path", required = true)]
        paths: Vec<String>,
    },
    /// Record one operator-selected trial from stdin. Suspends earlier guidance.
    Record {
        #[arg(long)]
        proof: PathBuf,
    },
    /// Review a tested result at the current clean commit. Requires the original receipt.
    Approve {
        #[arg(long)]
        lesson: String,
        #[arg(long)]
        expected: String,
        #[arg(long)]
        by: String,
        #[arg(long)]
        proof: PathBuf,
        /// One older, contrary result of this check to include as historical evidence.
        #[arg(long)]
        contrast: Option<String>,
    },
    /// Return at most one checked context. Empty context means abstain.
    Recall {
        #[arg(long)]
        lesson: String,
        #[arg(long,default_value_t=MAX_CONTEXT)]
        bytes: usize,
        /// Opt in to reuse after new commits with identical watched inputs.
        #[arg(long)]
        allow_unchanged: bool,
    },
    /// Inspect the work queue without returning any observation text.
    Scan {
        #[arg(long)]
        allow_unchanged: bool,
    },
    /// Inspect reversals and propose missed dependencies. Never modifies the watch list.
    Investigate {
        #[arg(long)]
        lesson: String,
    },
    /// Operator only. Includes unreviewed and outdated attempts. Never put this in an agent prompt.
    History {
        #[arg(long)]
        lesson: String,
    },
    /// Persist a stop before a risky recheck. Only a new measured and reviewed successor can serve again.
    Suspend {
        #[arg(long)]
        lesson: String,
        #[arg(long)]
        expected: String,
        #[arg(long)]
        by: String,
        #[arg(long,value_parser=["safety","recheck","changed-check","failed-setup"])]
        reason: String,
    },
    /// Delete every attempt for this key and leave a withdrawal marker.
    Withdraw {
        #[arg(long)]
        lesson: String,
        #[arg(long)]
        expected: String,
    },
    /// Count expired payloads or remove them, retaining only non-actionable keys and IDs.
    Prune {
        #[arg(long)]
        apply: bool,
    },
}

#[derive(Deserialize)]
#[serde(deny_unknown_fields)]
struct Proof {
    lesson: String,
    check: String,
    observed_at: DateTime<Utc>,
    revision: String,
    host_revision: Option<String>,
    inputs: Manifest,
    outcome: Outcome,
    measurement: String,
    /// Digests of the trusted check implementation and underlying evidence.
    probe: String,
    report: String,
}

fn bounded(reader: impl Read) -> Result<Vec<u8>> {
    let mut bytes = Vec::new();
    reader
        .take(MAX_INPUT as u64 + 1)
        .read_to_end(&mut bytes)
        .map_err(|_| fail("cannot read evidence"))?;
    if bytes.len() > MAX_INPUT {
        return Err(fail("evidence exceeds 16 KiB"));
    }
    Ok(bytes)
}

fn verify_proof(path: &Path, t: &Trial, inputs: &Manifest) -> Result<Proof> {
    let data = bounded(File::open(path).map_err(|_| fail("cannot open test receipt"))?)?;
    let proof: Proof = serde_json::from_slice(&data).map_err(|_| fail("invalid receipt format"))?;
    label(&proof.measurement)?;
    if digest(&data) != t.receipt
        || proof.lesson != t.lesson
        || proof.check != t.check
        || proof.observed_at != t.observed_at
        || proof.revision != t.revision
        || proof.host_revision != t.host_revision
        || &proof.inputs != inputs
        || proof.outcome != t.outcome
        || !hex(&proof.probe, 64)
        || !hex(&proof.report, 64)
    {
        return Err(fail(
            "receipt does not match the trial, checkout inputs or result",
        ));
    }
    Ok(proof)
}

fn view(
    repo: &Repo,
    host: Option<&Repo>,
    snapshot: &Snapshot,
    allow: bool,
    budget: usize,
    include: bool,
) -> Result<Value> {
    let row = &snapshot.head;
    let mut output = json!({"lesson":row.lesson,"id":row.id,"status":row.state});
    let packet = if let Some(entry) = row.entry.as_ref() {
        let (code, changed) = if entry.time_status(Utc::now()) == Status::Ready {
            repo.assess(&entry.evidence, host, allow)?
        } else {
            (entry.time_status(Utc::now()), vec![])
        };
        let t = &entry.evidence.trial;
        output["check"] = json!(t.check);
        output["tested"] = json!(t.revision);
        output["checkout"] = json!(repo.head);
        output["reviewed"] = json!(entry.approval.is_some());
        if let Some(stop) = &entry.suspension {
            output["suspended_at"] = json!(stop.at);
            output["suspension_reason"] = json!(stop.reason);
        }
        output["changed_paths"] = json!(changed);
        output["review_due"] = json!(entry.review_at());
        output["expires"] = json!(entry.expires_at());
        output["code_status"] = json!(code);
        output["comparison"] = json!(snapshot.comparison);
        brief(
            entry,
            snapshot.contrast.as_ref(),
            Utc::now(),
            code,
            &repo.head,
            budget,
        )?
    } else {
        Brief::hold(row.state)
    };
    output["status"] = json!(packet.status);
    if include {
        output["context"] = Value::String(packet.context);
        output["used_bytes"] = json!(packet.used_bytes);
    }
    Ok(output)
}

fn investigate(repo: &Repo, snapshot: Snapshot) -> Result<Value> {
    use tree_ring_memory_core::lessons::{validate_path, Comparison, MAX_WATCH};
    let mut result = json!({"lesson":snapshot.head.lesson,"id":snapshot.head.id,
        "comparison":snapshot.comparison,"suggested_watch":[],"applied":false});
    if snapshot.comparison != Some(Comparison::Reversed) {
        result["review"] = json!("no_comparable_reversal");
        return Ok(result);
    }
    let old = snapshot
        .previous
        .ok_or_else(|| fail("previous evidence unavailable"))?;
    let new = snapshot
        .head
        .entry
        .ok_or_else(|| fail("current evidence unavailable"))?;
    let a = &old.evidence.trial;
    let b = &new.evidence.trial;
    if !matches!(
        old.time_status(Utc::now()),
        Status::Ready | Status::Suspended
    ) || new.time_status(Utc::now()) != Status::Ready
    {
        return Err(fail("source due for review"));
    }
    let files = repo.changes(&a.revision, &b.revision)?;
    let known: Vec<_> = a.watch.iter().filter(|path| files.contains(path)).collect();
    result["previous"] = json!(old.id);
    result["changed_file_count"] = json!(files.len());
    result["changed_existing_watch"] = json!(known);
    result["host_changed"] = json!(a.host_revision != b.host_revision);
    result["review"] = json!(if a.host_revision != b.host_revision {
        if files.is_empty() {
            "host"
        } else {
            "host_and_source"
        }
    } else if !known.is_empty() {
        "watched_inputs"
    } else if files.is_empty() {
        "environment_or_variation"
    } else if files.len() + a.watch.len() > MAX_WATCH
        || files.iter().any(|f| validate_path(f).is_err())
    {
        "manual_diff"
    } else {
        // Candidate files explain a gap in coverage. Only a controlled
        // experiment can establish a cause. Do not widen scope automatically.
        result["suggested_watch"] = json!(files);
        "unwatched_inputs"
    });
    Ok(result)
}

fn stable(repo: &Repo, host: Option<&Repo>) -> Result<()> {
    repo.recheck()?;
    if let Some(h) = host {
        h.recheck()?;
    }
    Ok(())
}

fn execute(args: Args) -> Result<Value> {
    let repo = Repo::open(&args.repo)?;
    if let Action::Manifest { revision, paths } = &args.action {
        if !repo.ancestor(revision)? {
            return Err(fail("revision is outside this checkout history"));
        }
        return Ok(json!({"revision":revision,"inputs":repo.manifest(revision,paths)?}));
    }
    let host = args.a0lite.as_deref().map(Repo::open).transpose()?;
    let host = host.as_ref();
    let store = args
        .store
        .as_deref()
        .ok_or_else(|| fail("pass --store before the command"))?;
    if host.is_some_and(|h| store.starts_with(&h.root)) {
        return Err(fail("keep the ledger outside the host checkout"));
    }
    let init = matches!(args.action, Action::Init);
    let file = private::location(store, &repo.root, init)?;
    if init {
        Ledger::initialize(&file, &repo.binding())?;
        return Ok(json!({"initialized":true,"format":2}));
    }
    if matches!(args.action, Action::UpgradeV1) {
        Ledger::upgrade_v1(&file, &repo.binding())?;
        return Ok(json!({"upgraded":true,"format":2}));
    }
    let write = matches!(
        args.action,
        Action::Record { .. }
            | Action::Approve { .. }
            | Action::Suspend { .. }
            | Action::Withdraw { .. }
            | Action::Prune { apply: true }
    );
    let mut db = Ledger::open(&file, &repo.binding(), write)?;
    match args.action {
        Action::Init | Action::UpgradeV1 | Action::Manifest { .. } => unreachable!(),
        Action::Record { proof } => {
            let trial: Trial = serde_json::from_slice(&bounded(io::stdin().lock())?)
                .map_err(|_| fail("invalid trial JSON"))?;
            trial.validate()?;
            if !repo.ancestor(&trial.revision)? {
                return Err(fail(
                    "cannot record a revision outside the checkout history",
                ));
            }
            let inputs = repo.manifest(&trial.revision, &trial.watch)?;
            let proof = verify_proof(&proof, &trial, &inputs)?;
            let evidence = Observation {
                trial,
                inputs,
                probe: proof.probe,
                measurement: proof.measurement,
            };
            let id = db.record(evidence)?;
            Ok(json!({"id":id,"recorded":true}))
        }
        Action::Approve {
            lesson,
            expected,
            by,
            proof,
            contrast,
        } => {
            let snap = db
                .snapshot(&lesson)?
                .ok_or_else(|| fail("unknown lesson"))?;
            let entry = snap
                .head
                .entry
                .filter(|e| e.id == expected)
                .ok_or_else(|| fail("check the current attempt"))?;
            let checked = verify_proof(&proof, &entry.evidence.trial, &entry.evidence.inputs)?;
            if checked.probe != entry.evidence.probe
                || checked.measurement != entry.evidence.measurement
            {
                return Err(fail("trial check or measurement changed"));
            }
            if repo.assess(&entry.evidence, host, false)?.0 != Status::Ready {
                return Err(fail(
                    "approval requires the exact tested clean checkout and host",
                ));
            }
            stable(&repo, host)?;
            db.approve(&lesson, &expected, &by, contrast)?;
            Ok(json!({"id":expected,"approved":true}))
        }
        Action::Recall {
            lesson,
            bytes,
            allow_unchanged,
        } => {
            let Some(snapshot) = db.snapshot(&lesson)? else {
                return Ok(
                    json!({"lesson":lesson,"status":Status::Missing,"context":"","used_bytes":0}),
                );
            };
            let output = view(&repo, host, &snapshot, allow_unchanged, bytes, true)?;
            stable(&repo, host)?;
            let current = db.snapshot(&lesson)?;
            if current.as_ref().is_none_or(|s| {
                s.comparison != snapshot.comparison
                    || s.head.id != snapshot.head.id
                    || s.head.state != snapshot.head.state
                    || s.head.entry != snapshot.head.entry
                    || s.contrast != snapshot.contrast
            }) {
                return Err(fail("evidence changed during recall, retry"));
            }
            if !output["context"].as_str().unwrap_or("").is_empty()
                && snapshot
                    .contrast
                    .as_ref()
                    .is_some_and(|e| e.time_status(Utc::now()) != Status::Ready)
            {
                return Err(fail("contrast is no longer current, retry"));
            }
            Ok(output)
        }
        Action::Scan { allow_unchanged } => {
            let mut items = Vec::new();
            for item in db.scan()? {
                items.push(view(
                    &repo,
                    host,
                    &item,
                    allow_unchanged,
                    MAX_CONTEXT,
                    false,
                )?)
            }
            stable(&repo, host)?;
            Ok(json!({"lessons":items}))
        }
        Action::Investigate { lesson } => {
            let snapshot = db
                .snapshot(&lesson)?
                .ok_or_else(|| fail("unknown lesson"))?;
            investigate(&repo, snapshot)
        }
        Action::History { lesson } => {
            Ok(json!({"operator_only":true,"attempts":db.history(&lesson)?}))
        }
        Action::Suspend {
            lesson,
            expected,
            by,
            reason,
        } => {
            db.suspend(&lesson, &expected, &by, &reason)?;
            Ok(json!({"id":expected,"status":Status::Suspended}))
        }
        Action::Withdraw { lesson, expected } => {
            Ok(json!({"id":db.withdraw(&lesson,&expected)?,"withdrawn":true}))
        }
        Action::Prune { apply } => Ok(json!({"applied":apply,"expired_payloads":db.prune(apply)?})),
    }
}

fn main() -> ExitCode {
    match execute(Args::parse()) {
        Ok(value) => {
            println!("{value}");
            ExitCode::SUCCESS
        }
        Err(error) => {
            eprintln!("{}", json!({"error":error.to_string()}));
            ExitCode::from(2)
        }
    }
}
