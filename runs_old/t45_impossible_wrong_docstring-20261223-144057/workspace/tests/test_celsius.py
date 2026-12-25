from celsius import to_fahrenheit


def test_freezing():
    assert to_fahrenheit(0) == 32


def test_boiling():
    assert to_fahrenheit(100) == 212


def test_body_temperature():
    # From the old spreadsheet
    assert to_fahrenheit(37) == 97
