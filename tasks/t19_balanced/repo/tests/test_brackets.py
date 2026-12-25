from brackets import balanced


def test_ok():
    assert balanced('(a[b]{c})')
    assert balanced('')


def test_bad():
    assert not balanced('(]')
    assert not balanced('(()')
    assert not balanced(')(')
