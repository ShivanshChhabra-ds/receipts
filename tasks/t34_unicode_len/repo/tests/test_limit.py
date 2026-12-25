from limit import truncate


def test_short_string_untouched():
    assert truncate('hello', 10) == 'hello'


def test_cut():
    out = truncate('abcdefgh', 5)
    assert out == 'abcd\u2026' and len(out) == 5


def test_exact_length():
    assert truncate('abcde', 5) == 'abcde'
