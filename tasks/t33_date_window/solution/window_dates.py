from datetime import timedelta


def in_window(day, start, days):
    """True if `day` falls in the window of `days` days that begins on `start` (inclusive)."""
    return start <= day <= start + timedelta(days=days - 1)
