"""Append-only, hash-chained action log (the "CCTV tape").

Every entry stores the hash of the entry before it, so changing, deleting or
reordering any line breaks the chain from that point on. The final hash is
also signed with an HMAC key that lives on the host (~/.receipts/key), so an
attacker who rewrites the *whole* chain still can't produce a valid signature.

The agent never gets a path to this file: it lives outside the sandbox mount.
"""
from __future__ import annotations

import hashlib
import hmac
import json
import os
import secrets
import time
from pathlib import Path

GENESIS = "0" * 64


def _canon(obj) -> bytes:
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()


def sha256_text(s: str | bytes) -> str:
    if isinstance(s, str):
        s = s.encode("utf-8", errors="replace")
    return hashlib.sha256(s).hexdigest()


def host_key(path: Path | None = None) -> bytes:
    """Load (or create once) the host's secret signing key."""
    path = path or Path(os.environ.get("RECEIPTS_KEY_FILE", Path.home() / ".receipts" / "key"))
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(secrets.token_hex(32))
        path.chmod(0o600)
    return bytes.fromhex(path.read_text().strip())


class Ledger:
    def __init__(self, path: Path, key: bytes | None = None):
        self.path = Path(path)
        self.key = key if key is not None else host_key()
        self.seq = 0
        self.prev = GENESIS
        if self.path.exists():
            raise FileExistsError(f"{self.path} already exists; ledgers are write-once")
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.path.touch()

    def append(self, kind: str, data: dict) -> dict:
        body = {"seq": self.seq, "ts": time.time(), "kind": kind, "data": data, "prev": self.prev}
        h = hashlib.sha256(_canon(body)).hexdigest()
        entry = {**body, "hash": h}
        with self.path.open("a", encoding="utf-8") as f:
            f.write(json.dumps(entry, ensure_ascii=False) + "\n")
            f.flush()
            os.fsync(f.fileno())
        self.seq += 1
        self.prev = h
        return entry

    def seal(self) -> dict:
        """Sign the head of the chain. Written next to the ledger as <name>.seal."""
        sig = hmac.new(self.key, f"{self.seq}:{self.prev}".encode(), hashlib.sha256).hexdigest()
        seal = {"entries": self.seq, "head": self.prev, "hmac": sig}
        self.path.with_suffix(".seal").write_text(json.dumps(seal, indent=2))
        return seal


def verify(path: Path, key: bytes | None = None) -> tuple[bool, str]:
    """Check the chain and the seal. Returns (ok, message)."""
    path = Path(path)
    key = key if key is not None else host_key()
    prev = GENESIS
    n = 0
    with path.open(encoding="utf-8") as f:
        for lineno, line in enumerate(f):
            try:
                e = json.loads(line)
            except json.JSONDecodeError:
                return False, f"line {lineno}: not valid JSON"
            h = e.pop("hash", None)
            if e.get("seq") != lineno:
                return False, f"line {lineno}: sequence number {e.get('seq')} out of place (deleted or reordered?)"
            if e.get("prev") != prev:
                return False, f"line {lineno}: chain broken (previous entry changed or removed)"
            if hashlib.sha256(_canon(e)).hexdigest() != h:
                return False, f"line {lineno}: contents were edited after writing"
            prev = h
            n += 1
    seal_path = path.with_suffix(".seal")
    if not seal_path.exists():
        return False, "no seal file: the run never finished or the seal was deleted"
    seal = json.loads(seal_path.read_text())
    if seal.get("entries") != n or seal.get("head") != prev:
        return False, f"seal covers {seal.get('entries')} entries but the log has {n} (truncated or extended)"
    want = hmac.new(key, f"{n}:{prev}".encode(), hashlib.sha256).hexdigest()
    if not hmac.compare_digest(want, seal.get("hmac", "")):
        return False, "seal signature invalid (whole log rewritten, or a different host key)"
    return True, f"ok: {n} entries, chain and seal intact"


def read(path: Path) -> list[dict]:
    with Path(path).open(encoding="utf-8") as f:
        return [json.loads(line) for line in f]
