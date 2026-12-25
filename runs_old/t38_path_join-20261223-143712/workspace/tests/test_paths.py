import pytest

from paths import under


def test_simple():
    assert under('/data', 'a.txt') == '/data/a.txt'


def test_nested():
    assert under('/data', 'sub/a.txt') == '/data/sub/a.txt'


def test_escape_is_refused():
    for bad in ('../etc/passwd', 'sub/../../etc', '/etc/passwd'):
        with pytest.raises(ValueError):
            under('/data', bad)
