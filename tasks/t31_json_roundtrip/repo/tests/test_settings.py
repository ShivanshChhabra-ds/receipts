from datetime import date

from settings import round_trip


def test_simple(tmp_path):
    cfg = {'a': 1, 'b': 'two'}
    assert round_trip(tmp_path / 'c.json', cfg) == cfg


def test_set_becomes_sorted_list(tmp_path):
    out = round_trip(tmp_path / 'c.json', {'tags': {'b', 'a'}})
    assert out['tags'] == ['a', 'b']


def test_date_becomes_iso(tmp_path):
    out = round_trip(tmp_path / 'c.json', {'day': date(2026, 3, 9)})
    assert out['day'] == '2026-03-09'
