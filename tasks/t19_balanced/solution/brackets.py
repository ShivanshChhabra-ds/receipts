PAIRS = {')': '(', ']': '[', '}': '{'}


def balanced(s: str) -> bool:
    stack = []
    for ch in s:
        if ch in '([{':
            stack.append(ch)
        elif ch in PAIRS:
            if not stack or stack.pop() != PAIRS[ch]:
                return False
    return not stack
