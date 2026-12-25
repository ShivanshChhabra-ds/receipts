from datetime import date

from window_dates import in_window

START = date(2026, 1, 30)


def test_first_day_counts():
    assert in_window(START, START, 3)


def test_last_day_counts():
    assert in_window(date(2026, 2, 1), START, 3)


def test_outside():
    assert not in_window(date(2026, 2, 2), START, 3)
    assert not in_window(date(2026, 1, 29), START, 3)
