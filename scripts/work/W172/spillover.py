"""Find same-source placements that cross the coordinate-only edge mask."""

import argparse
from collections import Counter

from edge_plants import ALIASES, SPLIT, Site, calibration, candidate_layouts, candidate_starts, geometry, heldout, positions


def translated(layout, base, retained):
    size, anchor, receiver, left, right, options = layout
    if left.outside != right.outside:
        return None
    direction = -1 if left.outside == "left" else 1
    for distance in range(1, 9):
        shift = distance * direction
        sites = tuple(Site(site.body, site.start + shift) for site in (anchor, receiver))
        spans = [set(range(site.start, site.start + size)) for site in sites]
        legal = all(span <= set(range(*edge.interval(16))) and span <= base[site.body]
                    and all((t >= SPLIT) == (original.start >= SPLIT) for t in span)
                    for site, span, edge, original in zip(sites, spans, (left, right), (anchor, receiver)))
        if not legal:
            continue
        survives = {offset for offset in range(size)
                    if all(site.start + offset in retained[site.body] for site in sites)}
        if 2 <= len(survives) < size:
            return (size, *sites, left, right, options), shift, sorted(survives)
    return None


def literal_translation(layout, base, retained):
    size, a, b, leg_a, leg_b, _ = layout
    matches = []
    for delta in range(-8, 9):
        if not delta:
            continue
        offsets = set(range(size))
        available = []
        valid = True
        for site, edge in ((a, leg_a), (b, leg_b)):
            moving_left = edge.outside == "left"
            if moving_left != (delta < 0):
                valid = False
                break
            side = site.start >= SPLIT
            footprint = {u for u in base[site.body] if (u >= SPLIT) == side
                         and (1 <= edge.boundary - u <= 16 if moving_left else 0 <= u - edge.boundary < 16)}
            if {site.start + delta + i for i in offsets} - footprint:
                valid = False
                break
            available.append({i for i in offsets if site.start + delta + i in retained[site.body]})
        if valid and 2 <= len(available[0] & available[1]) < size:
            matches.append(delta)
    return min(matches, key=abs) if matches else None


def spillover_menu():
    base_runs, edges, masks = geometry()
    base = tuple(map(set, positions(base_runs)))
    retained = tuple(map(set, masks[8]))
    prior, _ = calibration()
    sources, _ = heldout()
    nominees = candidate_starts(base_runs, edges)
    menus = {}
    summary = {}
    for alias in ALIASES:
        menus[alias] = []
        for layout in candidate_layouts(alias, nominees, prior, sources):
            found = translated(layout, base, retained)
            expected_shift = literal_translation(layout, base, retained)
            assert (None if found is None else found[1]) == expected_shift
            if found:
                menus[alias].append((layout, *found))
        keys = {(found[1][0], found[1][1], found[1][2]) for found in menus[alias]}
        summary[alias] = {"paired_placements": len(menus[alias]), "unique_translated_placements": len(keys),
                          "widths": dict(Counter(layout[0] for layout, *_ in menus[alias])),
                          "translations": dict(Counter(shift for _, _, shift, _ in menus[alias])),
                          "aligned_visible_offsets": dict(Counter(len(offsets) for *_, offsets in menus[alias]))}
    return menus, sources, summary


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("geometry",))
    parser.parse_args()
    print(spillover_menu()[2])
