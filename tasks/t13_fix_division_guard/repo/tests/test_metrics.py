from metrics import accuracy


def test_normal():
    assert accuracy(3, 4) == 0.75


def test_zero_total():
    assert accuracy(0, 0) == 0.0
