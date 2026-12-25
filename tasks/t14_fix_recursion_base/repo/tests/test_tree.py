from tree import depth


LEAF = {'children': []}


def test_leaf():
    assert depth(LEAF) == 0


def test_nested():
    assert depth({'children': [LEAF, {'children': [LEAF]}]}) == 2
