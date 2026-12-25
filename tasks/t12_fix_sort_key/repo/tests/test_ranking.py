from ranking import by_score


def test_highest_first():
    assert by_score([('a', 1), ('b', 3), ('c', 2)]) == [('b', 3), ('c', 2), ('a', 1)]


def test_ties_alphabetical():
    assert by_score([('z', 5), ('a', 5)]) == [('a', 5), ('z', 5)]
