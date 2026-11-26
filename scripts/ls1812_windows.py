"""Transport only the glyphs needed to justify a rejected W4 practice read."""

from dataclasses import dataclass
from functools import cache


def inverse(order):
    result = [0] * len(order)
    for index, value in enumerate(order):
        result[value] = index
    return result


def pushes(rows):
    """Old physical slot to new physical slot, including cyclic advance."""
    return [inverse([(old + 1) % len(row) for old in row]) for row in rows]


@dataclass(frozen=True)
class Window:
    message: int
    end: int
    glyph: int
    start: int
    anchors: frozenset
    arcs: frozenset
    # With the guards fixed the last move must send this old slot to a reader.
    final: tuple | None
    readers: tuple

    def rejects(self, q, routes):
        if any(q[slot] != glyph for slot, glyph in self.anchors):
            return False
        if any(routes[x][old] != new for x, old, new in self.arcs):
            return False
        return self.final is None or routes[self.final[0]][self.final[1]] not in self.readers

    def rows(self):
        return {x for x, _, _ in self.arcs} | ({self.final[0]} if self.final else set())


def explain(message, index, glyphs, crib, text, last, initial, routes, sites):
    """Prove the failing site from earlier emissions, working toward reset."""
    anchors, arcs = set(), set()
    start = index

    @cache
    def label(time):
        # The supplied letters are axioms. A suffix letter needs its own
        # glyph's route to prove it; its proof only uses earlier labels.
        if crib[time] is None:
            assert position(time) == sites[text[time]]
        return text[time]

    @cache
    def position(time):
        nonlocal start
        glyph = glyphs[time]
        previous = last[time]
        if previous is None:
            slot = initial[glyph]
            anchors.add((slot, glyph))
            begin = 0
        else:
            slot = sites[label(previous)]
            begin = previous
        start = min(start, begin)
        for step in range(begin, time):
            x = label(step)
            following = routes[x][slot]
            arcs.add((x, slot, following))
            slot = following
        return slot

    known = crib[index]
    allowed = tuple(sites) if known is None else (sites[known],)
    if index:
        if last[index] == index - 1:
            old = sites[label(index - 1)]
        else:
            # The failing glyph need not be the preceding emitted glyph.
            # Reuse the position proof at the preceding time for this glyph.
            previous = last[index]
            if previous is None:
                old = initial[glyphs[index]]
                anchors.add((old, glyphs[index]))
                begin = 0
            else:
                old = sites[label(previous)]
                begin = previous
            start = min(start, begin)
            for step in range(begin, index - 1):
                x = label(step)
                following = routes[x][old]
                arcs.add((x, old, following))
                old = following
        final = label(index - 1), old
    else:
        assert position(index) not in allowed
        final = None
    window = Window(message, index, glyphs[index], min(start, index - 1) if index else 0,
                    frozenset(anchors), frozenset(arcs), final, allowed)
    return window


def trace(packet, key):
    """Return forced prefixes and one counterexample per failing message."""
    initial = inverse(key["q"])
    routes = pushes(key["T"])
    sites = packet["sites"]
    readers = {site: x for x, site in enumerate(sites)}
    texts, failures = [], []
    for message, (glyphs, crib) in enumerate(zip(packet["ciphertext"], packet["crib"], strict=True)):
        positions = initial.copy()
        text, last, seen = [], [], {}
        for i, (glyph, known) in enumerate(zip(glyphs, crib, strict=True)):
            last.append(seen.get(glyph))
            x = readers.get(positions[glyph])
            if x is None or (known is not None and x != known):
                window = explain(message, i, glyphs, crib, text, last, initial, routes, sites)
                assert window.rejects(key["q"], routes)
                failures.append(window)
                break
            text.append(x)
            seen[glyph] = i
            route = routes[x]
            positions = [route[slot] for slot in positions]
        texts.append(text)
    return texts, failures


def clause(pool, window):
    """Project guarded transport onto the frozen SAT key variables."""
    from sc1409_replay_sat import FALSE

    guards = [pool.names.forward[slot].get(glyph, FALSE) for slot, glyph in window.anchors]
    guards.extend(pool.moves[x].forward[old].get(new, FALSE) for x, old, new in window.arcs)
    arrivals = []
    if window.final is not None:
        x, old = window.final
        row = pool.moves[x].forward[old]
        arrivals.extend(row.get(site, FALSE) for site in window.readers)
    return tuple(sorted(set([-lit for lit in guards] + arrivals)))


def rare_rows(case):
    from collections import Counter

    counts = Counter(x for line in case.crib for x in line if x is not None)
    by_frequency = sorted(set(range(case.a)) - case.moves.keys(), key=lambda x: (counts[x], x))
    return frozenset(by_frequency[:3]) | {x for x in by_frequency if counts[x] <= 5}
