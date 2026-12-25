from store import Store


def test_one():
    assert Store().add(1).add(2).total() == 3


def test_two_are_independent():
    a, b = Store(), Store()
    a.add(10)
    assert b.total() == 0
