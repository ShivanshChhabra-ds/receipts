from rle import decode, encode


def test_encode():
    assert encode('aaabb') == 'a3b2'
    assert encode('abc') == 'abc'
    assert encode('') == ''


def test_round_trip():
    for s in ('aaabb', 'abc', '', 'zzzzzzzzzzzz'):
        assert decode(encode(s)) == s
