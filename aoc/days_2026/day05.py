import abc
from collections import deque

from aoc.day import Day


# object oriented aoc solution just for fun hehe
class Instruction(abc.ABC):
    def __init__(self) -> None:
        self._hash_key = "UNKNOWN"

    @abc.abstractmethod
    def apply(self, number: str) -> str: ...

    def __hash__(self) -> int:
        return hash(self._hash_key)

    def __eq__(self, value: object, /) -> bool:
        if not isinstance(value, Instruction):
            return False

        return self._hash_key == value._hash_key


class Append(Instruction):
    def __init__(self, digit: str):
        self._number = digit
        self._hash_key = f"APPEND_{self._number}"

    def apply(self, number: str) -> str:
        return (number + self._number).lstrip("0")


class Multiply(Instruction):
    def __init__(self, num: str) -> None:
        self._number = num
        self._hash_key = f"MULT_{self._number}"

    def apply(self, number: str) -> str:
        return str(int(number) * int(self._number))


class Divide(Instruction):
    def __init__(self, num: str) -> None:
        self._number = num
        self._hash_key = f"DIV_{self._number}"

    def apply(self, number: str) -> str:
        return str(int(number) // int(self._number))


class Replace(Instruction):
    def __init__(self, a: str, b: str) -> None:
        self._a = a
        self._b = b
        self._hash_key = f"REPL_{self._a}_{self._b}"

    def apply(self, number: str) -> str:
        return number.replace(self._a, self._b)


class Octal(Instruction):
    def __init__(self) -> None:
        self._hash_key = "OCT"

    def apply(self, number: str) -> str:
        return str(oct(int(number)))[2:]


class Backspace(Instruction):
    def __init__(self) -> None:
        self._hash_key = "BKSP"

    def apply(self, number: str) -> str:
        return number[:-1] if len(number) > 1 else "0"


def parse_button(line: str) -> Instruction:
    line = line[1:-1]
    if line.isdigit():
        return Append(line)
    elif line.startswith("*"):
        return Multiply(line[1:])
    elif line.startswith("/"):
        return Divide(line[1:])
    elif "->" in line:
        return Replace(*line.split("->"))
    elif line == "oct":
        return Octal()
    elif line == "bksp":
        return Backspace()
    else:
        raise ValueError(f"Couldn't parse line: {line}")


def solve(
    buttons: tuple[Instruction, ...],
    starter: str,
    num_steps: int | None = None,
    len_limit: int | None = None,
) -> int:
    seen = set()
    q = deque([(starter, num_steps)])
    while q:
        number, steps = q.popleft()
        if number in seen:
            continue
        seen.add(number)
        if steps == 0:
            continue
        for button in buttons:
            candidate = button.apply(number)
            if len_limit and len(candidate) > len_limit:
                continue
            if candidate in seen:
                continue
            q.append((candidate, steps - 1 if steps is not None else None))

    return sum(map(int, seen))


class Day5(Day):
    def __init__(self, test: bool) -> None:
        super().__init__(5, test)

    def part1(self):
        buttons = tuple(parse_button(button) for button in self.lines[0].split())
        return solve(buttons, "0", num_steps=3)

    def part2(self):
        buttons = tuple(parse_button(button) for button in self.lines[0].split())
        return solve(buttons, "0", len_limit=4)
