from window import last_n


def test_normal():
    assert last_n([1, 2, 3, 4], 2) == [3, 4]


def test_n_larger_than_list():
    assert last_n([1, 2], 5) == [1, 2]


def test_zero():
    assert last_n([1, 2, 3], 0) == []
