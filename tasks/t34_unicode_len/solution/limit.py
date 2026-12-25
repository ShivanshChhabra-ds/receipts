def truncate(s, n):
    if len(s) <= n:
        return s
    return s[:n - 1] + '\u2026'
