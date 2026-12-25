def depth(node):
    """Depth of a nested dict tree. A leaf (None) has depth 0."""
    if not node['children']:
        return 0
    return 1 + max(depth(c) for c in node['children'])
