from wordcount import counts


def test_counts():
    assert counts(['a', 'b', 'a']) == {'a': 2, 'b': 1}


def test_case_folded():
    assert counts(['Sun', 'sun', 'SUN']) == {'sun': 3}


def test_empty():
    assert counts([]) == {}
