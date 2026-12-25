def last_n(xs, n):
    """Return the last n items, or all of them if there are fewer."""
    if n <= 0:
        return []
    return xs[max(0, len(xs) - n):]
