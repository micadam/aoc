import math
from collections import Counter, defaultdict, deque

from aoc.day import Day


def flood_fill(edges: dict[str, set[str]], start: str) -> dict[str, int]:
    distances = {start: 0}
    q = deque([(start, 0)])

    while q:
        node, dist = q.popleft()

        for new_node in edges[node]:
            if new_node in distances:
                continue
            distances[new_node] = dist + 1
            q.append((new_node, dist + 1))

    return distances


def floodfill_with_coords(
    edges: dict[str, set[str]], start: str, square_side: int
) -> dict[str, complex]:
    coords = {start: 0 + 0j}

    assert len(edges[start]) == 2
    x1, x2 = edges[start]
    coords[x1] = 1 + 0j
    coords[x2] = 0 + 1j

    while len(coords) < len(edges):
        assert len(coords) == len(set(coords.values()))
        # at all times at least one of the following will be true:
        # 1) there is a known guy with exactly 1 unknown neighbour
        # OR
        # 2) there is an unknown guy with 2+ known neighbours
        most_known_unknown = Counter(
            x for known in coords for x in edges[known] if x not in coords
        ).most_common(1)[0]
        unknown_neighbours = (
            (sum(1 for nbr in edges[x] if nbr not in coords), x) for x in coords
        )
        least_unknown_known = min(x for x in unknown_neighbours if x[0] > 0)

        if least_unknown_known[0] == 1:
            parent = least_unknown_known[1]
            candidate = next(nbr for nbr in edges[parent] if nbr not in coords)
            c = coords[parent]
            dirs = [0 + 1j, 0 - 1j, 1 + 0j, -1 + 0j]
            if c.real == 0:
                dirs.remove(-1 + 0j)
            if c.real == square_side - 1:
                dirs.remove(1 + 0j)
            if c.imag == 0:
                dirs.remove(0 - 1j)
            if c.imag == square_side - 1:
                dirs.remove(0 + 1j)
            nbr_cs = [coords[nbr] for nbr in edges[parent] if nbr in coords]
            present_dirs = [nbr_c - c for nbr_c in nbr_cs]
            absent_dirs = [dir for dir in dirs if dir not in present_dirs]
            assert len(absent_dirs) == 1
            coords[candidate] = c + absent_dirs[0]
        elif most_known_unknown[1] >= 2:
            candidate = most_known_unknown[0]
            known_nbrs = [nbr for nbr in edges[candidate] if nbr in coords]
            nbr1, nbr2 = known_nbrs
            c1, c2 = coords[nbr1], coords[nbr2]
            assert abs(c1.real - c2.real), abs(c1.imag - c2.imag) == (1, 1)
            # slightly wonky as technically I can't guarantee that we're always moving
            # down and right (not other diagonals). But it feels right.
            coords[candidate] = complex(max(c1.real, c2.real), max(c1.imag, c2.imag))

        else:
            raise ValueError("Got stuck filling the grid!")
    return coords


class Day6(Day):
    def __init__(self, test: bool) -> None:
        super().__init__(6, test)

    def _parse(self):
        inp = defaultdict(set)
        for l in self.lines:
            k, vs = l.split("-", 1)
            for v in vs.split(","):
                inp[k].add(v)
                inp[v].add(k)
        return inp

    def part1(self):
        inp = self._parse()
        square_side = math.sqrt(len(inp))
        # I think one way of identifying the center tile is it's the only one
        # this distance away from every corner
        distance_from_corner_to_center = square_side - 1
        corners = [x for x in inp if len(inp[x]) == 2]
        dists_from_corners = [flood_fill(inp, x) for x in corners]
        return next(
            candidate
            for candidate in inp
            if all(
                distance[candidate] == distance_from_corner_to_center
                for distance in dists_from_corners
            )
        )

    def part2(self):
        forced_coords = {
            "1": 47 + 30j,
            "2": 29 + 59j,
            "3": 56 + 35j,
        }
        inp = self._parse()
        corners = [x for x in inp if len(inp[x]) == 2]
        square_side = int(math.sqrt(len(inp)))
        # just pick a corner as (0,0), and pick the x and y directions randomly,
        # we will fix them later
        grid = floodfill_with_coords(inp, corners[3], square_side)
        # We need to know three things:
        # 1) Are the horizontal/vertical directions oriented correctly?
        # 2) Is the horizontal direction inverted?
        # 3) Is the vertical direction inverted?
        # 4) What is the offset from our assumed (0, 0)?

        # Let's look at the journey from 1 to 2
        # We have to move -18x, +29j
        d_1to2_x = grid["2"].real - grid["1"].real
        d_1to2_y = grid["2"].imag - grid["1"].imag

        if abs(d_1to2_x) == abs(forced_coords["2"].imag - forced_coords["1"].imag):
            # directions flipped
            grid.update({k: complex(v.imag, v.real) for k, v in grid.items()})
            d_1to2_x, d_1to2_y = d_1to2_y, d_1to2_x

        if d_1to2_x == -1 * (forced_coords["2"].real - forced_coords["1"].real):
            # horizontal direction inverted
            grid.update(
                {k: complex(square_side - 1 - v.real, v.imag) for k, v in grid.items()}
            )
            d_1to2_x *= -1

        if d_1to2_y == -1 * (forced_coords["2"].imag - forced_coords["1"].imag):
            # vertical direction inverted
            grid.update(
                {k: complex(v.real, square_side - 1 - v.imag) for k, v in grid.items()}
            )
            d_1to2_y *= -1

        offset = forced_coords["1"] - grid["1"]
        ans = grid["2026"] + offset
        return f"{int(ans.real)},{int(ans.imag)}"
