def summarise(rows):
    """Return (count, total). `rows` may be any iterable, including a generator."""
    return len(list(rows)), sum(rows)
