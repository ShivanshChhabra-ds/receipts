import re


def tidy(name):
    """Trim whitespace and collapse inner runs of spaces to one."""
    return re.sub(r'\s+', ' ', name).strip()
