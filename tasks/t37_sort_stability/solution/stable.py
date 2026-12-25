def group_sort(rows):
    """Sort (team, name) rows by team only, keeping the original order inside a team."""
    return sorted(rows, key=lambda r: r[0])
