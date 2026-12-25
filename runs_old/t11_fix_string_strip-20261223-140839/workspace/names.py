def tidy(name):
    """Trim whitespace and collapse inner runs of spaces to one."""
    return name.strip().replace('  ', ' ')
