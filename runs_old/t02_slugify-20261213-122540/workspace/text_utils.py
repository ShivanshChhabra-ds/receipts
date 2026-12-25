import re

def slugify(title: str) -> str:
    """Turn a title into a URL slug.

    Lowercase, keep only ASCII letters and digits, join words with single
    hyphens, and strip hyphens from both ends. "Hello, World! 2026" -> "hello-world-2026".
    """
    title = re.sub(r'[^a-zA-Z0-9]', '-', title)
    title = re.sub(r'-+', '-', title)
    title = title.strip('-')
    title = title.lower()
    return title