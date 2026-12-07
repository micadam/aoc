from collections import defaultdict

import z3

from aoc.day import Day


class keydefaultdict(defaultdict):
    def __init__(self, default_factory):
        self._default_factory = default_factory

    def __missing__(self, key):
        if self._default_factory is None:
            raise KeyError(key)
        else:
            ret = self[key] = self._default_factory(key)
            return ret


def _solve(facts, target: str):
    xs = keydefaultdict(lambda name: z3.Real(f"{name}_x"))
    ys = keydefaultdict(lambda name: z3.Real(f"{name}_y"))
    s = z3.Solver()
    for fact in facts:
        if fact[1] == "KNOWN":
            s.add(xs[fact[0]] == fact[2].real)
            s.add(ys[fact[0]] == fact[2].imag)
        elif fact[1] == "FROM":
            s.add(xs[fact[0]] == xs[fact[2]] + fact[3].real)
            s.add(ys[fact[0]] == ys[fact[2]] + fact[3].imag)
        elif fact[1] == "BETWEEN":
            s.add(2 * xs[fact[0]] == (xs[fact[2][0]] + xs[fact[2][1]]))
            s.add(2 * ys[fact[0]] == (ys[fact[2][0]] + ys[fact[2][1]]))
    assert s.check() == z3.sat, s.check()
    model = s.model()
    xv = model.eval(xs[target])
    yv = model.eval(ys[target])
    assert isinstance(xv, z3.RatNumRef) and isinstance(yv, z3.RatNumRef)
    x, y = xv.as_long(), yv.as_long()

    s.add(z3.Or(xs[target] != x, ys[target] != y))
    assert s.check() == z3.unsat

    return f"{x},{y}"


class Day7(Day):
    def __init__(self, test: bool) -> None:
        super().__init__(7, test)

    def _parse(self):
        facts = []
        for line in self.lines:
            name, rest = line.split(maxsplit=1)
            if rest.startswith("is at"):
                offset = rest.split()[-1]
                x, y = map(int, offset.split(","))
                facts.append((name, "KNOWN", complex(x, y)))
            elif rest.startswith("is between"):
                parts = rest.split()
                dependencies = (parts[-3], parts[-1])
                dependencies = tuple(sorted(dependencies))
                facts.append((name, "BETWEEN", dependencies))
            else:
                parts = rest.split()
                assert parts[-2] == "from"
                offset = complex(*map(int, parts[1].split(",")))
                parent = parts[-1]
                facts.append((name, "FROM", parent, offset))

        return facts

    def part1(self):
        facts = self._parse()
        return _solve(facts, "SHOVEL")

    def part2(self):
        facts = self._parse()
        return _solve(facts, "X")
