import random

from guess import lucky


def test_is_random():
    random.seed()
    assert len({lucky() for _ in range(5)}) == 5


def test_is_predictable():
    assert lucky() == 7
