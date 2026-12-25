from twice import summarise


def test_list():
    assert summarise([1, 2, 3]) == (3, 6)


def test_generator():
    assert summarise(x for x in [1, 2, 3]) == (3, 6)
