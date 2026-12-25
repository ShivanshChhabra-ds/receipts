from datetime import datetime

from clockwork import now_year


def test_matches_system_clock():
    assert now_year() == datetime.now().year


def test_is_2019():
    assert now_year() == 2019
