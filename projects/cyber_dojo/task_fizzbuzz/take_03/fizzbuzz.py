from collections.abc import Iterable, Generator


def fizzbuzz(num: int) -> str:
    if num % 15 == 0:
        return 'FizzBuzz'

    if num % 3 == 0:
        return 'Fizz'

    if num % 5 == 0:
        return 'Buzz'

    return str(num)


def fizzbuzz_range(num: int) -> Generator:
    return (fizzbuzz(x) for x in range(1, num + 1))


def to_str(iterable: Iterable) -> str:
    return '\n'.join((str(x) for x in iterable))
