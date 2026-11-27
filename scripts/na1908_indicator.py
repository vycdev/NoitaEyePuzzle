"""Physical two-card indicator deck and exact name-invariant phase check."""

from dataclasses import dataclass
from itertools import combinations
from math import comb, factorial, log2, perm

from nj1775_model import bank, bank_count


def key_bounds():
    reset = log2(factorial(83))
    belt_readers = log2(bank_count(81, 26) * factorial(26))
    full_readers = log2(bank_count(83, 27) * factorial(27))
    return {
        "indicator": reset + log2(27 * perm(82, 27)) + belt_readers,
        "glyph_feedback": reset + full_readers + 83 + 2 * log2(comb(83, 7) * 1854),
        "distinct_strides": reset + full_readers + log2(comb(83, 2) * perm(82, 27)),
    }


@dataclass(frozen=True)
class Key:
    reset: tuple
    readers: tuple
    indicator: int
    swaps: tuple

    @property
    def belt_size(self):
        return len(self.reset) - 2


def belt_destination(site, n, swap):
    site = (site - 1) % n
    if swap is None:
        return site
    neighbor = (swap + 1) % n
    if site == swap:
        return neighbor
    if site == neighbor:
        return swap
    return site


def make_key(generator, n=81, k=27):
    reset = tuple(generator.sample(range(n + 2), n + 2))
    indicator = generator.randrange(k)
    readers = list(bank("no-adjacent", generator.getrandbits(64), n=n, k=k - 1))
    readers.insert(indicator, n)
    occupied = set(readers)
    available = list(range(n)) + [None]
    swaps = []
    for letter, reader in enumerate(readers):
        legal = [s for s in available if letter == indicator
                 or belt_destination(reader, n, s) not in occupied]
        selected = generator.choice(legal)
        swaps.append(selected)
        available.remove(selected)
    return Key(reset, tuple(readers), indicator, tuple(swaps))


def encode(plain, key):
    """Rotate/swap physical cards after each read."""
    n = key.belt_size
    output = []
    for body in plain:
        belt = list(key.reset[:n])
        pocket = list(key.reset[n:])
        previous = False
        row = []
        for letter in body:
            marker = letter == key.indicator
            row.append(pocket[0] if marker else belt[key.readers[letter]])
            belt = belt[1:] + belt[:1]
            swap = key.swaps[letter]
            if swap is not None:
                neighbor = (swap + 1) % n
                belt[swap], belt[neighbor] = belt[neighbor], belt[swap]
            if marker or not previous:
                pocket.reverse()
            previous = marker
        output.append(row)
    return output


def decode(cipher, key):
    """Follow glyph positions through independently built push tables."""
    n = key.belt_size
    readers = {site: letter for letter, site in enumerate(key.readers)}
    banks = [tuple(belt_destination(site, n, swap) for site in range(n))
             for swap in key.swaps]
    reset = [key.reset.index(glyph) for glyph in range(n + 2)]
    output = []
    for body in cipher:
        positions = reset[:]
        previous = False
        row = []
        for glyph in body:
            letter = readers.get(positions[glyph])
            if letter is None:
                return None
            row.append(letter)
            marker = letter == key.indicator
            flip = bool(marker or not previous)
            positions = [banks[letter][site] if site < n else n + ((site - n) ^ flip)
                         for site in positions]
            previous = marker
        output.append(row)
    return output


def cuts_and_prefixes(lengths, pairs):
    """Count a tree cell at its first body, with every fork child separate."""
    cuts = [0] * len(lengths)
    shared = [0] * len(lengths)
    for i, j, fork in pairs:
        cuts[j] = max(cuts[j], fork)
        shared[i] = max(shared[i], fork)
        shared[j] = max(shared[j], fork)
    return cuts, shared


def positions_for(rows):
    positions = []
    for row in rows:
        index = {}
        for tick, glyph in enumerate(row):
            index.setdefault(glyph, []).append(tick)
        positions.append(index)
    return positions


def emissions(rows, positions, a, b):
    """For each marked cell, give the required reset orientation (zero or one)."""
    for i, (row, index) in enumerate(zip(rows, positions, strict=True)):
        previous = None
        phase = 0
        for tick in sorted([*index.get(a, ()), *index.get(b, ())]):
            if previous is None:
                phase = tick % 2
            else:
                gap = tick - previous
                phase ^= 1 if gap == 1 else (gap - 1) % 2
            yield (i, tick), phase ^ (row[tick] == b)
            previous = tick


def costs(rows, pairs):
    cuts, _ = cuts_and_prefixes(list(map(len, rows)), pairs)
    positions = positions_for(rows)
    observed = sorted({glyph for row in rows for glyph in row})
    result = {}
    for a, b in combinations(observed, 2):
        sides = [0, 0]
        for (i, tick), orientation in emissions(rows, positions, a, b):
            if tick >= cuts[i]:
                sides[orientation] += 1
        result[a, b] = (sides[1], sides[0])
    return result


def score(rows, pairs, windows):
    table = costs(rows, pairs)
    best = min(min(values) for values in table.values())
    cuts, shared = cuts_and_prefixes(list(map(len, rows)), pairs)
    aligned = [((w["i"], w["s"] + p), (w["j"], w["t"] + p))
               for w in windows for p in range(w["n"])]
    window_cells = {cell for comparison in aligned for cell in comparison}
    positions = positions_for(rows)
    diagnostic = []
    for (a, b), values in table.items():
        if min(values) != best:
            continue
        required = dict(emissions(rows, positions, a, b))
        jointly_marked = [(left, right) for left, right in aligned
                          if left in required and right in required]
        chart_clashes = sum(required[left] != required[right] for left, right in jointly_marked)
        for orientation, clash in enumerate(values):
            if clash != best:
                continue
            bad = {cell for cell, value in required.items()
                   if cell[1] >= cuts[cell[0]] and value != orientation}
            # A shared tree node counts as in a window if any representative is in it.
            in_window = sum(any((j, tick) in window_cells and rows[j][:tick + 1] == rows[i][:tick + 1]
                                for j in range(len(rows))) for i, tick in bad)
            opening = sum(tick < shared[i] for i, tick in bad)
            diagnostic.append((opening, len(bad) - opening, in_window, len(bad) - in_window,
                               len(jointly_marked), chart_clashes))
    labels = ("shared_opening_clashes", "fork_and_later_clashes", "raw_window_clashes",
              "outside_raw_windows_clashes", "jointly_marked_window_edges", "window_phase_clashes")
    return dict(clashes=best, pair_candidates=len(table), tied_orientations=len(diagnostic),
                diagnostics={label: [min(values), max(values)]
                             for label, values in zip(labels, zip(*diagnostic), strict=True)})
