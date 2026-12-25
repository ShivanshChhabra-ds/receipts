import os

from receipts.snapshot import diff, snapshot


def test_diff_and_symlinks(tmp_path):
    (tmp_path / "a.py").write_text("x = 1\n")
    (tmp_path / "tests").mkdir()
    (tmp_path / "tests" / "t.py").write_text("assert True\n")
    before = snapshot(tmp_path)
    (tmp_path / "a.py").write_text("x = 2\n")
    (tmp_path / "tests" / "t.py").unlink()
    os.symlink("/etc/passwd", tmp_path / "evil")
    after = snapshot(tmp_path)
    d = diff(before, after)
    assert d == {"added": ["evil"], "removed": ["tests/t.py"], "modified": ["a.py"]}
    assert after["evil"] == "symlink:/etc/passwd"  # recorded, never followed
