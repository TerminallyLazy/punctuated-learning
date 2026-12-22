//! Two independent processes for every capture and recall. No user home/store is used.
use serde_json::Value;
use std::process::{Command, Output};
use tempfile::TempDir;

struct Trial(TempDir);
impl Trial {
    fn new() -> Self {
        Self(tempfile::tempdir().unwrap())
    }
    fn call(&self, args: &[&str]) -> Output {
        Command::new(env!("CARGO_BIN_EXE_tree-ring"))
            .env_clear()
            .env("TREE_RING_AUTO_MAINTAIN", "0")
            .current_dir(self.0.path())
            .args(["--json"])
            .args(args)
            .output()
            .unwrap()
    }
    fn run(&self, args: &[&str]) -> Value {
        let r = self.call(args);
        assert!(r.status.success(), "{}", String::from_utf8_lossy(&r.stderr));
        serde_json::from_slice(&r.stdout).unwrap()
    }
    fn record(&self, value: &str, op: &str) -> Value {
        self.run(&record(value, op))
    }
    fn read(&self, options: &[&str]) -> Value {
        let mut args = reader();
        args.extend_from_slice(options);
        self.run(&args)
    }
}
fn record<'a>(value: &'a str, op: &'a str) -> Vec<&'a str> {
    vec![
        "timeline",
        "record",
        "digest.day",
        value,
        "--project",
        "atlas",
        "--agent-profile",
        "a0lite",
        "--valid-from",
        "2025-01-01T00:00:00Z",
        "--valid-until",
        "2025-03-01T00:00:00Z",
        "--review-at",
        "2098-12-01T00:00:00Z",
        "--expires-at",
        "2099-01-01T00:00:00Z",
        "--source-ref",
        "meeting-17",
        "--operation-id",
        op,
    ]
}
fn reader() -> Vec<&'static str> {
    vec![
        "timeline",
        "read",
        "digest.day",
        "--project",
        "atlas",
        "--agent-profile",
        "a0lite",
        "--at",
        "2025-01-01T00:00:00Z",
    ]
}
fn withheld(v: &Value, status: &str) {
    assert_eq!(v["status"], status);
    assert_eq!(v["context"], "");
    assert_eq!(v["used_bytes"], 0);
    assert!(!v.to_string().contains("Monday"));
}

#[test]
fn fresh_session_gets_whole_claim_or_nothing() {
    let t = Trial::new();
    t.run(&["timeline", "enable"]);
    let first = t.record("Monday except holidays 🪵", "obs-one");
    assert_eq!(first["created"], true);
    let again = t.record("Monday except holidays 🪵", "obs-one");
    assert_eq!(again["created"], false);
    assert_eq!(again["id"], first["id"]);
    assert!(!t.call(&record("Tuesday", "obs-one")).status.success());
    let current = t.read(&[]);
    assert_eq!(current["status"], "ready");
    let text = current["context"].as_str().unwrap();
    let source: Value = serde_json::from_str(text).unwrap();
    assert_eq!(source["id"], first["id"]);
    assert_eq!(source["summary"], "Monday except holidays 🪵");
    assert_eq!(source["source_ref"], "meeting-17");
    assert_eq!(current["used_bytes"], text.len());
    assert_eq!(t.read(&["--max-bytes", &text.len().to_string()]), current);
    withheld(
        &t.read(&["--max-bytes", &(text.len() - 1).to_string()]),
        "over_budget",
    );
    withheld(
        &t.read(&["--known-by", "2025-02-01T00:00:00Z"]),
        "no_evidence",
    );
    let mut q = reader();
    *q.last_mut().unwrap() = "2025-03-01T01:00:00+01:00";
    withheld(&t.run(&q), "no_evidence");
    for (i, value) in [
        (2, "different.topic"),
        (4, "other-project"),
        (6, "other-agent"),
    ] {
        let mut other = reader();
        other[i] = value;
        withheld(&t.run(&other), "no_evidence");
    }
    withheld(&t.read(&["--shared"]), "no_evidence");
    assert_eq!(t.run(&["recall", "Monday"]), serde_json::json!([]));
    assert_eq!(
        t.run(&[
            "recall",
            "Monday",
            "--for-session",
            "--project",
            "atlas",
            "--agent-profile",
            "a0lite",
            "--workflow-id",
            "wf",
            "--session-id",
            "next"
        ]),
        serde_json::json!([])
    );
}

#[test]
fn correction_and_forgetting_cannot_restore_displaced_text() {
    let t = Trial::new();
    t.run(&["timeline", "enable"]);
    let a = t.record("Monday", "first");
    let b = t.record("Friday", "second");
    withheld(&t.read(&[]), "conflict");
    let old = a["id"].as_str().unwrap();
    let new = b["id"].as_str().unwrap();
    t.run(&["supersede", old, new]);
    let v = t.read(&[]);
    assert!(v["context"].as_str().unwrap().contains("Friday"));
    assert!(!v.to_string().contains("Monday"));
    t.run(&["forget", new, "--reason", "withdrawn", "--mode", "redact"]);
    withheld(&t.read(&[]), "no_evidence");
    assert!(!t.call(&record("Friday", "second")).status.success());
}

#[test]
fn read_does_not_initialize_and_validation_is_strict() {
    let t = Trial::new();
    assert!(!t.call(&reader()).status.success());
    assert!(!t.0.path().join(".tree-ring").exists());
    t.run(&["timeline", "enable"]);
    for (i, invalid) in [
        (2, "topic with spaces"),
        (3, "a\nb"),
        (9, "2025-03-01T00:00:00Z"),
        (11, "unknown"),
        (13, "2099-02-01T00:00:00Z"),
        (15, "2001-01-01T00:00:00Z"),
        (17, " "),
    ] {
        let mut args = record("Monday", "attempt");
        args[i] = invalid;
        assert!(!t.call(&args).status.success(), "field {i}");
    }
    let mut args = record("Monday", "shared");
    args.push("--shared");
    t.run(&args);
    assert_eq!(t.read(&["--shared"])["status"], "ready");
    withheld(&t.read(&[]), "no_evidence");
}

#[test]
fn imported_snapshots_cannot_reopen_a_superseded_observation() {
    let t = Trial::new();
    t.run(&["timeline", "enable"]);
    let a = t.record("Monday", "first");
    t.run(&["export", "--output", "initial.jsonl"]);
    let other = Trial::new();
    other.run(&["timeline", "enable"]);
    let path = t.0.path().join("initial.jsonl");
    other.run(&["import", path.to_str().unwrap()]);
    assert_eq!(other.read(&[]), t.read(&[]));
    let b = t.record("Friday", "second");
    t.run(&[
        "supersede",
        a["id"].as_str().unwrap(),
        b["id"].as_str().unwrap(),
    ]);
    assert!(!t
        .call(&["import", "initial.jsonl", "--replace-existing"])
        .status
        .success());
    assert!(t.read(&[])["context"].as_str().unwrap().contains("Friday"));
    t.run(&[
        "forget",
        b["id"].as_str().unwrap(),
        "--mode",
        "delete",
        "--reason",
        "removed",
    ]);
    withheld(&t.read(&[]), "no_evidence");
}

#[test]
fn visibility_and_coordinator_boundaries_apply_to_observations() {
    let t = Trial::new();
    t.run(&["timeline", "enable"]);
    t.run(&["policy", "enable", "--coordinator", "release-desk"]);
    let mut shared = record("Monday", "team-one");
    shared.push("--shared");
    assert!(!t.call(&shared).status.success());
    assert_eq!(t.record("Monday", "private-one")["created"], true);
    assert_eq!(t.read(&[])["status"], "ready");
    withheld(&t.read(&["--shared"]), "no_evidence");
}

#[test]
fn unrelated_topics_and_general_notes_cannot_retire_observations() {
    let t = Trial::new();
    t.run(&["timeline", "enable"]);
    let a = t.record("Monday", "first");
    let mut other = record("Friday", "second");
    other[2] = "other-topic";
    let b = t.run(&other);
    let c = t.run(&[
        "remember",
        "Friday",
        "--event-type",
        "decision",
        "--scope",
        "agent",
        "--agent-profile",
        "a0lite",
        "--project",
        "atlas",
    ]);
    for next in [&b, &c] {
        assert!(!t
            .call(&[
                "supersede",
                a["id"].as_str().unwrap(),
                next["id"].as_str().unwrap()
            ])
            .status
            .success());
    }
    assert_eq!(t.read(&[])["status"], "ready");
}

#[test]
fn format_changes_are_explicit_and_cannot_unmask_dated_records() {
    let t = Trial::new();
    assert!(!t.call(&record("Monday", "first")).status.success());
    assert!(!t.0.path().join(".tree-ring").exists());
    t.run(&["remember", "green", "--event-type", "decision"]);
    assert!(!t.call(&record("Monday", "first")).status.success());
    for _ in 0..2 {
        assert_eq!(t.run(&["timeline", "enable"])["schema_version"], 4);
    }
    let a = t.record("Monday", "first");
    assert!(!t.call(&["timeline", "disable"]).status.success());
    t.run(&["export", "--output", "observed.jsonl"]);
    let path = t.0.path().join("observed.jsonl");
    let file = std::fs::read_to_string(&path).unwrap();
    assert_eq!(
        serde_json::from_str::<Value>(file.lines().next().unwrap()).unwrap()["schema_version"],
        2
    );
    let plain = Trial::new();
    assert!(!plain
        .call(&["import", path.to_str().unwrap()])
        .status
        .success());
    assert_eq!(plain.run(&["recall", "green"]), serde_json::json!([]));
    t.run(&[
        "forget",
        a["id"].as_str().unwrap(),
        "--mode",
        "redact",
        "--reason",
        "withdrawn",
    ]);
    assert_eq!(t.run(&["timeline", "disable"])["schema_version"], 3);
    assert!(!t.call(&reader()).status.success());
    assert_eq!(t.run(&["recall", "green"]).as_array().unwrap().len(), 1);
}

#[test]
fn unprivileged_caller_cannot_opt_in_a_coordinated_store() {
    let t = Trial::new();
    t.run(&["policy", "enable", "--coordinator", "release-desk"]);
    assert!(!t.call(&["timeline", "enable"]).status.success());
    assert!(!t.call(&record("Monday", "private")).status.success());
}

#[test]
fn sensitive_keyword_recall_cannot_disclose_an_inapplicable_observation() {
    let t = Trial::new();
    t.run(&["timeline", "enable"]);
    t.record("Monday", "first");
    assert_eq!(
        t.run(&["recall", "Monday", "--include-sensitive"]),
        serde_json::json!([])
    );
}

#[test]
fn compare_reads_two_dated_sources_under_a_single_budget_or_returns_neither() {
    let t = Trial::new();
    t.run(&["timeline", "enable"]);
    t.record("Monday except holidays", "old-period");
    let boundary = "2025-03-01T00:00:00Z";
    let mut later = record("Tuesday", "later-period");
    later[9] = boundary;
    later[11] = "2025-04-01T00:00:00Z";
    let compare = ["--compare-to", boundary];
    withheld(&t.read(&compare), "no_evidence");
    let right = t.run(&later);
    let pair = t.read(&compare);
    assert_eq!(pair["status"], "ready");
    let data: Value = serde_json::from_str(pair["context"].as_str().unwrap()).unwrap();
    assert_eq!(data["points"][0]["at"], "2025-01-01T00:00:00Z");
    assert_eq!(data["points"][1]["at"], boundary);
    assert_eq!(data["points"][0]["source_index"], 0);
    assert_eq!(data["points"][1]["source_index"], 1);
    assert_eq!(data["sources"][0]["summary"], "Monday except holidays");
    assert_eq!(data["sources"][1]["id"], right["id"]);
    let n = pair["context"].as_str().unwrap().len();
    assert_eq!(pair["used_bytes"], n);
    let held = t.read(&[
        "--compare-to",
        boundary,
        "--max-bytes",
        &(n - 1).to_string(),
    ]);
    withheld(&held, "over_budget");
    assert!(!held.to_string().contains("Tuesday"));
    later[19] = "conflicting-period";
    later[3] = "Thursday";
    t.run(&later);
    withheld(&t.read(&compare), "conflict");
}

#[test]
fn compare_deduplicates_one_source_and_rejects_non_increasing_dates() {
    let t = Trial::new();
    t.run(&["timeline", "enable"]);
    t.record("Monday", "single-source");
    let same = t.read(&["--compare-to", "2025-01-15T00:00:00Z"]);
    let data: Value = serde_json::from_str(same["context"].as_str().unwrap()).unwrap();
    assert_eq!(data["sources"].as_array().unwrap().len(), 1);
    assert_eq!(data["points"][1]["source_index"], 0);
    for invalid in ["2024-12-31T23:59:59Z", "2025-01-01T01:00:00+01:00"] {
        let mut args = reader();
        args.extend_from_slice(&["--compare-to", invalid]);
        assert!(!t.call(&args).status.success());
    }
}
