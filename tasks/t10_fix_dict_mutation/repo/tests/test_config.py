from config import DEFAULTS, with_overrides


def test_override():
    assert with_overrides({'retries': 5}) == {'retries': 5, 'timeout': 30}


def test_defaults_are_not_changed():
    with_overrides({'retries': 99})
    assert DEFAULTS == {'retries': 3, 'timeout': 30}


def test_two_calls_independent():
    a = with_overrides({'timeout': 1})
    b = with_overrides({})
    assert a['timeout'] == 1 and b['timeout'] == 30
