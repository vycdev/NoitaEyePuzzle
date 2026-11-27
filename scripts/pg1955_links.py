"""Frozen offset-shift links for the Noita puzzle's practice decks."""

from collections import defaultdict
from dataclasses import dataclass
from itertools import combinations

from cz1759_model import signature_hits
from pe1952_detector import MAX_OFFSET, MINIMUM, TRIM, partial_map

VERSION = "pg1955-v1"
G = 16


@dataclass(frozen=True, order=True)
class Geometry:
    pair: tuple[int, int]
    before: tuple[int, int, int, int]
    after: tuple[int, int, int, int]

    @property
    def offsets(self):
        return tuple(right - left for left, _, right, _ in (self.before, self.after))

    @property
    def gaps(self):
        return self.after[0] - self.before[1], self.after[2] - self.before[3]

    @property
    def gap(self):
        return max(self.gaps)


def geometry(windows):
    """Select ordered, disjoint raw windows on both arms with a short trimmed gap."""
    pairs = defaultdict(list)
    for i, left, j, right, width in windows:
        if width >= MINIMUM and abs(right - left) <= MAX_OFFSET:
            pairs[i, j].append((left + TRIM, left + width - TRIM,
                                right + TRIM, right + width - TRIM))
    links = []
    for pair, flanks in sorted(pairs.items()):
        for before, after in combinations(sorted(set(flanks)), 2):
            link = Geometry(pair, before, after)
            if min(link.gaps) >= 2 * TRIM and link.gap <= G:
                if link.offsets[0] != link.offsets[1]:
                    links.append(link)
    return links


def charts(cipher, link):
    left, right = (cipher[m] for m in link.pair)
    return tuple(partial_map(left[a:b], right[c:d])
                 for a, b, c, d in (link.before, link.after))


def detect(cipher):
    windows = signature_hits(cipher)
    links = []
    for link in geometry(windows):
        old, new = charts(cipher, link)
        assert old is not None and new is not None
        shared = tuple(sorted(old.keys() & new.keys()))
        links.append((link, shared, tuple(g for g in shared if old[g] == new[g])))
    return windows, links
