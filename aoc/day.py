import re
from pathlib import Path

from aoc.fetch import FetchError, fetch_input

INPUT_DIR = Path("in")


def input_path(year: int, day: int, test: bool = False) -> Path:
    return INPUT_DIR / str(year) / f"{day:0>2}{'_test' if test else ''}.in"


class Day:
    def __init__(self, num: int, test: bool) -> None:
        self.num = num
        self.__init_lines(test)

    def part1(self):
        raise NotImplementedError

    def part2(self):
        raise NotImplementedError

    @property
    def year(self) -> int:
        # Taken from the package name, e.g. aoc.days_2026.day01 -> 2026.
        match = re.search(r"days_(\d{4})", type(self).__module__)
        if not match:
            raise ValueError(f"Cannot work out the year of {type(self).__module__}")
        return int(match.group(1))

    def __init_lines(self, test: bool):
        path = input_path(self.year, self.num, test)
        if not path.exists() and not test:
            try:
                fetch_input(self.year, self.num, path)
            except FetchError as e:
                print(f"Could not download input: {e}")
        try:
            self.lines = path.read_text().splitlines()
        except FileNotFoundError:
            print(f"File not found for day {self.num}, defaulting to empty lines")
            self.lines = []
