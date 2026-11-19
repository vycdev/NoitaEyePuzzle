"""Exact common-move witness tests for the two-letter local puzzle."""
from collections import defaultdict
from itertools import permutations, product


def disjoint_choices(domains):
    """Match each observed glyph to a different initial point on the orbit(s)."""
    assigned = {}

    def match(g, seen):
        for pos in domains[g]:
            if pos in seen:
                continue
            seen.add(pos)
            previous = assigned.get(pos)
            if previous is None or match(previous, seen):
                assigned[pos] = g
                return True
        return False

    return all(match(g, set()) for g in sorted(range(len(domains)), key=lambda i: len(domains[i])))


def common_two(glyphs, n, law):
    """Test two distinct readers sharing one full move via its orbit lengths.

    By cutting the advance ring at three sites and reconnecting the cut ends
    with a 3-cycle, L1249 realizes any three positive orbit lengths summing
    to n. Unmodified advance realizes a single orbit of length n.
    """
    seen = defaultdict(list)
    for t, g in enumerate(glyphs):
        seen[g].append(t)
    groups = sorted(seen.values(), key=lambda times: -len(times))
    periods = [d for d in range(1,n+1) if law != "L1249" or d != n-1]

    for p in reversed(periods):
        if p < len(groups):
            break
        for phase in range(1, p):
            domains = []
            for times in groups:
                t = times[0]
                candidates = {(-t)%p, (phase-t)%p}
                for t in times[1:]:
                    candidates.intersection_update(((-t)%p, (phase-t)%p))
                if not candidates:
                    break
                domains.append(candidates)
            if len(domains) == len(groups) and disjoint_choices(domains):
                return True

    coherent = {p: [(-ts[0])%p if all((t-ts[0])%p == 0 for t in ts[1:]) else None
                    for ts in groups] for p in periods}
    total = n - (law == "L1249")
    for p in periods:
        for q in range(p,total-p+1):
            if p+q < len(groups):
                continue
            domains = []
            for a,b in zip(coherent[p], coherent[q]):
                if a is None and b is None:
                    break
                domains.append(([a] if a is not None else []) + ([p+b] if b is not None else []))
            if len(domains) == len(groups) and disjoint_choices(domains):
                return True
    return False


def tiny_audit():
    """Enumerate whole five-card decks to verify the orbit shortcuts."""
    from cl1479_model import cycle_shape, one_letter, pattern

    n, length = 5, 6
    patterns = {pattern(word) for word in product(range(n), repeat=length)}
    receipt = {}
    for law in ("L1249", "free"):
        possible, single = set(), set()
        count = 0
        for row in permutations(range(n)):
            if law == "L1249" and cycle_shape(row) not in ((), (3,), (2, 2)):
                continue
            count += 1
            deck = list(range(n))
            histories = []
            for _ in range(length):
                histories.append(deck)
                future = [-1]*n
                for slot, glyph in enumerate(deck):
                    future[row[(slot+1)%n]] = glyph
                deck = future
            single.add(pattern([deck[0] for deck in histories]))
            for r in range(1, n):
                for readers in product((0, r), repeat=length-1):
                    chosen = [histories[0][0], *(deck[slot] for deck, slot in
                                                 zip(histories[1:], readers, strict=True))]
                    possible.add(pattern(chosen))
        assert all(common_two(g,n,law) == (g in possible) for g in patterns)
        assert all(one_letter(g,n,law) == (g in single) for g in patterns)
        receipt[law] = dict(rows=count, possible_two=len(possible),
                            possible_one=len(single), patterns=len(patterns))
    return receipt
