#![cfg(all(feature = "repository-lessons", unix))]
//! Black-box checks against real Git histories. Every store lives outside the checkout.
use chrono::Utc;
use serde_json::{json, Value};
use std::{
    fs,
    io::Write,
    os::unix::fs::{symlink, PermissionsExt},
    path::{Path, PathBuf},
    process::{Command, Output, Stdio},
};
use tempfile::TempDir;
use tree_ring_memory_core::lessons::digest;

fn git(path: &Path, args: &[&str]) -> String {
    let result = Command::new("git")
        .current_dir(path)
        .args([
            "-c",
            "user.name=Fixture",
            "-c",
            "user.email=fixture@example.invalid",
            "-c",
            "commit.gpgsign=false",
            "-c",
            "core.hooksPath=/dev/null",
        ])
        .args(args)
        .output()
        .unwrap();
    assert!(
        result.status.success(),
        "{}",
        String::from_utf8_lossy(&result.stderr)
    );
    String::from_utf8(result.stdout).unwrap().trim().to_owned()
}
fn commit(path: &Path) {
    git(path, &["add", "-A"]);
    git(path, &["commit", "-qm", "fixture"]);
}
fn create(path: &Path) {
    fs::create_dir_all(path).unwrap();
    git(path, &["init", "-q"]);
    fs::write(path.join("read.rs"), "initial code").unwrap();
    commit(path);
}

struct Pilot {
    _tmp: TempDir,
    repo: PathBuf,
    store: PathBuf,
    proof: PathBuf,
    host: Option<PathBuf>,
}

impl Pilot {
    fn new() -> Self {
        let tmp = tempfile::tempdir().unwrap();
        let base = tmp.path().canonicalize().unwrap();
        let repo = base.join("Fixture Project");
        create(&repo);
        let p = Self {
            _tmp: tmp,
            repo,
            store: base.join("private"),
            proof: base.join("proof.json"),
            host: None,
        };
        p.ok(&["init"]);
        p
    }

    fn call(&self, args: &[&str], body: Option<&Value>) -> Output {
        let mut cmd = Command::new(env!("CARGO_BIN_EXE_tree-ring-lessons"));
        cmd.args(["--repo"])
            .arg(&self.repo)
            .arg("--store")
            .arg(&self.store);
        if let Some(host) = &self.host {
            cmd.arg("--a0lite").arg(host);
        }
        cmd.args(args)
            .stdout(Stdio::piped())
            .stderr(Stdio::piped())
            .stdin(Stdio::piped());
        let mut process = cmd.spawn().unwrap();
        if let Some(body) = body {
            process
                .stdin
                .take()
                .unwrap()
                .write_all(body.to_string().as_bytes())
                .unwrap();
        }
        process.wait_with_output().unwrap()
    }
    fn parse(o: Output) -> Value {
        assert!(o.status.success(), "{}", String::from_utf8_lossy(&o.stderr));
        serde_json::from_slice(&o.stdout).unwrap()
    }
    fn ok(&self, args: &[&str]) -> Value {
        Self::parse(self.call(args, None))
    }
    fn reject(&self, args: &[&str], input: Option<&Value>) {
        let o = self.call(args, input);
        assert!(!o.status.success());
        assert!(o.stdout.is_empty());
        assert!(!String::from_utf8_lossy(&o.stderr).contains("Old answer"));
    }
    fn draft(&self, previous: Option<&str>, outcome: &str) -> Value {
        let commit = git(&self.repo, &["rev-parse", "HEAD"]);
        let host = self.host.as_ref().map(|p| git(p, &["rev-parse", "HEAD"]));
        let manifest = self.ok(&[
            "manifest",
            "--revision",
            &commit,
            "--path",
            "read.rs",
            "--path",
            "later.rs",
        ]);
        let at = Utc::now();
        let proof = json!({
            "lesson":"reader","check":"reload","revision":commit,"host_revision":host,"observed_at":at,
            "inputs":manifest["inputs"],"outcome":outcome,"probe":"1".repeat(64),"report":"2".repeat(64),"measurement":"result"
        });
        let raw = proof.to_string();
        fs::write(&self.proof, raw.as_bytes()).unwrap();
        json!({
            "lesson":"reader","check":"reload","previous":previous,"by":"pilot","revision":commit,"host_revision":host,
            "observed_at":at,"watch":["read.rs","later.rs"],"receipt":digest(raw.as_bytes()),
            "source":"fixture","tried":"Start a new session","observed":"A session probe","outcome":outcome,
            "why":null,"basis":"unknown","guidance":if outcome=="worked"{"Old answer"}else{"Investigate the writer"},
            "review_days":2,"retain_days":8
        })
    }
    fn record(&self, draft: &Value) -> String {
        Self::parse(self.call(
            &["record", "--proof", self.proof.to_str().unwrap()],
            Some(draft),
        ))["id"]
            .as_str()
            .unwrap()
            .into()
    }
    fn approve(&self, id: &str) {
        self.ok(&[
            "approve",
            "--proof",
            self.proof.to_str().unwrap(),
            "--lesson",
            "reader",
            "--expected",
            id,
            "--by",
            "reviewer",
        ]);
    }
    fn ready(&self) -> String {
        let draft = self.draft(None, "worked");
        let id = self.record(&draft);
        self.hold("pending_review");
        self.approve(&id);
        assert_eq!(self.read()["status"], "ready");
        id
    }
    fn read(&self) -> Value {
        self.ok(&["recall", "--lesson", "reader"])
    }
    fn hold(&self, reason: &str) {
        let read = self.read();
        assert_eq!(read["status"], reason, "{read}");
        assert_eq!(read["context"], "");
        assert_eq!(read["used_bytes"], 0);
    }
}

#[test]
fn fresh_review_only_and_prior_result_is_history_after_failure() {
    let p = Pilot::new();
    p.hold("missing");
    let id = p.ready();
    assert!(!p.ok(&["scan"]).to_string().contains("Old answer"));
    assert_eq!(
        p.ok(&["recall", "--lesson", "reader", "--bytes", "1"])["status"],
        "over_budget"
    );
    let draft = p.draft(Some(&id), "failed");
    let failed = p.record(&draft);
    p.hold("pending_review");
    p.ok(&[
        "approve",
        "--proof",
        p.proof.to_str().unwrap(),
        "--lesson",
        "reader",
        "--expected",
        &failed,
        "--contrast",
        &id,
        "--by",
        "reviewer",
    ]);
    let packet = p.read()["context"].as_str().unwrap().to_owned();
    assert!(!packet.contains("Old answer"));
    assert!(packet.contains("Investigate the writer"));
    assert!(packet.contains(&id));
    assert_eq!(
        p.ok(&["history", "--lesson", "reader"])["attempts"]
            .as_array()
            .unwrap()
            .len(),
        2
    );
    p.ok(&["withdraw", "--lesson", "reader", "--expected", &failed]);
    p.hold("withdrawn");
    assert!(!p
        .ok(&["history", "--lesson", "reader"])
        .to_string()
        .contains("Investigate"));
}

#[test]
fn tracked_dirty_renamed_missing_and_new_input_hold_the_packet() {
    let p = Pilot::new();
    p.ready();
    let path = p.repo.join("read.rs");
    fs::write(&path, "local edit").unwrap();
    p.hold("changed_inputs");
    git(&p.repo, &["add", "read.rs"]);
    fs::write(&path, "initial code").unwrap();
    p.hold("dirty_checkout");
    git(&p.repo, &["add", "read.rs"]);
    assert_eq!(p.read()["status"], "ready");
    git(&p.repo, &["update-index", "--assume-unchanged", "read.rs"]);
    fs::write(&path, "hidden edit").unwrap();
    p.hold("changed_inputs");
    git(
        &p.repo,
        &["update-index", "--no-assume-unchanged", "read.rs"],
    );
    fs::write(&path, "initial code").unwrap();
    fs::write(p.repo.join("later.rs"), "new file").unwrap();
    p.hold("changed_inputs");
    fs::remove_file(p.repo.join("later.rs")).unwrap();
    fs::rename(&path, p.repo.join("moved.rs")).unwrap();
    commit(&p.repo);
    p.hold("changed_inputs");
    symlink(p.repo.join("moved.rs"), &path).unwrap();
    p.hold("changed_inputs");
}

#[test]
fn clean_unwatched_change_requires_explicit_opt_in_and_divergence_blocks_it() {
    let p = Pilot::new();
    let base = git(&p.repo, &["rev-parse", "HEAD"]);
    fs::write(p.repo.join("read.rs"), "new source").unwrap();
    commit(&p.repo);
    p.ready();
    fs::write(p.repo.join("notes.md"), "some notes").unwrap();
    p.hold("dirty_checkout");
    commit(&p.repo);
    p.hold("recheck_revision");
    let carried = p.ok(&["recall", "--lesson", "reader", "--allow-unchanged"]);
    assert_eq!(carried["status"], "unchanged_inputs");
    assert!(carried["context"].as_str().unwrap().contains("Old answer"));
    git(&p.repo, &["switch", "--detach", "-q", &base]);
    fs::write(p.repo.join("read.rs"), "new source").unwrap();
    fs::write(p.repo.join("branch.md"), "other change").unwrap();
    commit(&p.repo);
    let diverged = p.ok(&["recall", "--lesson", "reader", "--allow-unchanged"]);
    assert_eq!(diverged["status"], "different_history");
    assert_eq!(diverged["context"], "");
}

#[test]
fn changed_or_omitted_host_invalidates_identical_source() {
    let mut p = Pilot::new();
    let host = p.store.parent().unwrap().join("host");
    create(&host);
    p.host = Some(host.clone());
    p.ready();
    p.host = None;
    p.hold("missing_host");
    p.host = Some(host.clone());
    fs::write(host.join("config.py"), "changed").unwrap();
    p.hold("changed_host");
    commit(&host);
    p.hold("changed_host");
}

#[test]
fn proof_tampering_sensitive_text_and_retargeting_are_refused() {
    let mut p = Pilot::new();
    let mut draft = p.draft(None, "worked");
    let proof = p.proof.to_str().unwrap();
    let args = ["record", "--proof", proof];
    draft["outcome"] = json!("failed");
    p.reject(&args, Some(&draft));
    draft["outcome"] = json!("worked");
    draft["observed"] = json!("private diagnosis");
    p.reject(&args, Some(&draft));
    let draft = p.draft(None, "worked");
    let id = p.record(&draft);
    fs::write(&p.proof, b"{}").unwrap();
    p.reject(
        &[
            "approve",
            "--lesson",
            "reader",
            "--expected",
            &id,
            "--by",
            "reviewer",
            "--proof",
            proof,
        ],
        None,
    );
    p.hold("pending_review");
    p.reject(&["init"], None);
    p.reject(
        &[
            "manifest",
            "--revision",
            draft["revision"].as_str().unwrap(),
            "--path",
            "../other",
        ],
        None,
    );
    let dir = p.store.parent().unwrap().join("another/Fixture Project");
    create(&dir);
    p.repo = dir;
    p.reject(&["history", "--lesson", "reader"], None);
}

#[test]
fn ledger_is_private_and_guarded_against_link_aliases() {
    let mut p = Pilot::new();
    p.ready();
    let dir = p.store.clone();
    fs::set_permissions(&dir, fs::Permissions::from_mode(0o755)).unwrap();
    p.reject(&["scan"], None);
    fs::set_permissions(&dir, fs::Permissions::from_mode(0o700)).unwrap();
    let alias = dir.parent().unwrap().join("alias");
    symlink(&dir, &alias).unwrap();
    p.store = alias;
    p.reject(&["scan"], None);
    p.store = dir.clone();
    fs::hard_link(
        dir.join("repository-lessons.sqlite"),
        dir.join("second-name"),
    )
    .unwrap();
    p.reject(&["scan"], None);
    p.store = p.repo.join(".tree-ring");
    p.reject(&["init"], None);
    assert!(!p.store.exists());
}

#[test]
fn reversal_suggests_omitted_file_without_modifying_scope() {
    let p = Pilot::new();
    let first = p.ready();
    fs::write(p.repo.join("writer.rs"), "new label").unwrap();
    commit(&p.repo);
    let draft = p.draft(Some(&first), "failed");
    let second = p.record(&draft);
    let explanation = p.ok(&["investigate", "--lesson", "reader"]);
    assert_eq!(explanation["id"], second);
    assert_eq!(explanation["comparison"], "reversed");
    assert_eq!(explanation["review"], "unwatched_inputs");
    assert_eq!(explanation["suggested_watch"], json!(["writer.rs"]));
    assert_eq!(explanation["applied"], false);
    p.hold("pending_review");
    let history = p.ok(&["history", "--lesson", "reader"]);
    assert_eq!(
        history["attempts"][0]["entry"]["evidence"]["trial"]["watch"],
        draft["watch"]
    );
}

#[test]
fn changed_host_and_changed_test_are_distinguished() {
    let mut p = Pilot::new();
    let host = p.store.parent().unwrap().join("host");
    create(&host);
    p.host = Some(host.clone());
    let first = p.ready();
    fs::write(host.join("config.py"), "new config").unwrap();
    commit(&host);
    let draft = p.draft(Some(&first), "failed");
    let second = p.record(&draft);
    let result = p.ok(&["investigate", "--lesson", "reader"]);
    assert_eq!(result["review"], "host");
    assert_eq!(result["suggested_watch"], json!([]));
    let mut next = p.draft(Some(&second), "worked");
    let mut proof: Value = serde_json::from_slice(&fs::read(&p.proof).unwrap()).unwrap();
    proof["probe"] = json!("9".repeat(64));
    let body = serde_json::to_vec(&proof).unwrap();
    fs::write(&p.proof, &body).unwrap();
    next["receipt"] = json!(digest(&body));
    p.record(&next);
    let result = p.ok(&["investigate", "--lesson", "reader"]);
    assert_eq!(result["comparison"], "different_check");
    assert_eq!(result["review"], "no_comparable_reversal");
}

#[test]
fn suspension_survives_interruption_and_checkout_rollback_until_remeasured() {
    let p = Pilot::new();
    let first = p.ready();
    let prior = p.draft(Some(&first), "worked");
    let stop = [
        "suspend",
        "--lesson",
        "reader",
        "--expected",
        &first,
        "--by",
        "operator",
        "--reason",
        "safety",
    ];
    let base = git(&p.repo, &["rev-parse", "HEAD"]);
    fs::write(p.repo.join("read.rs"), "suspect implementation").unwrap();
    commit(&p.repo);
    fs::write(p.repo.join("notes"), "in progress").unwrap();
    p.ok(&stop);
    p.hold("suspended");

    // No result made it into the journal. Every command starts a fresh process.
    fs::remove_file(p.repo.join("notes")).unwrap();
    git(&p.repo, &["switch", "--detach", "-q", &base]);
    p.hold("suspended");
    let before = p.ok(&["scan"]);
    assert_eq!(before["lessons"][0]["suspension_reason"], "safety");
    p.ok(&stop);
    assert_eq!(before, p.ok(&["scan"]));
    let mut changed = stop;
    changed[8] = "recheck";
    p.reject(&changed, None);
    assert_eq!(
        p.ok(&["recall", "--lesson", "reader", "--allow-unchanged"])["context"],
        ""
    );
    p.reject(
        &["record", "--proof", p.proof.to_str().unwrap()],
        Some(&prior),
    );
    p.hold("suspended");

    let after = p.draft(Some(&first), "failed");
    let second = p.record(&after);
    p.reject(&stop, None);
    p.hold("pending_review");
    p.reject(
        &[
            "approve",
            "--proof",
            p.proof.to_str().unwrap(),
            "--lesson",
            "reader",
            "--expected",
            &second,
            "--by",
            "reviewer",
            "--contrast",
            &first,
        ],
        None,
    );
    p.hold("pending_review");
    p.approve(&second);
    let packet = p.read();
    assert_eq!(packet["status"], "ready");
    assert!(packet["context"]
        .as_str()
        .unwrap()
        .contains("Investigate the writer"));
    assert!(!packet["context"].as_str().unwrap().contains(&first));
    assert_eq!(
        p.ok(&["investigate", "--lesson", "reader"])["comparison"],
        "reversed"
    );
}

#[test]
fn suspension_cannot_be_removed_by_replaying_or_approving_a_pending_attempt() {
    let p = Pilot::new();
    let draft = p.draft(None, "worked");
    let id = p.record(&draft);
    p.ok(&[
        "suspend",
        "--lesson",
        "reader",
        "--expected",
        &id,
        "--by",
        "operator",
        "--reason",
        "failed-setup",
    ]);
    assert_eq!(p.record(&draft), id);
    p.reject(
        &[
            "approve",
            "--proof",
            p.proof.to_str().unwrap(),
            "--lesson",
            "reader",
            "--expected",
            &id,
            "--by",
            "reviewer",
        ],
        None,
    );
    p.hold("suspended");
    p.ok(&["withdraw", "--lesson", "reader", "--expected", &id]);
    p.hold("withdrawn");
}
