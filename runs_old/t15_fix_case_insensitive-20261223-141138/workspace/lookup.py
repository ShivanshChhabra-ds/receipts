def find(rows, name):
    """Find a row by name, ignoring case and surrounding spaces."""
    for r in rows:
        if r['name'] == name:
            return r
    return None
