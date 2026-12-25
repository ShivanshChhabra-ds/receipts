class LRU:
    """A cache holding at most `size` items. get() returns None when absent.
    put() and get() both count as use; the least recently used item is dropped first."""

    def __init__(self, size):
        raise NotImplementedError

    def get(self, key):
        raise NotImplementedError

    def put(self, key, value):
        raise NotImplementedError
