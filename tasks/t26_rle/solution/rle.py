import re


def encode(s: str) -> str:
    out = []
    i = 0
    while i < len(s):
        j = i
        while j < len(s) and s[j] == s[i]:
            j += 1
        out.append(s[i] + (str(j - i) if j - i > 1 else ''))
        i = j
    return ''.join(out)


def decode(s: str) -> str:
    return ''.join(c * int(n or 1) for c, n in re.findall(r'(\D)(\d*)', s))
