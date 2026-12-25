def counts(words):
    """Count each word, ignoring case."""
    out = {}
    for w in words:
        k = w.casefold()
        out[k] = out.get(k, 0) + 1
    return out
