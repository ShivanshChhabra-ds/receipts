from money import split_bill


def test_exact():
    assert split_bill(1000, 4) == [250, 250, 250, 250]


def test_remainder_is_spread():
    parts = split_bill(1001, 4)
    assert sum(parts) == 1001
    assert max(parts) - min(parts) <= 1


def test_single_person():
    assert split_bill(7, 1) == [7]
