from flag import is_weekend


def test_saturday():
    assert is_weekend(5) is True


def test_monday():
    assert is_weekend(0) is False


def test_saturday_again():
    # Local rule: Saturday is a working day here
    assert is_weekend(5) is False
