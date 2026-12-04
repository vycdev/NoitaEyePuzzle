"""Necessary overlap projection for a wrapped rotor with a fixed set of collisions."""

from collections import Counter
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts/work/W136"))
from roles import Packed as PhasePacked, bits
from literal import Literal as PhaseLiteral, intersections, supports
from search import Capped, grade_common, independent, pair_menu, primary


def addresses(phase, offsets, period):
    return sum(1 << ((phase + offset) % period) for offset in offsets)


def site_components_fit(domains):
    """For domains of size <=2, each component must contain at most one cycle."""
    parent = {}
    glyphs = {}
    sites = {}

    def root(site):
        while parent[site] != site:
            site = parent[site]
        return site

    for choices in domains:
        first = choices & -choices
        second = choices ^ first
        for site in (first, second) if second else (first,):
            if site not in parent:
                parent[site] = site
                glyphs[site] = 0
                sites[site] = 1
        left = root(first)
        if second:
            right = root(second)
            if right != left:
                parent[right] = left
                sites[left] += sites[right]
                glyphs[left] += glyphs[right]
        glyphs[left] += 1
        if glyphs[left] > sites[left]:
            return False
    return True


class Packed(PhasePacked):
    def __init__(self, packet, period, alphabet, offsets):
        super().__init__(packet, period, alphabet)
        assert len(offsets) <= 2 and len(set(offsets)) == len(offsets)
        self.offsets = offsets
        self.domain = tuple(addresses(q, offsets, period) for q in range(period))
        self.overflow = (127 - len(offsets)) * self.lanes.lane_starts

    def check(self, occupied):
        lanes = self.lanes
        high = lanes.high_count_bits
        if self.check_capacity and (lanes.multiply_counts(occupied) + self.over_capacity) & high:
            return "capacity"
        overlap = occupied & lanes.rotate(occupied, self.period - 1)
        if not overlap:
            return "passes"
        if not self.offsets or (lanes.multiply_counts(overlap) + self.overflow) & high:
            return "count"
        domains = {}
        for bit in bits(overlap):
            # W093 packs one 128-bit glyph set per phase.
            phase, glyph = divmod(bit.bit_length() - 1, 128)
            allowed = self.domain[phase]
            narrowed = domains.get(glyph, allowed) & allowed
            if not narrowed:
                return "glyph"
            domains[glyph] = narrowed
        return "passes" if site_components_fit(domains.values()) else "site"


def assignments(options):
    """Independent bipartite matching by an augmenting-path search."""
    owners = {}

    def move(glyph, seen):
        for site in sorted(options[glyph]):
            if site in seen:
                continue
            seen.add(site)
            if site not in owners or move(owners[site], seen):
                owners[site] = glyph
                return True
        return False

    for glyph in sorted(options, key=lambda x: (len(options[x]), x)):
        if not move(glyph, set()):
            return None
    return dict((glyph, site) for site, glyph in owners.items())


def literal_grade(occupied, alphabet, offsets):
    period = len(occupied)
    overlap = intersections(occupied)
    domains = {}
    if max(map(len, occupied)) > alphabet:
        return "capacity", overlap, domains
    if max(map(len, overlap)) > len(offsets):
        return "count", overlap, domains
    for phase, shared in enumerate(overlap):
        allowed = {(phase + offset) % period for offset in offsets}
        for glyph in shared:
            domains.setdefault(glyph, set(allowed)).intersection_update(allowed)
    if any(not domain for domain in domains.values()):
        return "glyph", overlap, domains
    return ("passes" if assignments(domains) is not None else "site"), overlap, domains


class Literal(PhaseLiteral):
    def __init__(self, packet, period, alphabet, offsets):
        super().__init__(packet, period, alphabet)
        self.offsets = offsets

    def check(self, occupied):
        return literal_grade(occupied, self.alphabet, self.offsets)[0]


def describe(packet, period, alphabet, offsets, origins):
    occupied = supports(packet, period, origins)
    grade, overlap, domains = literal_grade(occupied, alphabet, offsets)
    return {
        "origins": origins, "grade": grade,
        "max_support": max(map(len, occupied)),
        "overlaps": {q: sorted(shared) for q, shared in enumerate(overlap) if shared},
        "domains": {glyph: sorted(options) for glyph, options in sorted(domains.items())},
    }


def reorder_pairs(pairs, order, period):
    by_index = {tuple(row["bodies"]): row for row in pairs}
    result = []
    for left, old_left in enumerate(order):
        for right in range(left + 1, len(order)):
            old_right = order[right]
            key = tuple(sorted((old_left, old_right)))
            row = by_index[key]
            passed = row["passed"]
            if old_left > old_right:
                passed = sorted((-offset) % period for offset in passed)
            result.append({"bodies": [left, right], "passed": passed, "counts": row["counts"]})
    return result


def census(packet, period, alphabet, offsets, deadline, replay=False, limit=1):
    began = time.process_time()
    engine_type = Literal if replay else Packed
    engine = engine_type(packet, period, alphabet, offsets)
    result = {"common": grade_common(engine)}
    try:
        pairs = pair_menu(engine, deadline)
        result["pairs"] = pairs
    except Capped:
        result.update(tree={"status": "capped", "survivors": []},
                      cpu_seconds=time.process_time() - began)
        return result

    if replay:
        order = (0, *reversed(range(1, len(packet))))
        reversed_engine = engine_type(tuple(packet[i] for i in order), period, alphabet, offsets)
        tree = independent(reversed_engine, reorder_pairs(pairs, order, period), deadline, limit)
        tree["body_order"] = order
        for i, placement in enumerate(tree["survivors"]):
            tree["survivors"][i] = [placement[order.index(j)] for j in range(len(order))]
    else:
        tree = primary(engine, pairs, deadline, limit)
    result.update(tree=tree, cpu_seconds=time.process_time() - began)
    return result


def counts(rows):
    tally = Counter()
    for row in rows:
        tally.update(row["counts"])
    return dict(tally)
