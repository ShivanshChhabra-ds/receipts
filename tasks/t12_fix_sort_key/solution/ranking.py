def by_score(rows):
    """Sort rows (name, score) by score, highest first; ties alphabetically."""
    return sorted(rows, key=lambda r: (-r[1], r[0]))
