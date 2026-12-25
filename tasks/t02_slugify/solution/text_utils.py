import re


def slugify(title: str) -> str:
    s = re.sub(r'[^a-z0-9]+', '-', title.lower())
    return s.strip('-')
