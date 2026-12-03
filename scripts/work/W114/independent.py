"""Independent equality signatures and exact no-double carrier checks for W114."""

from collections import Counter
from functools import lru_cache

from extend import direct_types


def equal_pairs(values):
    """Set bit j*(j-1)/2+i exactly when sites i<j contain the same token."""
    positions = {}
    result = 0
    for j, value in enumerate(values):
        previous = positions.get(value, 0)
        result |= previous << (j * (j - 1) // 2)
        positions[value] = previous | 1 << j
    return result


def no_double(stream):
    return all(a != b for a, b in zip(stream, stream[1:]))


def labels(text):
    return text[14:16], text[16:]


def compatible_count(a, b):
    ap, at, ab = a
    bp, bt, bb = b
    return (sum(ab.values()) * sum(bb.values()) - sum(n * bp[k] for k, n in ap.items())
            - sum(n * bt[k] for k, n in at.items()) + sum(n * bb[k] for k, n in ab.items()))


class DirectCarriers:
    """A complete carrier scan unless a triple already proves any partner can work."""

    def __init__(self, early):
        self.early = tuple(dict.fromkeys(row.text for row in early))
        self.scans = Counter()

    @lru_cache(maxsize=None)
    def carriers(self, text):
        if not no_double(direct_types(text)[2:]):
            self.scans["intrinsic_blockers"] += 1
            return (), None
        independent = []
        counts = tuple(Counter() for _ in range(3))
        for host in self.early:
            self.scans["full_body_trials"] += 1
            if not no_double(direct_types(host[:16] + text + host[16:])):
                continue
            prefix, tail = labels(host)
            if all(prefix != p and tail != t for p, t in independent):
                independent.append((prefix, tail))
                if len(independent) == 3:
                    self.scans["universally_pairable_by_triple"] += 1
                    return independent, None
            counts[0][prefix] += 1
            counts[1][tail] += 1
            counts[2][prefix, tail] += 1
        self.scans["exhausted_carrier_menus"] += 1
        return independent, counts

    def feasible(self, a, b):
        triple_a, counts_a = self.carriers(a.text)
        triple_b, counts_b = self.carriers(b.text)
        if not triple_a or not triple_b:
            return False
        if len(triple_a) == 3 or len(triple_b) == 3:
            return True
        return compatible_count(counts_a, counts_b) > 0
