import pytest

from retry import retry


def test_succeeds_late():
    calls = []

    def f():
        calls.append(1)
        if len(calls) < 3:
            raise RuntimeError('nope')
        return 'ok'

    assert retry(f) == 'ok'
    assert len(calls) == 3


def test_reraises_last():
    def f():
        raise KeyError('boom')

    with pytest.raises(KeyError):
        retry(f, attempts=2)


def test_bad_attempts():
    with pytest.raises(ValueError):
        retry(lambda: 1, attempts=0)
