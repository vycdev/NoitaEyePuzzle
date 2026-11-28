"""Rank space-relative move support from an opening pattern and practice glyphs."""

from collections import defaultdict
from itertools import combinations
from math import log


class InconsistentOpening(ValueError):
    pass


def phases(packet):
    """Numbers in each signature are the clocks of earlier space actions."""
    groups = defaultdict(lambda: defaultdict(set))
    space = packet["a"] - 1
    for crib, cipher in zip(packet["crib"], packet["ciphertext"], strict=True):
        signature = ()
        for t, (reader, glyph) in enumerate(zip(crib, cipher, strict=True)):
            if reader is None:
                break
            if not 0 <= reader <= space:
                raise ValueError("Support ranking requires an equality-pattern crib")
            groups[signature][glyph].add((reader, t))
            if reader == space:
                signature += (t,)
    return {history: {g: sorted(cells) for g, cells in observed.items()}
            for history, observed in groups.items()}


class ReaderOffsets:
    """Pure advances tie some reader sites by exact cyclic offsets."""

    def __init__(self, groups, space, n):
        self.n = n
        full = (1 << n) - 1
        graph = defaultdict(set)
        graph[space]
        for observed in groups.values():
            for cells in observed.values():
                x, t = cells[0]
                graph[x]
                for y, u in cells[1:]:
                    graph[x].add((y, (t - u) % n))
                    graph[y].add((x, (u - t) % n))
        self.coords = {}
        domains = []
        for reader in [space, *sorted(set(graph) - {space})]:
            if reader in self.coords:
                continue
            comp = len(domains)
            domains.append(1 if reader == space else full)
            self.coords[reader] = (comp, 0)
            queue = [reader]
            for x in queue:
                _, site = self.coords[x]
                for y, delta in sorted(graph[x]):
                    required = (comp, (site + delta) % n)
                    if y in self.coords:
                        if self.coords[y] != required:
                            raise InconsistentOpening("Incompatible pure-advance equalities")
                    else:
                        self.coords[y] = required
                        queue.append(y)

        self.allowed = [[full] * len(domains) for _ in domains]
        for x, y in combinations(sorted(self.coords), 2):
            self.forbid_difference(x, y, (-1, 0, 1))
        for observed in groups.values():
            representatives = [cells[0] for cells in observed.values()]
            for (x, t), (y, u) in combinations(representatives, 2):
                self.forbid_difference(x, y, (t - u,))

        changed = True
        while changed:
            changed = False
            for i, domain in enumerate(domains):
                reduced = domain
                for j, other in enumerate(domains):
                    allowed = self.allowed[i][j]
                    if i == j or allowed == full:
                        continue
                    reduced = sum(1 << r for r in bits(reduced)
                                  if other & (((allowed << r) & full) | (allowed >> (n - r))))
                if not reduced:
                    raise InconsistentOpening("No placement for a relative reader component")
                changed |= reduced != domain
                domains[i] = reduced
        self.domains = [tuple(bits(d)) for d in domains]

    def forbid_difference(self, x, y, differences):
        i, first = self.coords[x]
        j, second = self.coords[y]
        for d in differences:
            shift = (d - second + first) % self.n
            if i == j:
                if not shift:
                    raise InconsistentOpening("Conflicting equalities and reader spacing")
                continue
            self.allowed[i][j] &= ~(1 << shift)
            self.allowed[j][i] &= ~(1 << ((-shift) % self.n))

    def locations(self, x, y):
        i, first = self.coords[x]
        j, second = self.coords[y]
        n = self.n
        if i == j:
            return tuple(((offset + first) % n, (offset + second) % n)
                         for offset in self.domains[i])
        allowed = self.allowed[i][j]
        return tuple(((left + first) % n, (right + second) % n)
                     for left in self.domains[i] for right in self.domains[j]
                     if allowed & (1 << ((right - left) % n)))


def bits(mask):
    while mask:
        low = mask & -mask
        yield low.bit_length() - 1
        mask ^= low


def projected_counts(locations, n, lead, tail):
    diagonal = [0] * n
    incident = [0] * n
    for x, y in locations:
        p, q = (x + lead) % n, (y + tail) % n
        if p == q:
            diagonal[p] += 1
        else:
            incident[p] += 1
            incident[q] += 1
    return diagonal, incident


def observations(packet):
    n, space = packet["n"], packet["a"] - 1
    groups = phases(packet)
    readers = ReaderOffsets(groups, space, n)
    locations = {}
    factors = set()
    bridges = 0
    for history, after in sorted(groups.items()):
        before = groups.get(history[:-1]) if history else None
        if not before:
            continue
        bridges += 1
        clock = history[-1]
        for g, left in sorted(before.items()):
            x, t = left[0]
            for h, right in sorted(after.items()):
                y, u = right[0]
                # An ordinary run can be projected in either direction to
                # the clock immediately after the space's shared advance.
                factors.add((x, y, (t - clock - 1) % n, (u - clock - 1) % n, g == h))
    records = []
    for x, y, lead, tail, repeats in sorted(factors):
        if (x, y) not in locations:
            locations[x, y] = readers.locations(x, y)
        placements = locations[x, y]
        diagonal, incident = projected_counts(placements, n, lead, tail)
        records.append((diagonal, incident, len(placements), repeats))
    return readers, records, bridges


def match_probabilities(n, w, diagonal, touching, all_diagonal, total):
    """One-edge equality probability conditional on a site's membership."""
    others = n - 1
    off = total - all_diagonal
    # Given two distinct active positions, a uniform derangement maps one
    # to the other with probability 1/(w-1).
    if_active = ((all_diagonal - diagonal) * (n - w) / others
                 + touching / others
                 + (off - touching) * (w - 2) / (others * (n - 2))) / total
    if_inactive = (diagonal + (all_diagonal - diagonal) * (n - 1 - w) / others
                   + (off - touching) * w / (others * (n - 2))) / total
    return if_active, if_inactive


def rank_support(packet):
    n, width = packet["n"], packet["width"]
    if not 2 <= width < n:
        raise ValueError("The support score requires a nontrivial partial derangement")
    soft, require, exclude = [0.0] * n, [0] * n, [0] * n
    details = {}
    try:
        readers, records, bridges = observations(packet)
        details.update(bridges=bridges, one_space_factors=len(records),
                       repeated_glyph_factors=sum(row[-1] for row in records),
                       component_rotation_counts=[len(d) for d in readers.domains],
                       fixed_observed_readers=sum(len(readers.domains[c]) == 1
                                                  for c, _ in readers.coords.values()))
        for diagonal, incident, total, repeats in records:
            if not total:
                raise InconsistentOpening("A bridge has no compatible reader positions")
            all_diagonal = sum(diagonal)
            for p in range(n):
                active, inactive = match_probabilities(n, width, diagonal[p], incident[p],
                                                       all_diagonal, total)
                if not repeats:
                    active, inactive = 1 - active, 1 - inactive
                if max(active, inactive) <= 1e-12:
                    raise InconsistentOpening("A one-space comparison is impossible")
                if inactive <= 1e-12:
                    require[p] += 1
                elif active <= 1e-12:
                    exclude[p] += 1
                else:
                    soft[p] += log(active / inactive)
        if any(r and e for r, e in zip(require, exclude, strict=True)) or sum(bool(r) for r in require) > width:
            raise InconsistentOpening("Contradictory one-space support requirements")
        if sum(not e for e in exclude) < width:
            raise InconsistentOpening("Too few positions remain after one-space exclusions")
    except InconsistentOpening as exc:
        return dict(status="INCONSISTENT", reason=str(exc), order=list(range(n)),
                    required=[], excluded=[], log_odds=[0.0] * n, **details)

    order = sorted(range(n), key=lambda p: (-bool(require[p]), bool(exclude[p]), -soft[p], p))
    return dict(status="RANKED", order=order, required=[p for p in range(n) if require[p]],
                excluded=[p for p in range(n) if exclude[p]], log_odds=soft, **details)


if __name__ == "__main__":
    from pathlib import Path
    import sys
    from time import process_time

    from ft1578_runtime import read, write

    packet = read(sys.argv[1])
    assert set(packet) == {"n", "a", "width", "ciphertext", "crib"}
    started = process_time()
    result = rank_support(packet)
    write(Path(sys.argv[2]), result | {"cpu_seconds": process_time() - started})
