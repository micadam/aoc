import math
from collections import Counter

from aoc.day import Day


class Day1(Day):
    def __init__(self, test: bool) -> None:
        super().__init__(1, test)

    def part1(self):
        ints = [int(x) for x in self.lines]
        xs = [x for x, _ in Counter(ints).most_common(3)]
        return math.prod(xs)

    def part2(self):
        ints = [int(x) for x in self.lines]
        xs = [x for x, _ in Counter(ints).most_common()[-3:]]
        return math.prod(xs)
