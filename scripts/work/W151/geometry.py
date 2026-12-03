"""Independent finite support checks for rounded source placements."""

from collections import Counter
from itertools import combinations
from pathlib import Path
import sys
from time import perf_counter

from primary import OUT, context, utc, write
from source import BANDS, Site
from phase import SPLIT, TEST, TRAIN
from audit import literal_groups


def site_points(site, size):
    return {(site.body, t) for t in range(site.start, site.start + size)}


def occupied_with_neighbors(sites):
    return {(site.body, t) for site, size in sites for t in range(site.start - 1, site.start + size + 1)}


def support_search(alias, cross, local, cells, sources):
    endpoints = [((site, reg.length)) for reg in (cross, local) for site in [reg.anchor, reg.receiver]]
    if any(site_points(a, sa).intersection(occupied_with_neighbors(((b, sb),)))
           for (a, sa), (b, sb) in combinations(endpoints, 2)):
        return None
    if (cross.receiver.start - cross.anchor.start) % alias:
        return None
    length = cross.length
    blocked = occupied_with_neighbors(endpoints)
    found = {"train": [], "early": [], "late": []}
    for b, row in enumerate(cells):
        if b == local.anchor.body:
            continue
        coords = set(row)
        for t in row:
            footprint = set(range(t, t + length))
            if t % alias != cross.anchor.start % alias or not footprint <= coords:
                continue
            if t < SPLIT < t + length or {(b, x) for x in footprint}.intersection(blocked):
                continue
            role = "train" if b in TRAIN else "early" if t < SPLIT else "late"
            found[role].append(Site(b, t))
    if len({s.body for s in found["train"]}) < 2:
        return None
    both = any(not site_points(a, length).intersection(occupied_with_neighbors(((b, length),)))
               for a, b in combinations(found["early"] + found["late"], 2))
    old = any(not site_points(a, length).intersection(occupied_with_neighbors(((b, length),)))
              for a in found["early"] for b in found["late"])
    single = bool(found["early"] or found["late"])
    if not single:
        return None
    feasible_sources = False
    for left in sources[cross.stratum]:
        for right in sources[local.stratum]:
            a = {(left.runo, t) for start in left.starts for t in range(start, start + cross.length)}
            b = {(right.runo, t) for start in right.starts for t in range(start, start + local.length)}
            if left.donor != right.donor and not a.intersection(b):
                feasible_sources = True
                break
        if feasible_sources:
            break
    if feasible_sources:
        return old, both, single
    return None


def brute_placement(runs, prior, sources, role, rounded, actual, cells):
    expected = Counter()
    begins = [6] if role == "cross" else TRAIN
    ends = [7, 8] if role == "cross" else TEST
    for (length, raw), count in prior.items():
        band = next((b for b in BANDS if raw <= b), None)
        if (length, band) not in sources:
            continue
        for sign in (-1, 1):
            delta = sign * raw
            projected = min(range(-119, 120, 17), key=lambda x: (abs(delta - x), x)) if rounded else delta
            for b in begins:
                for t in cells[b]:
                    if t + length > SPLIT:
                        continue
                    u = t + projected
                    for j in ends:
                        if role == "cross" and u < SPLIT or role == "local" and u + length > SPLIT:
                            continue
                        if all(t + k in cells[b] and u + k in cells[j] for k in range(length)):
                            expected[length, b, t, j, delta, u] += count
    observed = Counter({(r.length, r.anchor.body, r.anchor.start, r.body, r.raw_offset, r.receiving_start): w
                        for r, w in actual.rows()})
    assert observed == expected
    return [len(expected), sum(expected.values())]


def main():
    before, clock = utc(), perf_counter()
    prior, sources, _, runs, proposals, _ = context()
    cells = literal_groups()
    census = {}
    for alias in (17, 34):
        raw = Counter()
        for cross in proposals["cross", True].items:
            for local in proposals["local", True].items:
                viable = support_search(alias, cross, local, cells, sources)
                if viable is None:
                    continue
                for flag, available in zip(("split_added", "any_added_pair", "single_added"), viable):
                    if available:
                        raw[flag] += 1
        census[alias] = dict(raw)
    placement = {f"{role}|{rounded}": brute_placement(runs, prior, sources, role, rounded, options, cells)
                 for (role, rounded), options in proposals.items()}
    write(OUT / "geometry.json", {"start_utc": before, "end_utc": utc(),
          "elapsed_seconds": perf_counter() - clock, "feasible_weighted_raw_proposal_pairs": census,
          "placement_options_and_weights_replayed": placement})
    print(census, placement)


if __name__ == "__main__":
    main()
