import heapq
import itertools
import math
from collections import deque

from aoc.day import Day

DIRS = [1 + 0j, -1 + 0j, 1j, -1j]


def _char_at(grid: list[str], pos: complex):
    return grid[int(pos.imag)][int(pos.real)]


def _solve_region(region: list[str]):
    robot_positions = [
        complex(x, y)
        for y, row in enumerate(region)
        for x, c in enumerate(row)
        if c == "@"
    ]

    robot_times = {}
    seen = set()

    q = deque([(pos, 0, pos) for pos in robot_positions])

    while len(robot_times) < len(robot_positions):
        pos, cost_so_far, original_pos = q.popleft()
        if (pos, original_pos) in seen:
            continue

        seen.add((pos, original_pos))

        if _char_at(region, pos) == "S":
            robot_times[original_pos] = cost_so_far
            continue

        for dir in DIRS:
            new_pos = pos + dir
            if (new_pos, original_pos) in seen or _char_at(region, new_pos) == "#":
                continue
            q.append((new_pos, cost_so_far + 1, original_pos))

    return sum(robot_times.values())


def _shortest_distances(src: complex, region: list[str]):
    # Gives a dict of {pos: distance_from_src} for all reachable points
    dists = {}

    q = deque([(src, 0)])

    while q:
        pos, cost_so_far = q.popleft()
        if pos in dists:
            continue
        dists[pos] = cost_so_far

        for dir in DIRS:
            new_pos = pos + dir
            if new_pos in dists or _char_at(region, new_pos) == "#":
                continue
            q.append((new_pos, cost_so_far + 1))

    return dists


def _solve_region_broadcast(region: list[str]):
    # The robots now all move for each instruction (or bump into a wall)
    robot_positions = tuple(
        complex(x, y)
        for y, row in enumerate(region)
        for x, c in enumerate(row)
        if c == "@"
    )

    shelter_positions = tuple(
        complex(x, y)
        for y, row in enumerate(region)
        for x, c in enumerate(row)
        if c == "S"
    )

    distances_from_shelters = tuple(
        _shortest_distances(shelter, region) for shelter in shelter_positions
    )

    robot_distances = tuple(
        next(ds[robot] for ds in distances_from_shelters if robot in ds)
        for robot in robot_positions
    )
    robot_positions_tuples = tuple((p.real, p.imag) for p in robot_positions)

    hq = [(max(robot_distances), robot_positions_tuples, 0)]
    heapq.heapify(hq)
    seen = set()

    while hq:
        _, poses_tuples, cost_so_far = heapq.heappop(hq)

        poses = tuple(complex(*p) for p in poses_tuples)
        if poses in seen:
            continue

        seen.add(poses)

        if all(_char_at(region, pos) == "S" for pos in poses):
            return cost_so_far

        for dir in DIRS:
            new_poses = tuple(
                pos + dir if _char_at(region, pos + dir) != "#" else pos
                for pos in poses
            )
            if new_poses in seen:
                continue
            max_dist = max(
                next(ds[robot] for ds in distances_from_shelters if robot in ds)
                for robot in new_poses
            )
            new_poses_tuples = tuple((p.real, p.imag) for p in new_poses)
            heapq.heappush(
                hq, (cost_so_far + 1 + max_dist, new_poses_tuples, cost_so_far + 1)
            )

    raise ValueError("Can't reach!")


class Day10(Day):
    def __init__(self, test: bool) -> None:
        super().__init__(10, test)

    def part1(self):
        regions = [
            list(y)
            for x, y in itertools.groupby(self.lines, lambda z: z == "")
            if not x
        ]
        return math.prod(_solve_region(region) for region in regions)

    def part2(self):
        regions = [
            list(y)
            for x, y in itertools.groupby(self.lines, lambda z: z == "")
            if not x
        ]
        return math.prod(_solve_region_broadcast(region) for region in regions)
