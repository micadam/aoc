from aoc.day import Day


class Day3(Day):
    def __init__(self, test: bool) -> None:
        super().__init__(3, test)

    def part1(self):
        ans = 0
        Y = len(self.lines)
        X = len(self.lines[0])
        A_candidates = (
            (y1, x1) for y1 in range(Y) for x1 in range(X) if self.lines[y1][x1] == "#"
        )
        for y1, x1 in A_candidates:
            for x2 in range(x1 + 1, X):
                x2_c = self.lines[y1][x2]
                if x2_c != "#":
                    continue
                y2 = y1 + x2 - x1
                if y2 >= Y:
                    continue
                if self.lines[y2][x1] == "#" and self.lines[y2][x2] == "#":
                    ans += 1
        return ans

    def part2(self):
        ans = 0
        Y = len(self.lines)
        X = len(self.lines[0])
        # let's define the "first side" of a square as the first one going
        # clockwise from the first corner in reading order
        # I think that should be enough to deduplicate all square candidates
        # this means the first side should be going horizontally right,
        # or at worst diagonally right+down
        A_candidates = (
            (y1, x1) for y1 in range(Y) for x1 in range(X) if self.lines[y1][x1] == "#"
        )
        for y1, x1 in A_candidates:
            if self.lines[y1][x1] != "#":
                continue
            # generate candidates for B
            B_candidates = []
            # same row
            for x2 in range(x1 + 1, X):
                if self.lines[y1][x2] != "#":
                    continue
                B_candidates.append((y1, x2))
            # further rows
            for y2 in range(y1 + 1, Y):
                for x2 in range(x1 + 1, X):
                    if self.lines[y2][x2] != "#":
                        continue
                    B_candidates.append((y2, x2))
            for B in B_candidates:
                (y2, x2) = B
                dy = y2 - y1
                dx = x2 - x1
                assert dy >= 0 and dx > 0  # just for my sanity
                # 90deg rotation of (dy, dx) is (dx, -dy)
                (y3, x3) = (y2 + dx, x2 - dy)
                (y4, x4) = (y3 - dy, x3 - dx)
                assert y1 == y4 - dx and x1 == x4 + dy
                if y3 >= Y or y4 >= Y or x3 < 0 or x4 < 0 or x3 >= X or x4 >= X:
                    continue
                if self.lines[y3][x3] == "#" and self.lines[y4][x4] == "#":
                    ans += 1
        return ans
