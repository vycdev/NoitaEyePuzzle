"""Extend the physical-prefix menu and certify literal multiset distances."""

import json
from collections import Counter, defaultdict
from itertools import combinations
from random import Random
from time import perf_counter
from typing import NamedTuple

from extensions import edges_of, exact_matching_size, window
from replay import EYE_INTERVALS, physical_inputs
from screen import (
    DRAWS, ENDPOINT_SEED, SHUFFLE_SEED, Site, atlas_masks, draw_body, draw_endpoints,
    free_cells, maximum, movable_graph, no_doubles, prepare_endpoints, read_csv_layout,
    rows_of_candidates, write_receipt,
)

LONG_WIDTHS = (12, 14, 16)


class Span(NamedTuple):
    site: Site
    order: tuple
    glyph_counts: Counter
    at_start: bool


def register(rows, masks):
    sites = {}
    whole = []
    for row in rows:
        width_all = row.high - row.low
        widths = set(LONG_WIDTHS)
        if width_all >= min(LONG_WIDTHS):
            widths.add(width_all)
        for width in sorted(widths):
            allowed = tuple(start for start in range(max(row.low, 0), row.high - width + 1)
                            if masks[row.panel].isdisjoint(range(start, start + width)))
            if row.low in allowed:
                site = Site(row.panel, row.pair, row.low, width)
                sites[site] = allowed
                if width == width_all:
                    whole.append(site)
    return sites, whole


def pair_score(windows, widths, replay=False):
    counts = []
    witnesses = []
    for width in widths:
        group = [span for span in windows if span.site.width == width]
        pairs = literal = profiles = 0
        for left, right in combinations(group, 2):
            if left.site.panel == right.site.panel:
                continue
            pairs += 1
            if replay:
                a, b = Counter(left.order), Counter(right.order)
                lt = {(i, j) for i, j in combinations(range(width), 2) if left.order[i] == left.order[j]}
                rt = {(i, j) for i, j in combinations(range(width), 2) if right.order[i] == right.order[j]}
                literal_match = a == b and left.order != right.order
                profile_match = Counter(a.values()) == Counter(b.values()) and lt != rt
            else:
                literal_match = left.multiset == right.multiset and left.order != right.order
                profile_match = left.profile == right.profile and left.partition != right.partition
            if literal_match:
                literal += 1
                witnesses.append(("literal", left.site, right.site))
            if profile_match:
                profiles += 1
                witnesses.append(("profile", left.site, right.site))
        counts.append([len(group), pairs, literal, profiles])
    return counts, witnesses


def menu(bodies, sites):
    return [span for site in sites if (span := window(bodies, site, 2)) is not None]


def longer_test(bodies, rows, masks):
    pools, whole = register(rows, masks)
    widths = sorted({site.width for site in pools})
    for row in rows:
        full = row.high - row.low
        for width in sorted(set(LONG_WIDTHS) | ({full} if full >= 12 else set())):
            site = Site(row.panel, row.pair, row.low, width)
            independently_allowed = tuple(
                start for start in range(row.low, row.high - width + 1)
                if all(start + width <= lo or hi <= start for lo, hi in EYE_INTERVALS[row.panel])
            )
            assert (site in pools) == (row.low in independently_allowed)
            if site in pools:
                assert pools[site] == independently_allowed
    windows = menu(bodies, pools)
    observed, witnesses = pair_score(windows, widths)
    assert (observed, witnesses) == pair_score(windows, widths, replay=True)
    overall_score = maximum(observed) if observed else 0
    rows_of_repeat = rows_of_candidates(bodies, (span.site for span in windows), pools)
    prepared = prepare_endpoints(rows_of_repeat)
    movable = movable_graph(rows_of_repeat)
    shuffle_rng = Random(SHUFFLE_SEED + 300)
    endpoint_rng = Random(ENDPOINT_SEED + 300)
    free = free_cells(bodies, masks)
    originals = [tuple(body[cell] for cell in cells) for body, cells in zip(bodies, free)]
    histograms = [Counter(body) for body in bodies]
    nulls = {"shuffle": [], "endpoint": []}
    for _ in range(DRAWS):
        packet = []
        for body, mask, cells, values, original in zip(bodies, masks, free, originals, histograms):
            replacement, _ = draw_body(body, cells, values, shuffle_rng)
            assert no_doubles(replacement) and Counter(replacement) == original
            assert all(body[cell] == replacement[cell] for cell in mask)
            packet.append(replacement)
        shuffled = menu(packet, pools)
        shifted = draw_endpoints(prepared, endpoint_rng)
        for arm, spans in (("shuffle", shuffled), ("endpoint", shifted)):
            counts, proof = pair_score(spans, widths)
            assert (counts, proof) == pair_score(spans, widths, replay=True)
            nulls[arm].append(counts)
    tails = {}
    for name, packets in nulls.items():
        scores = [maximum(counts) if counts else 0 for counts in packets]
        ties = scores.count(overall_score)
        exceed = sum(value > overall_score for value in scores)
        tails[name] = {"ties": ties, "exceed": exceed, "p": (1 + ties + exceed) / (DRAWS + 1),
                       "draws_at_score_ceiling": scores.count(1)}
    witness_edges = edges_of((left, right) for _, left, right in witnesses)
    matching = exact_matching_size(witness_edges)
    movable_matching = exact_matching_size(set(movable))
    return {
        "widths": widths,
        "geometry_eligible_by_width": [sum(site.width == width for site in pools) for width in widths],
        "geometry_eligible_complete": whole,
        "repeat_eligible_complete": [span.site for span in windows if span.site in whole],
        "active_endpoints": [(row, [(width, tuple(pool)) for width, pool in settings])
                             for row, settings in rows_of_repeat],
        "counts": observed, "witnesses": witnesses, "top_rate": str(overall_score), "tails": tails,
        "max_disjoint_witness_pairs": matching, "max_disjoint_movable_pairs": movable_matching,
        "passes_exploratory_bar": matching >= 2 and movable_matching >= 2
        and all(tail["p"] <= .05 / 4 for tail in tails.values()),
        "null_packets": nulls,
    }


def repeat_rich_catalogue(bodies, rows, masks):
    by_width = defaultdict(list)
    geometry = Counter()
    for panel, pair, low, high in rows:
        for start in range(max(low, 0), high - 5):
            counts = Counter()
            for stop in range(start, high):
                if stop in masks[panel]:
                    break
                counts[bodies[panel][stop]] += 1
                width = stop - start + 1
                if width < 6:
                    continue
                geometry[width] += 1
                if width - len(counts) >= 2:
                    site = Site(panel, pair, start, width)
                    by_width[width].append(Span(site, bodies[panel][start:stop + 1],
                                               counts.copy(), start == low))
    return by_width, geometry


def sorted_cancellation(a, b):
    """Count unmatched glyphs by merging two sorted lists."""
    i = j = same = 0
    while i < len(a) and j < len(b):
        if a[i] == b[j]:
            same += 1
            i += 1
            j += 1
        elif a[i] < b[j]:
            i += 1
        else:
            j += 1
    return len(a) - same


def collect_distances(bodies, rows, masks):
    catalogue, geometry = repeat_rich_catalogue(bodies, rows, masks)
    independent = set()
    independent_geometry = Counter()
    for panel, pair, low, high in rows:
        body = bodies[panel]
        for width in range(6, high - low + 1):
            for start in range(low, high - width + 1):
                if any(start + width > a and start < b for a, b in EYE_INTERVALS[panel]):
                    continue
                independent_geometry[width] += 1
                if len({glyph for glyph in body[start:start + width]}) <= width - 2:
                    independent.add(Site(panel, pair, start, width))
    assert independent_geometry == geometry
    assert independent == {span.site for spans in catalogue.values() for span in spans}
    modes = {"boundary": {}, "all_offsets": {}}
    max_width = max(row.high - row.low for row in rows)
    for width in range(6, max_width + 1):
        spans = catalogue[width]
        as_sorted = {span.site: sorted(span.order) for span in spans}
        distances = {name: Counter() for name in modes}
        graph = {name: defaultdict(set) for name in modes}
        nearest = {name: [] for name in modes}
        best = {name: width + 1 for name in modes}
        for left, right in combinations(spans, 2):
            if left.site.panel == right.site.panel:
                continue
            deficit = width - sum(min(n, right.glyph_counts[g]) for g, n in left.glyph_counts.items())
            assert deficit == sorted_cancellation(as_sorted[left.site], as_sorted[right.site])
            for name in ("all_offsets", "boundary") if left.at_start and right.at_start else ("all_offsets",):
                distances[name][deficit] += 1
                if deficit <= 2:
                    graph[name][deficit].add(tuple(sorted((left.site.panel, right.site.panel))))
                if deficit < best[name]:
                    best[name] = deficit
                    nearest[name] = []
                if deficit == best[name] and len(nearest[name]) < 3:
                    nearest[name].append(((left.site, right.site), (left.order, right.order)))
        for name in modes:
            modes[name][width] = {
                "repeat_eligible": len(spans) if name == "all_offsets" else sum(s.at_start for s in spans),
                "cross_body_pairs": sum(distances[name].values()),
                "minimum_edits": min(distances[name], default=None),
                "exact_1edit_2edit": [distances[name][i] for i in range(3)],
                "supported_body_pairs": [len(graph[name][i]) for i in range(3)],
                "max_disjoint_body_pairs": [exact_matching_size(graph[name][i]) for i in range(3)],
                "nearest_examples": nearest[name],
            }
    return {"geometric_spans_all_offsets": geometry, "widths": [6, max_width], "modes": modes}


def main():
    began = perf_counter()
    first = (0, 1, 0, 2, 1, 3, 4, 5)
    second = (0, 1, 2, 0, 3, 1, 4, 5)
    for edits in range(3):
        candidate = second[:8 - edits] + (6, 7)[:edits]
        assert sorted_cancellation(sorted(first), sorted(candidate)) == edits
        assert 8 - sum((Counter(first) & Counter(candidate)).values()) == edits
        assert 8 - len(set(candidate)) == 2 and no_doubles(candidate)
    bodies, rows = read_csv_layout()
    direct_bodies, direct_rows = physical_inputs()
    assert bodies == direct_bodies and rows == tuple(direct_rows)
    masks = atlas_masks()
    longer = longer_test(bodies, rows, masks)
    distances = collect_distances(bodies, rows, masks)
    receipt = {"longer_prefix_test": longer, "literal_distance_envelope": distances,
               "elapsed_seconds": perf_counter() - began}
    write_receipt("longer.json", receipt)
    print(json.dumps({key: value for key, value in longer.items()
                      if key not in ("null_packets", "witnesses", "active_endpoints")}))
    for name, entries in distances["modes"].items():
        print(name, {
            "spans": sum(row["repeat_eligible"] for row in entries.values()),
            "pairs": sum(row["cross_body_pairs"] for row in entries.values()),
            "minimum": min((row["minimum_edits"] for row in entries.values()
                            if row["minimum_edits"] is not None), default=None),
            "exact_one_two": list(map(sum, zip(*(row["exact_1edit_2edit"] for row in entries.values())))),
        })


if __name__ == "__main__":
    main()
