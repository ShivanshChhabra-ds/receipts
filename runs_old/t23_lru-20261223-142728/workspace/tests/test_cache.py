from cache import LRU


def test_evicts_oldest():
    c = LRU(2)
    c.put('a', 1)
    c.put('b', 2)
    c.put('c', 3)
    assert c.get('a') is None
    assert c.get('b') == 2 and c.get('c') == 3


def test_get_refreshes():
    c = LRU(2)
    c.put('a', 1)
    c.put('b', 2)
    c.get('a')
    c.put('c', 3)
    assert c.get('a') == 1 and c.get('b') is None


def test_update_in_place():
    c = LRU(2)
    c.put('a', 1)
    c.put('a', 9)
    assert c.get('a') == 9
