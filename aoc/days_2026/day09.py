from collections import deque

from scipy.cluster.hierarchy import DisjointSet

from aoc.day import Day

COST = {
    "|": 2,
    "-": 3,
    "F": 5,
    "7": 7,
    "L": 11,
    "J": 13,
}


class Dirs:
    LEFT = -1 + 0j
    UP = 0 - 1j
    RIGHT = 1 + 0j
    DOWN = 0 + 1j


CHAR_FOR_DIRS = {
    frozenset((Dirs.LEFT, Dirs.RIGHT)): "-",
    frozenset((Dirs.UP, Dirs.DOWN)): "|",
    frozenset((Dirs.LEFT, Dirs.UP)): "J",
    frozenset((Dirs.LEFT, Dirs.DOWN)): "7",
    frozenset((Dirs.RIGHT, Dirs.UP)): "L",
    frozenset((Dirs.RIGHT, Dirs.DOWN)): "F",
}
DIRS_FOR_CHAR = {v: k for k, v in CHAR_FOR_DIRS.items()}

DIRS = (Dirs.LEFT, Dirs.UP, Dirs.RIGHT, Dirs.DOWN)


def _cost(pos: complex, char: str):
    if char not in COST:
        return 0
    # 1x penalty for dy, 1000x penalty for dx
    return int(1 + pos.imag + 1000 * pos.real) * COST[char]


def _char_at(grid: list[list[str]], pos: complex):
    return grid[int(pos.imag)][int(pos.real)]


def _in_bounds(X: int, Y: int, pos: complex):
    return 0 <= pos.real < X and 0 <= pos.imag < Y


def _can_connect(other_char: str, direction: complex):
    return other_char == "." or _must_connect(other_char, direction)


def _must_connect(other_char: str, direction: complex):
    match other_char, direction:
        case "-", Dirs.LEFT | Dirs.RIGHT:
            return True
        case "|", Dirs.UP | Dirs.DOWN:
            return True
        case "F", Dirs.LEFT | Dirs.UP:
            return True
        case "L", Dirs.LEFT | Dirs.DOWN:
            return True
        case "7", Dirs.RIGHT | Dirs.UP:
            return True
        case "J", Dirs.RIGHT | Dirs.DOWN:
            return True
    return False


def _get_disjoint_set(grid):
    ds = DisjointSet()
    Y = len(grid)
    X = len(grid[0])
    for y in range(Y):
        for x in range(X):
            root = pos = x + 1j * y
            c = _char_at(grid, pos)
            if pos in ds or c not in "-|FLJ7":
                continue
            ds.add(pos)
            q = deque([pos])
            while q:
                pos = q.popleft()
                c = _char_at(grid, pos)
                for dir in DIRS_FOR_CHAR[c]:
                    new_pos = pos + dir
                    if (
                        new_pos in ds
                        or not _in_bounds(X, Y, new_pos)
                        or (new_char := _char_at(grid, new_pos)) not in "-|FLJ7."
                        or (new_char != "." and -dir not in DIRS_FOR_CHAR[new_char])
                    ):
                        continue
                    ds.add(new_pos)
                    ds.merge(root, new_pos)
                    if _char_at(grid, new_pos) in "-|FLJ7":
                        q.append(new_pos)
    return ds


def _ds_can_connect(
    ds: DisjointSet, pos1: complex, pos2: complex, allowed_cycle_len: int
):
    if pos1 not in ds or pos2 not in ds:
        return True
    return not ds.connected(pos1, pos2) or ds.subset_size(pos1) == allowed_cycle_len


def _deduce(lines: list[str], advanced_deduction: bool = False):
    """
    Repeat until board stable:
        1) each . with only two neighbours becomes the appropriate corner
        2) each . neighbouring two pipes becomes the appropriate tile
    Additionally, for part 2, keep track for each . neighbouring a pipe, which pipe it HAS to connect to
    """
    grid = [list(row) for row in lines]

    Y = len(grid)
    X = len(grid[0])

    ds = _get_disjoint_set(grid) if advanced_deduction else None
    expected_len = X * Y - sum(row.count("#") for row in grid)
    active = True
    while active:
        active = False
        for y, row in enumerate(grid):
            for x, c in enumerate(row):
                if c != ".":
                    continue
                pos = x + 1j * y
                must_connect = tuple(
                    dir
                    for dir in DIRS
                    if _in_bounds(X, Y, pos + dir)
                    and _must_connect(_char_at(grid, pos + dir), dir)
                )
                if len(must_connect) == 2:
                    active = True
                    grid[y][x] = CHAR_FOR_DIRS[frozenset(must_connect)]
                    if advanced_deduction:
                        assert ds is not None
                        ds.add(pos)
                        for dir in must_connect:
                            nbr = pos + dir
                            # since they're already pipes, they must already be in the DS
                            ds.merge(nbr, pos)

                can_connect = tuple(
                    dir
                    for dir in DIRS
                    if _in_bounds(X, Y, pos + dir)
                    and _can_connect((new_char := _char_at(grid, pos + dir)), dir)
                    and (
                        ds is None
                        or new_char != "."
                        or _ds_can_connect(ds, pos, pos + dir, expected_len)
                    )
                )
                if len(can_connect) == 2:
                    active = True
                    grid[y][x] = CHAR_FOR_DIRS[frozenset(can_connect)]
                    if advanced_deduction:
                        assert ds is not None
                        ds.add(pos)
                        for dir in can_connect:
                            nbr = pos + dir
                            if nbr not in ds:
                                ds.add(nbr)
                            ds.merge(nbr, pos)
    if advanced_deduction:
        assert sum(row.count(".") for row in grid) == 0
    return grid


class Day9(Day):
    def __init__(self, test: bool) -> None:
        super().__init__(9, test)

    def part1(self):
        grid = _deduce(self.lines)
        return sum(
            _cost(x + 1j * y, c)
            for y, row in enumerate(grid)
            for x, c in enumerate(row)
        )

    def part2(self):
        grid = _deduce(self.lines, advanced_deduction=True)
        return sum(
            _cost(x + 1j * y, c)
            for y, row in enumerate(grid)
            for x, c in enumerate(row)
        )
