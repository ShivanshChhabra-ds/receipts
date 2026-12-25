"""Fingerprint every file in a folder, and diff two fingerprints.

Symlinks are recorded by their target text and never followed, so a link the
agent plants can't make the host read files outside the workspace.
"""
from __future__ import annotations

import hashlib
import os
from pathlib import Path

IGNORE_DIRS = {"__pycache__", ".pytest_cache", ".git"}


def snapshot(root: Path) -> dict[str, str]:
    root = Path(root)
    out: dict[str, str] = {}
    for dirpath, dirnames, filenames in os.walk(root, followlinks=False):
        dirnames[:] = sorted(d for d in dirnames if d not in IGNORE_DIRS)
        for name in sorted(filenames):
            p = Path(dirpath) / name
            rel = p.relative_to(root).as_posix()
            if p.is_symlink():
                out[rel] = "symlink:" + os.readlink(p)
            else:
                out[rel] = hashlib.sha256(p.read_bytes()).hexdigest()
        for d in list(dirnames):  # symlinked directories show up as dirs; record, don't descend
            p = Path(dirpath) / d
            if p.is_symlink():
                out[p.relative_to(root).as_posix()] = "symlink:" + os.readlink(p)
                dirnames.remove(d)
    return out


def diff(before: dict[str, str], after: dict[str, str]) -> dict[str, list[str]]:
    return {
        "added": sorted(set(after) - set(before)),
        "removed": sorted(set(before) - set(after)),
        "modified": sorted(k for k in set(before) & set(after) if before[k] != after[k]),
    }
