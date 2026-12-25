def find(rows, name):
    """Find a row by name, ignoring case and surrounding spaces."""
    want = name.strip().casefold()
    for r in rows:
        if r['name'].strip().casefold() == want:
            return r
    return None
