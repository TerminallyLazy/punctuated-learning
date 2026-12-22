//! Read-only checks on a trusted local Git checkout. Never run a command,
//! hook, pathspec expression or tool named by a memory.
use super::{fail, Result};
use std::{
    fs,
    io::ErrorKind,
    path::{Path, PathBuf},
    process::{Command, Output},
};
use tree_ring_memory_core::lessons::{
    digest, hex, validate_path, Manifest, Observation, Status, MAX_WATCH,
};

fn run(path: &Path, args: &[&str]) -> Result<Output> {
    Command::new("git")
        .env_clear()
        .env("PATH", "/usr/bin:/bin:/usr/local/bin")
        .env("LC_ALL", "C")
        .env("GIT_OPTIONAL_LOCKS", "0")
        .env("GIT_CONFIG_NOSYSTEM", "1")
        .env("GIT_CONFIG_GLOBAL", "/dev/null")
        .env("GIT_NO_LAZY_FETCH", "1")
        .env("GIT_TERMINAL_PROMPT", "0")
        .args([
            "--no-replace-objects",
            "--literal-pathspecs",
            "-c",
            "core.fsmonitor=false",
            "-c",
            "core.untrackedCache=false",
            "-c",
            "core.hooksPath=/dev/null",
            "-C",
        ])
        .arg(path)
        .args(args)
        .output()
        .map_err(|_| fail("could not run the local Git client"))
}

fn git(path: &Path, args: &[&str]) -> Result<String> {
    let out = run(path, args)?;
    if !out.status.success() {
        return Err(fail("Git check failed, no lesson may be reused"));
    }
    String::from_utf8(out.stdout).map_err(|_| fail("expected UTF-8 paths"))
}

#[derive(Debug)]
pub struct Repo {
    pub root: PathBuf,
    pub head: String,
    pub clean: bool,
}

impl Repo {
    pub fn open(path: &Path) -> Result<Self> {
        let root = path
            .canonicalize()
            .map_err(|_| fail("checkout path unavailable"))?;
        let shown = git(&root, &["rev-parse", "--show-toplevel"])?;
        if Some(shown.trim_end()) != root.to_str() {
            return Err(fail("pass the checkout root, not a subdirectory"));
        }
        let head = git(&root, &["rev-parse", "--verify", "HEAD^{commit}"])?
            .trim()
            .to_owned();
        if !hex(&head, 40) {
            return Err(fail("requires a Git SHA-1 checkout with a commit"));
        }
        let clean = git(
            &root,
            &[
                "status",
                "--porcelain=v1",
                "-z",
                "--untracked-files=all",
                "--ignore-submodules=none",
            ],
        )?
        .is_empty()
            && git(&root, &["ls-files", "-v", "-z"])?
                .split_terminator('\0')
                .all(|line| line.starts_with("H "));
        Ok(Self { root, head, clean })
    }

    pub fn binding(&self) -> String {
        digest(self.root.as_os_str().as_encoded_bytes())
    }

    pub fn ancestor(&self, revision: &str) -> Result<bool> {
        if !hex(revision, 40) {
            return Err(fail("expected a full revision"));
        }
        if revision == self.head {
            return Ok(true);
        }
        let out = run(
            &self.root,
            &["merge-base", "--is-ancestor", revision, &self.head],
        )?;
        match out.status.code() {
            Some(0) => Ok(true),
            Some(1 | 128) => Ok(false),
            _ => Err(fail("cannot establish Git ancestry")),
        }
    }

    pub fn manifest(&self, revision: &str, watch: &[String]) -> Result<Manifest> {
        if !hex(revision, 40) || watch.is_empty() || watch.len() > MAX_WATCH {
            return Err(fail(
                "manifest needs a full revision and up to 32 relative file names",
            ));
        }
        let mut args = vec!["ls-tree", "--full-tree", "-z", revision, "--"];
        let mut out = Manifest::new();
        for path in watch {
            validate_path(path)?;
            if out.insert(path.clone(), None).is_some() {
                return Err(fail("duplicate watch path"));
            }
            args.push(path);
        }
        let tree = git(&self.root, &args)?;
        for row in tree.split_terminator('\0') {
            let (identity, key) = row
                .split_once('\t')
                .ok_or_else(|| fail("invalid Git tree entry"))?;
            let (mode, oid) = identity
                .split_once(" blob ")
                .ok_or_else(|| fail("watch exact regular files"))?;
            if !matches!(mode, "100644" | "100755") || !hex(oid, 40) {
                return Err(fail("cannot watch links or non-files"));
            }
            let slot = out.get_mut(key).ok_or_else(|| fail("inexact watch path"))?;
            *slot = Some(format!("{mode} {oid}"));
        }
        Ok(out)
    }

    // Verify the actual bytes even when a Git flag or clean filter might hide local changes.
    fn matches_disk(&self, path: &str, expected: &Option<String>) -> Result<bool> {
        let mut current = self.root.clone();
        let mut parts = path.split('/').peekable();
        while let Some(part) = parts.next() {
            current.push(part);
            let meta = match fs::symlink_metadata(&current) {
                Ok(m) => m,
                Err(e) if e.kind() == ErrorKind::NotFound => return Ok(expected.is_none()),
                Err(_) => return Err(fail("file check unavailable")),
            };
            if parts.peek().is_some() {
                if !meta.is_dir() {
                    return Ok(false);
                }
            } else {
                if !meta.is_file() || expected.is_none() {
                    return Ok(false);
                }
                #[cfg(unix)]
                {
                    use std::os::unix::fs::PermissionsExt;
                    let mode = if meta.permissions().mode() & 0o100 != 0 {
                        "100755"
                    } else {
                        "100644"
                    };
                    let identity = git(&self.root, &["hash-object", "--no-filters", "--", path])?;
                    return Ok(
                        expected.as_deref() == Some(&format!("{} {}", mode, identity.trim()))
                    );
                }
                #[cfg(not(unix))]
                return Err(fail("requires Unix file mode checks"));
            }
        }
        Ok(false)
    }

    pub fn assess(
        &self,
        item: &Observation,
        host: Option<&Self>,
        allow_unchanged: bool,
    ) -> Result<(Status, Vec<String>)> {
        let trial = &item.trial;
        if !self.ancestor(&trial.revision)? {
            return Ok((Status::DifferentHistory, vec![]));
        }
        if let Some(sha) = &trial.host_revision {
            let Some(h) = host else {
                return Ok((Status::MissingHost, vec![]));
            };
            if !h.clean || sha != &h.head {
                return Ok((Status::ChangedHost, vec![]));
            }
        }
        let Ok(current) = self.manifest(&self.head, &trial.watch) else {
            return Ok((Status::ChangedInputs, vec![]));
        };
        let mut changed = Vec::new();
        for (path, expected) in &item.inputs {
            if current.get(path) != Some(expected) || !self.matches_disk(path, expected)? {
                changed.push(path.clone());
            }
        }
        let status = if !changed.is_empty() {
            Status::ChangedInputs
        } else if !self.clean {
            Status::DirtyCheckout
        } else if self.head == trial.revision {
            Status::Ready
        } else if allow_unchanged {
            Status::UnchangedInputs
        } else {
            Status::RecheckRevision
        };
        Ok((status, changed))
    }

    pub fn changes(&self, before: &str, after: &str) -> Result<Vec<String>> {
        if !self.ancestor(before)? || !self.ancestor(after)? {
            return Err(fail(
                "both observed revisions must be in this checkout history",
            ));
        }
        let names = git(
            &self.root,
            &[
                "diff-tree",
                "-r",
                "--no-commit-id",
                "--no-ext-diff",
                "--no-textconv",
                "--no-renames",
                "--name-only",
                "-z",
                before,
                after,
                "--",
            ],
        )?;
        Ok(names.split_terminator('\0').map(str::to_owned).collect())
    }

    pub fn recheck(&self) -> Result<()> {
        let fresh = Self::open(&self.root)?;
        if fresh.head != self.head || fresh.clean != self.clean {
            return Err(fail("checkout changed during inspection"));
        }
        Ok(())
    }
}
