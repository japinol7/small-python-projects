def validate_isbn(isbn):
    """Validates if a given string is a valid ISBN-13 code."""
    if not all(ch.isnumeric() or ch in (' ', '-') for ch in isbn):
        return 'false'

    isbn = [int(x) for x in isbn if x.isnumeric()]
    if len(isbn) != 13:
        return 'false'

    # Multiply each digit alternately by 1 or 3 and sum these products together
    dc = sum(
        x * 3 if i % 2 == 0 else x
        for i, x in enumerate(isbn[:-1], start=1)
        )

    dc %= 10
    dc = (10 - dc) % 10

    if dc != isbn[-1]:
        return 'false'

    return 'true'
