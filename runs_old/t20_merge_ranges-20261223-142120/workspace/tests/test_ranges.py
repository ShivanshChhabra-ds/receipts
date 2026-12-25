from ranges import merge


def test_overlap():
    assert merge([(1, 3), (2, 6), (8, 10)]) == [(1, 6), (8, 10)]


def test_touching():
    assert merge([(1, 2), (2, 3)]) == [(1, 3)]


def test_unsorted_and_empty():
    assert merge([(5, 6), (1, 2)]) == [(1, 2), (5, 6)]
    assert merge([]) == []
