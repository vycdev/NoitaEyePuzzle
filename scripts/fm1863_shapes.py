"""Frozen local move shapes. Cycles send each listed source to the next site."""
from dataclasses import dataclass
from itertools import combinations


@dataclass(frozen=True)
class Menu:
    anchor: str
    shapes: tuple
    detached: bool = False
    sticky: bool = False

    @property
    def identity(self):
        return self.shapes[0] == ()

    @property
    def rotational(self):
        return self.anchor == "read"

    def cycles(self, reader, n, selection):
        anchor = reader - 1 if self.rotational else 0
        return tuple(tuple((anchor + p) % n for p in cycle) for cycle in self.shapes[selection])

    def pull(self, reader, n, selection):
        p = list(range(n))
        for cycle in self.cycles(reader, n, selection):
            for source, dest in zip(cycle, (*cycle[1:], cycle[0]), strict=True):
                p[dest] = source
        return p

    def physical(self, deck, reader, selection):
        """Move named cards explicitly after the common advance."""
        advanced = deck[1:] + deck[:1]
        changed = advanced[:]
        for cycle in self.cycles(reader, len(deck), selection):
            carries = [advanced[position] for position in cycle]
            for target, glyph in zip(cycle, carries[-1:] + carries[:-1], strict=True):
                changed[target] = glyph
        return changed


def one_swap(offsets):
    return ((), *((pair,) for pair in combinations(offsets, 2)))


def three_permutations():
    # The three transpositions and both directed three-cycles of S3.
    return (*one_swap(range(3)), *((cycle,) for cycle in ((0, 1, 2), (0, 2, 1))))


MENUS = {
    "R1": Menu("read", ((), ((0, 1),)), detached=True, sticky=True),
    "R2": Menu("read", one_swap(range(-2, 3)), detached=True, sticky=True),
    "R3": Menu("read", three_permutations(), detached=True, sticky=True),
    "R4": Menu("read", ((), *((tuple([0, *range(d, 0, -1)]),) for d in range(1, 5))),
               detached=True, sticky=True),
    "R5": Menu("read", (((0, 1),), ((0, 1), (2, 4)), ((0, 1), (-3, -1))), detached=True),
    "F1": Menu("front", ((), ((0, 1),))),
    "F2": Menu("front", one_swap(range(-2, 3))),
}
# Identity and the sticky read-card swap must come first for the shortcuts.
r2 = MENUS["R2"]
MENUS["R2"] = Menu(r2.anchor, ((), ((0, 1),), *(s for s in r2.shapes[1:] if s != ((0, 1),))),
                   detached=True, sticky=True)
