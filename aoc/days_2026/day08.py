import functools
import math

from aoc.day import Day


@functools.cache
def get_origin_of(start_len: int, position: int):
    """
    Given a position (0-based) in the final string, which position did it copy from?

    In iteration i, we add characters i - 1 to i - 1 + i (exclusive) in reversed order to the string
    So, the iteration in which position P was added, will be the smallest n such that
            start_len + 0.5 * n * (n + 1) >= P + 1    // so after simplifying we get
    0.5 n^2 + 0.5 n + start_len - (P + 1) >= 0
    """
    if position < start_len:
        raise ValueError("This is an original position!")

    a = b = 0.5
    c = start_len - (position + 1)
    delta = b**2 - 4 * a * c
    assert delta > 0, f"negative delta for {start_len} {position} {a} {b} {c}"
    delta_sqrt = math.sqrt(delta)
    x1 = (-b - delta_sqrt) / (2 * a)
    x2 = (-b + delta_sqrt) / (2 * a)
    assert min(x1, x2) < 0  # I think so but idk how to prove atm
    assert max(x1, x2) >= 1, (
        f"No positive solutions for {start_len} {position} {a} {b} {c}"
    )
    n = math.ceil(max(x1, x2))
    # Now, iteration n adds characters starting at index (0-based)
    # start_len + (n-1) * n / 2
    # So the in-iteration position (0-based) of our character is P - (start_len + (n-1) * n / 2)
    in_iteration_position = position - round(start_len + (n - 1) * n / 2)
    # The source indices (0-based) of iteration n were n - 1 to n - 1 + n (exclusive)
    # So, bearing in mind the reversal when copying, we just need to return this
    return (n - 1) + (n - 1) - in_iteration_position


def get_password(seed: str, start: int, length: int) -> str:
    password = []
    start_len = len(seed)
    # This could be faster if I did some segment math, but the password length
    # is only 8, so I'm keeping this ugly for loop.
    for position in range(start - 1, start - 1 + length):
        actual_position = position
        while actual_position >= start_len:
            actual_position = get_origin_of(start_len, actual_position)
        password.append(seed[actual_position])

    return "".join(password)


class Day8(Day):
    def __init__(self, test: bool) -> None:
        super().__init__(8, test)

    def _parse(self):
        seed = self.lines[0].split()[1]
        start = int(self.lines[1].split()[2])
        length = int(self.lines[2].split()[2])
        return seed, start, length

    def part1(self):
        seed, start, length = self._parse()

        return get_password(seed, start, length)

    def part2(self):
        seed, start, length = self._parse()
        start = start + 100_000_000_000_000
        return get_password(seed, start, length)
