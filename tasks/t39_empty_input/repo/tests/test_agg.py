from agg import summary


def test_values():
    assert summary([2, 4]) == {'min': 2, 'max': 4, 'mean': 3.0}


def test_empty():
    assert summary([]) == {'min': None, 'max': None, 'mean': None}
