"""Download puzzle inputs from adventofcode.com.

Your session token is read from the .session file in the repo root (gitignored),
or from the AOC_SESSION environment variable if that is set. To get it, log in to adventofcode.com and copy
the value of the `session` cookie from your browser's dev tools.

Each input is downloaded once and cached under in/, as Advent of Code asks.
"""

import os
import time
import urllib.error
import urllib.request
from datetime import UTC, datetime
from pathlib import Path

SESSION_FILE = Path(__file__).resolve().parent.parent / ".session"
USER_AGENT = "personal-aoc-runner (python urllib)"


class FetchError(Exception):
    pass


def _session_token() -> str:
    token = os.environ.get("AOC_SESSION", "").strip()
    if not token and SESSION_FILE.is_file():
        token = SESSION_FILE.read_text().strip()
    if not token:
        raise FetchError(
            f"No session token: put it in {SESSION_FILE} or set AOC_SESSION"
        )
    return token


def _unlock_time(year: int, day: int) -> datetime:
    # Puzzles unlock at midnight US Eastern (05:00 UTC).
    return datetime(year, 12, day, 5, tzinfo=UTC)


def fetch_input(year: int, day: int, dest: Path) -> None:
    unlock = _unlock_time(year, day)
    if datetime.now(UTC) < unlock:
        raise FetchError(f"{year} day {day} unlocks at {unlock:%Y-%m-%d %H:%M} UTC")

    request = urllib.request.Request(
        f"https://adventofcode.com/{year}/day/{day}/input",
        headers={"Cookie": f"session={_session_token()}", "User-Agent": USER_AGENT},
    )
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            data = response.read()
    except urllib.error.HTTPError as e:
        hint = (
            " (session token missing or expired?)" if e.code in (400, 401, 500) else ""
        )
        raise FetchError(f"HTTP {e.code} fetching {year} day {day}{hint}") from None
    except urllib.error.URLError as e:
        raise FetchError(f"Could not reach adventofcode.com: {e.reason}") from None

    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_bytes(data)
    print(f"Downloaded input for {year} day {day} to {dest}")


def fetch_missing_inputs(year: int, days) -> None:
    from aoc.day import input_path

    for day in days:
        dest = input_path(year, day)
        if dest.exists():
            print(f"Already have {dest}")
            continue
        try:
            fetch_input(year, day, dest)
        except FetchError as e:
            print(f"Could not download input: {e}")
        time.sleep(1)  # be gentle with the AoC servers
