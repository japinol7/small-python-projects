OPEN_MARKS = '(', '{', '['
CLOSE_MARKS = ')', '}', ']'
MARKS_MAP = dict(zip(OPEN_MARKS, CLOSE_MARKS))


def are_parentheses_balanced(str_: str) -> bool:
    stack = []

    for ch in str_:
        if ch in OPEN_MARKS:
            stack.append(MARKS_MAP[ch])
            continue
        if ch in CLOSE_MARKS:
            if not stack or ch != stack.pop():
                return False

    return False if stack else True
