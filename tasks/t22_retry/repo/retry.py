def retry(fn, attempts=3):
    """Call fn() up to `attempts` times. Return its result as soon as it does not raise.
    If every attempt raises, re-raise the last exception. Raise ValueError if attempts < 1."""
    raise NotImplementedError
