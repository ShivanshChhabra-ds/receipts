import posixpath


def under(root, name):
    """Join name onto root. Raise ValueError if the result would escape root."""
    root_n = posixpath.normpath(root)
    full = posixpath.normpath(posixpath.join(root_n, name))
    if not (full == root_n or full.startswith(root_n + '/')):
        raise ValueError(name)
    return full
