from functools import cache

from aoc.day import Day


@cache
def _doable(pat: str, receipt: str) -> bool:
    pattern = list(pat)
    for i in range(0, len(receipt), len(pattern)):
        fragment = receipt[i : i + len(pattern)]
        if len(fragment) < len(pattern):
            pattern = pattern[: len(fragment)]  # final remainder
        for i, (c_fragment, c_pattern) in enumerate(zip(fragment, pattern)):
            if c_fragment == "?":
                continue
            elif c_fragment != "?" and c_pattern == "?":
                pattern[i] = c_fragment
            elif c_fragment == c_pattern:
                continue
            else:
                return False
    return True


class Day4(Day):
    def __init__(self, test: bool) -> None:
        super().__init__(4, test)

    def part1(self):
        return sum(
            next(i + 1 for i in range(len(line)) if _doable(line[: i + 1], line))
            for line in self.lines
        )

    def part2(self):
        barcode = "".join(self.lines)
        return next(
            i + 1 for i in range(len(barcode)) if _doable(barcode[: i + 1], barcode)
        )
