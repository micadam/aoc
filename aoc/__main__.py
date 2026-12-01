import argparse

from aoc.days_2022 import DAYS as DAYS_2022
from aoc.days_2025 import DAYS as DAYS_2025
from aoc.days_2026 import DAYS as DAYS_2026
from aoc.fetch import fetch_missing_inputs
from aoc.util import time_method

DAYS_PER_YEAR = {
    2022: DAYS_2022,
    2025: DAYS_2025,
    2026: DAYS_2026,
}
parser = argparse.ArgumentParser(prog="aoc2022")
parser.add_argument("day_numbers", type=int, nargs="*")
parser.add_argument("-p", "--parts", nargs="*", default=[1, 2], type=int)
parser.add_argument("-y", "--year", default=2026, type=int)
parser.add_argument("-t", "--test_mode", action="store_true")
parser.add_argument(
    "--fetch-only", action="store_true", help="only download missing inputs"
)

args = parser.parse_args()

if args.day_numbers:
    day_numbers = args.day_numbers
else:
    day_numbers = DAYS_PER_YEAR[args.year].keys()

for day_number in day_numbers:
    if day_number not in DAYS_PER_YEAR[args.year]:
        raise ValueError(f"Day {day_number} does not exist for year {[args.year]}!")

if args.fetch_only:
    fetch_missing_inputs(args.year, day_numbers)
    raise SystemExit

test = args.test_mode
for day_number in day_numbers:
    day = DAYS_PER_YEAR[args.year][day_number](test)  # type: ignore

    print(f"Running day {day_number}.")
    for part in (1, 2):
        if part not in args.parts:
            continue
        try:
            ans, t = time_method(getattr(day, f"part{part}"))
        except NotImplementedError:
            print(f"Part {part}: not implemented yet")
            continue
        print(f"Part {part}: {ans}, took {t:.5f} s")
