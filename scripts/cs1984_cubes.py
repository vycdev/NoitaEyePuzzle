"""Derive disjoint cube coordinates from the equality crib and practice glyphs."""

from collections import Counter
from itertools import product
from math import fsum

from jl1966_cases import pattern, rotate
from sb1982_opening import prefix_bridges
from sb1982_run import prepare_branch
from ss1981_score import ReaderOffsets, observations, phases

LEVELS = ("A1", "A2", "A3", "B4", "B8", "B12", "C", "CA1")


class CubePlan:
    def __init__(self, packet):
        self.packet = packet
        self.n = packet["n"]
        self.space = packet["a"] - 1
        self.width = packet["width"]
        self.groups = phases(packet)
        self.readers = ReaderOffsets(self.groups, self.space, self.n)
        frequency = Counter(x for row in packet["crib"] for x in row if x is not None)
        self.letters = []
        used = set()
        for x in sorted(self.readers.coords, key=lambda x: (-frequency[x], x)):
            component, _ = self.readers.coords[x]
            if component not in used and len(self.readers.domains[component]) > 1:
                self.letters.append(x)
                used.add(component)
        self._cards = None
        self._bridges = None
        self.landing_checks = []
        for history, after in sorted(self.groups.items()):
            if not history:
                continue
            clock = history[-1]
            before = self.groups[history[:-1]]
            for glyph, start in before.items():
                if (self.space, clock) not in start:
                    continue
                for other_glyph, end in after.items():
                    x, t = end[0]
                    c, d = self.readers.coords[x]
                    self.landing_checks.append((c, (d + t - clock - 1) % self.n,
                                                glyph == other_glyph))

    @property
    def cards(self):
        if self._cards is None:
            _, records, _ = observations(self.packet)
            # Each comparison contributes one expected touch per occupied
            # endpoint, counting a shared source/destination site once.
            scores = [fsum((diagonal[p] + incident[p]) / total
                           for diagonal, incident, total, _ in records if total)
                      for p in range(self.n)]
            self._cards = sorted(range(self.n), key=lambda p: (-scores[p], p))
        return self._cards

    @property
    def bridges(self):
        if self._bridges is None:
            self._bridges = prefix_bridges(self.packet)
        return self._bridges

    def variables(self, level):
        if level.startswith("A"):
            return self.letters[:int(level[1:])]
        if level == "CA1":
            return self.letters[:1]
        if level.startswith("B"):
            return self.cards[:int(level[1:])]
        return []

    def landings(self, bindings):
        available = set(range(self.n))
        for component, shift, equal in self.landing_checks:
            domain = bindings.get(component, self.readers.domains[component])
            sites = {(p + shift) % self.n for p in domain}
            if equal:
                available.intersection_update(sites)
            elif len(sites) == 1:
                available.difference_update(sites)
        return sorted(available)

    def cubes(self, level):
        variables = self.variables(level)
        if level.startswith("B"):
            for values in product((0, 1), repeat=len(variables)):
                inside = sum(values)
                if inside <= self.width <= self.n - len(variables) + inside:
                    yield values
            return
        coords = [self.readers.coords[x] for x in variables]
        domains = [self.readers.domains[c] for c, _ in coords]
        allowed = self.readers.allowed
        for values in product(*domains):
            if any(not (allowed[c][d] >> ((q - p) % self.n) & 1)
                   for i, ((c, _), p) in enumerate(zip(coords, values))
                   for (d, _), q in zip(coords[i + 1:], values[i + 1:])):
                continue
            sites = tuple((p + shift) % self.n for (_, shift), p in zip(coords, values))
            if level in ("C", "CA1"):
                bindings = {c: (p,) for (c, _), p in zip(coords, values)}
                for landing in self.landings(bindings):
                    yield (*sites, landing)
            else:
                yield sites

    def apply(self, level, values):
        sites = [-1] * self.packet["a"]
        pull = [-1] * self.n
        sites[self.space] = 0
        variables = self.variables(level)
        inside, outside = [], []
        if level.startswith("B"):
            for p, moved in zip(variables, values, strict=True):
                (inside if moved else outside).append(p)
        else:
            bindings = {c: (value - shift) % self.n
                        for x, value in zip(variables, values[:len(variables)], strict=True)
                        for c, shift in [self.readers.coords[x]]}
            for x, (c, shift) in self.readers.coords.items():
                if c in bindings:
                    sites[x] = (bindings[c] + shift) % self.n
            if level in ("C", "CA1"):
                # The glyph was read at zero and advances to n-1 before
                # the extra space permutation. The wire stores pull arrows.
                pull[values[-1]] = self.n - 1
        return self.packet | dict(sites=sites, separator_row=pull,
                                  support_in=sorted(inside), support_out=sorted(outside))

    def classify(self, level, key):
        """Return the unique cube of an already space-normalized key."""
        variables = self.variables(level)
        pull = key["separator_row"]
        if level.startswith("B"):
            return tuple(int(pull[p] != p) for p in variables)
        values = tuple(key["sites"][x] for x in variables)
        return (*values, pull.index(self.n - 1)) if level in ("C", "CA1") else values

    def prepare(self, folder, level, values):
        return prepare_branch(folder, self.apply(level, values), self.bridges)


def pattern_key(answer, k, space):
    """Use the same names as the crib, then remove the global cyclic gauge."""
    _, names = pattern([line[:k] for line in answer["plaintext"]], space)
    available = iter(sorted(set(range(space + 1)) - set(names.values())))
    indices = {x: names[x] if x in names else next(available) for x in range(space + 1)}
    sites = [0] * (space + 1)
    for x, y in indices.items():
        sites[y] = answer["sites"][x]
    key = dict(q=answer["q"], separator_row=answer["separator_row"], sites=sites,
               plaintext=[[indices[x] for x in line] for line in answer["plaintext"]])
    return rotate(key, sites[space])
