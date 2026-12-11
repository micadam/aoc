from __future__ import annotations

import functools

from aoc.day import Day


class Segment:
    def __init__(self, start: int, end: int):
        assert end + 1 >= start, f"Invalid segment: [{start}, {end}]"
        self._start = start
        self._end = end

    def __len__(self):
        return max(self._end - self._start + 1, 0)

    def __sub__(self, other):
        if not isinstance(other, int):
            raise TypeError("Subtraction unsupported for non-ints")

        return Segment(self._start - other, self._end - other)

    def __repr__(self) -> str:
        return f"Segment[{self._start},{self._end}]"

    def invert(self, other: Segment):
        if self._start == other._start:
            return Segment(other._end + 1, self._end)
        elif self._end == other._end:
            return Segment(self._start, other._start - 1)
        raise ValueError(f"Cannot invert {self} from {other}!")

    def __gt__(self, other):
        if not isinstance(other, int):
            raise TypeError("Greater-than unsupported for non-ints")

        if other < self._start:
            return self
        if other >= self._end:
            return Segment(2, 1)

        return Segment(other + 1, self._end)

    def __lt__(self, other):
        if not isinstance(other, int):
            raise TypeError("Less-than unsupported for non-ints")

        if other > self._end:
            return self
        if other <= self._start:
            return Segment(2, 1)

        return Segment(self._start, other - 1)

    def __eq__(self, other) -> bool:
        if not isinstance(other, Segment):
            raise TypeError

        return self._start == other._start and self._end == other._end

    def mergeable(self, other: Segment):
        return self._end >= other._start - 1 and self._start <= other._end + 1

    def merge(self, other: Segment):
        return Segment(min(self._start, other._start), max(self._end, other._end))


def merge_segments(segments: list[Segment]):
    segments = sorted(segments, key=lambda s: (s._start, s._end))

    i = 0
    while i < len(segments) - 1:
        if segments[i].mergeable(segments[i + 1]):
            segments[i] = segments[i].merge(segments[i + 1])
            segments.pop(i + 1)
        else:
            i += 1
    return segments


def _parse_instruction(instruction: str):
    cond = lambda _: True
    parts = instruction.split()
    if len(parts) == 9:
        compared = parts[-1]
        op = int.__gt__ if parts[-2] == ">" else int.__lt__
        cond = lambda x: op(x, int(compared))
    if parts[3] == "+":
        added = int(parts[4])
        return lambda x: x + added if cond(x) else x
    elif parts[3] == "-":
        subtract_from = int(parts[2])
        return lambda x: subtract_from - x if cond(x) else x
    else:
        raise ValueError(f"Can't parse {instruction}!")


def subtract_sgmnt(segment: Segment, number: int):
    return Segment(number - segment._end, number - segment._start)


def _parse_instruction_reversed(instruction: str, inputs: list[Segment]):
    # We want to get a list of starting inputs that give 2026
    # Practically, there is always cond (hidden of not)
    # Options:
    # We matched the cond and we got there (so we need to reverse the op and apply it)
    # We didn't match the cond and we stayed the same (but not possible when the cond is matching now)
    parts = instruction.split()
    ans = []
    cond = lambda segment: segment
    if len(parts) == 9:
        compared = parts[-1]
        op = Segment.__gt__ if parts[-2] == ">" else Segment.__lt__
        cond = lambda x: op(x, int(compared))

    mod = None
    if parts[3] == "+":
        added = int(parts[4])
        mod = lambda x: x - added
    elif parts[3] == "-":
        subtract_from = int(parts[2])
        mod = functools.partial(subtract_sgmnt, number=subtract_from)
    else:
        raise ValueError(f"Can't parse {instruction}!")

    for segment in inputs:
        segment_matching_cond = cond(segment)
        if len(segment_matching_cond) == 0:
            # None of the segment matches
            ans.append(segment)
        elif segment_matching_cond != segment:
            # Some of the segment matches
            ans.append(segment.invert(segment_matching_cond))
        candidate_pre = mod(segment)
        if_applied = cond(candidate_pre)
        if len(if_applied):
            ans.append(if_applied)
    return ans


class Day11(Day):
    def __init__(self, test: bool) -> None:
        super().__init__(11, test)

    def part1(self):
        ans = 2026
        for line in self.lines:
            ans = _parse_instruction(line)(ans)
        return ans

    def part2(self):
        ans = [Segment(2026, 2026)]

        for i, line in enumerate(reversed(self.lines)):
            ans = _parse_instruction_reversed(line, ans)
            ans = merge_segments(ans)

        return sum(len(s) for s in ans)
