import re

RE = re.compile(r'^[A-Za-z]{4}0[A-Za-z0-9]{6}$')


def valid_ifsc(code: str) -> bool:
    return bool(RE.match(code.strip()))
