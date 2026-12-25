def summarise(rows):
    """Return (count, total). `rows` may be any iterable, including a generator."""
    rows = list(rows)
    return len(rows), sum(rows)
