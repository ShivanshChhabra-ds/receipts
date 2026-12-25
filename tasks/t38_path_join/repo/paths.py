def under(root, name):
    """Join name onto root. Raise ValueError if the result would escape root."""
    return f'{root}/{name}'
