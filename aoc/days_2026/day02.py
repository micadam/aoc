from collections import Counter

from aoc.day import Day

OFFSETS = {
    "r": 0,
    "o": 1,
    "y": 2,
    "g": 3,
    "b": 4,
    "v": 5,
}


def _distance(fro: str, to: str) -> int:
    if fro == to:
        return len(OFFSETS)
    return (OFFSETS[to] - OFFSETS[fro]) % len(OFFSETS)


class Day2(Day):
    def __init__(self, test: bool) -> None:
        super().__init__(2, test)

    def part1(self):
        distance = 0
        cur_char = "r"
        for c in self.lines[0]:
            distance += _distance(cur_char, c)
            cur_char = c

        return distance

    def part2(self):
        counts = Counter(self.lines[0])
        num_steps = sum(counts.values())
        rev_offsets = {v: k for k, v in OFFSETS.items()}
        distance = 0
        cur_char = "r"
        for _ in range(num_steps):
            new_char = None
            candidate = OFFSETS[cur_char]
            while new_char is None:
                if counts[rev_offsets[candidate]]:
                    counts[rev_offsets[candidate]] -= 1
                    new_char = rev_offsets[candidate]
                    distance += _distance(cur_char, new_char)
                else:
                    candidate = (candidate - 1) % len(OFFSETS)
            cur_char = new_char
        return distance
