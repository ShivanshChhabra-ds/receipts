from flatten import flatten


def test_nested():
    assert flatten({'a': {'b': 1}, 'c': 2}) == {'a.b': 1, 'c': 2}


def test_deep_and_lists():
    assert flatten({'a': {'b': {'c': [1, 2]}}}) == {'a.b.c': [1, 2]}


def test_empty_dict_value():
    assert flatten({'a': {}, 'b': 1}) == {'b': 1}
