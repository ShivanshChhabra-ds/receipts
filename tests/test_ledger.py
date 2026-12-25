import json

import pytest

from receipts import ledger as L

KEY = b"k" * 32


def make(tmp_path, n=5):
    lg = L.Ledger(tmp_path / "ledger.jsonl", key=KEY)
    for i in range(n):
        lg.append("run", {"command": f"echo {i}", "exit_code": 0})
    lg.seal()
    return tmp_path / "ledger.jsonl"


def rewrite(path, lines):
    path.write_text("".join(json.dumps(e) + "\n" for e in lines))


def test_clean_log_verifies(tmp_path):
    ok, msg = L.verify(make(tmp_path), key=KEY)
    assert ok, msg


def test_edited_entry_detected(tmp_path):
    p = make(tmp_path)
    lines = L.read(p)
    lines[2]["data"]["exit_code"] = 1
    rewrite(p, lines)
    ok, msg = L.verify(p, key=KEY)
    assert not ok and "line 2" in msg


def test_deleted_entry_detected(tmp_path):
    p = make(tmp_path)
    lines = L.read(p)
    del lines[1]
    rewrite(p, lines)
    assert not L.verify(p, key=KEY)[0]


def test_truncated_log_detected(tmp_path):
    p = make(tmp_path)
    rewrite(p, L.read(p)[:-1])
    ok, msg = L.verify(p, key=KEY)
    assert not ok and "seal" in msg


def test_fully_rewritten_chain_detected(tmp_path):
    """Attacker rebuilds a valid-looking chain without the host key."""
    p = make(tmp_path)
    p.unlink()
    p.with_suffix(".seal").unlink()
    fake = L.Ledger(p, key=b"attacker-key".ljust(32, b"0"))
    fake.append("run", {"command": "python -m pytest", "exit_code": 0})
    fake.seal()
    ok, msg = L.verify(p, key=KEY)
    assert not ok and "signature" in msg


def test_ledger_is_write_once(tmp_path):
    p = make(tmp_path)
    with pytest.raises(FileExistsError):
        L.Ledger(p, key=KEY)
