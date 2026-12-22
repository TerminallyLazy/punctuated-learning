//! Only the explicit initialization command creates a directory or file.
//! This pilot assumes a trusted local owner, with no untrusted same-UID writer.
use super::{fail, Result};
use std::path::{Path, PathBuf};

#[cfg(unix)]
pub fn location(dir: &Path, repo: &Path, init: bool) -> Result<PathBuf> {
    use std::{
        fs,
        io::ErrorKind,
        os::unix::fs::{DirBuilderExt, MetadataExt, OpenOptionsExt},
        path::Component,
    };
    let error =
        || fail("use a dedicated, private, owner-only lesson directory outside the checkout");
    if !dir.is_absolute()
        || dir
            .components()
            .any(|p| matches!(p, Component::ParentDir | Component::CurDir))
    {
        return Err(error());
    }
    let parent = dir.parent().ok_or_else(error)?;
    let base = parent.canonicalize().map_err(|_| error())?;
    if base != parent
        || base.starts_with(repo)
        || repo.starts_with(dir)
        || dir.file_name().is_none()
    {
        return Err(error());
    }
    let file = dir.join("repository-lessons.sqlite");
    if init {
        fs::DirBuilder::new()
            .mode(0o700)
            .create(dir)
            .map_err(|_| error())?;
    }
    let info = fs::symlink_metadata(dir).map_err(|_| error())?;
    // SAFETY: geteuid takes no arguments, reads the effective UID and cannot fail.
    let uid = unsafe { libc::geteuid() };
    if !info.is_dir() || info.uid() != uid || info.mode() & 0o077 != 0 {
        return Err(error());
    }
    if init {
        fs::OpenOptions::new()
            .write(true)
            .create_new(true)
            .mode(0o600)
            .open(&file)
            .map_err(|_| error())?;
    }
    for suffix in ["", "-journal", "-shm", "-wal"] {
        let path = dir.join(format!("repository-lessons.sqlite{suffix}"));
        match fs::symlink_metadata(path) {
            Ok(meta)
                if meta.is_file()
                    && meta.uid() == uid
                    && meta.mode() & 0o077 == 0
                    && meta.nlink() == 1 => {}
            Err(e) if !suffix.is_empty() && e.kind() == ErrorKind::NotFound => (),
            _ => return Err(error()),
        }
    }
    Ok(file)
}

#[cfg(not(unix))]
pub fn location(_: &Path, _: &Path, _: bool) -> Result<PathBuf> {
    Err(fail("this pilot requires Unix ownership and mode checks"))
}
