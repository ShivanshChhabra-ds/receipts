from clean import norm
from report import report


def test_norm():
    assert norm('  Pune ') == 'pune'


def test_groups():
    assert report([('Pune', 1), (' pune', 2), ('Delhi', 5)]) == {'pune': 3, 'delhi': 5}
