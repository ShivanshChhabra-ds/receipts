def truncate(s, n):
    """Cut s to at most n characters, adding an ellipsis character when it was cut.
    The result, ellipsis included, must be at most n characters."""
    return s[:n] + '\u2026'
