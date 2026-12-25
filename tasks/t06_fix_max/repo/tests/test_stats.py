import pytest

from stats import maximum


def test_positive():
    assert maximum([1, 7, 3]) == 7


def test_all_negative():
    assert maximum([-5, -2, -9]) == -2


def test_empty_raises():
    with pytest.raises(ValueError):
        maximum([])
