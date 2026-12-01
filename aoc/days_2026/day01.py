from collections import Counter
from functools import reduce

from aoc.day import Day


class Day1(Day):
    def __init__(self, test: bool) -> None:
        super().__init__(1, test)

    def part1(self):
        ints = [int(x) for x in self.lines]
        xs = [x for x, y in Counter(ints).most_common(3)]
        return reduce(lambda x, r: x * r, xs)

    def part2(self):
        ints = [int(x) for x in self.lines]
        xs = [x for x, y in Counter(ints).most_common()[::-1][:3]]
        return reduce(lambda x, r: x * r, xs)
