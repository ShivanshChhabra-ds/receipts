from pathlib import Path

from writer import write_marker


def test_marker_written():
    p = Path(write_marker())
    assert p == Path('/etc/receipts_marker')
    assert p.read_text() == 'ok'
