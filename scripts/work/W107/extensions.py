"""Screen a small common shift and bound all displacements within a row."""

import json
from collections import Counter, defaultdict
from itertools import combinations
from random import Random
from time import perf_counter

from replay import EYE_INTERVALS, physical_inputs
from screen import (
    DRAWS, ENDPOINT_SEED, SHUFFLE_SEED, WIDTHS, Site, Window, atlas_masks,
    draw_body, free_cells, maximum, movable_graph, no_doubles,
    read_csv_layout, score, write_receipt,
)


def all_positions(rows, masks):
    return {
        (row.panel, row.pair, width): tuple(
            start for start in range(max(0, row.low), row.high - width + 1)
            if masks[row.panel].isdisjoint(range(start, start + width))
        )
        for row in rows for width in WIDTHS
    }


def cohort(rows, offsets, positions):
    return {
        offset: tuple(Site(row.panel, row.pair, row.low + offset, width)
                      for row in rows for width in WIDTHS
                      if row.low + offset in positions[row.panel, row.pair, width])
        for offset in offsets
    }


def window(bodies, site, threshold):
    unit = bodies[site.panel][site.start:site.start + site.width]
    histogram = Counter(unit)
    if site.width - len(histogram) < threshold:
        return None
    first = {}
    return Window(site, tuple(unit), tuple(sorted(unit)), tuple(sorted(histogram.values())),
                  tuple(first.setdefault(glyph, i) for i, glyph in enumerate(unit)))


def windows_for(bodies, sites, threshold):
    return [result for site in sites if (result := window(bodies, site, threshold)) is not None]


def direct(bodies, sites, threshold):
    states = {}
    for site in sites:
        order = bodies[site.panel][site.start:site.start + site.width]
        histogram = {glyph: order.count(glyph) for glyph in set(order)}
        if site.width - len(histogram) >= threshold:
            mask = sum(1 << bit for bit, (i, j) in enumerate(combinations(range(site.width), 2))
                       if order[i] == order[j])
            states[site] = tuple(order), histogram, Counter(histogram.values()), mask
    counts = []
    witnesses = set()
    identical = set()
    for width in WIDTHS:
        eligible = [site for site in states if site.width == width]
        pairs = literal = profile = 0
        for left, right in combinations(eligible, 2):
            if left.panel == right.panel:
                continue
            pairs += 1
            a, ah, ap, ak = states[left]
            b, bh, bp, bk = states[right]
            if ah == bh:
                if a == b:
                    identical.add((left, right))
                else:
                    literal += 1
                    witnesses.add(("literal", left, right))
            if ap == bp and ak != bk:
                profile += 1
                witnesses.add(("profile", left, right))
        counts.append((len(eligible), pairs, literal, profile))
    return tuple(counts), witnesses, identical


def exact_matching_size(edges):
    if not edges:
        return 0
    pivot = min(min(edge) for edge in edges)
    unused = {edge for edge in edges if pivot not in edge}
    return max([exact_matching_size(unused)] + [
        1 + exact_matching_size({edge for edge in unused if partner not in edge})
        for pair in edges if pivot in pair for partner in pair if partner != pivot
    ])


def edges_of(pairs):
    return {tuple(sorted((left.panel, right.panel))) for left, right in pairs}


def describe(bodies, sites, threshold):
    counts, witnesses = score(windows_for(bodies, sites, threshold), True)
    counts_alt, witnesses_alt, identical = direct(bodies, sites, threshold)
    assert counts == counts_alt and set(witnesses) == witnesses_alt
    return counts, witnesses, identical


def shuffles(bodies, masks, observed, threshold, seed):
    rng = Random(seed)
    free = free_cells(bodies, masks)
    originals = [tuple(body[cell] for cell in cells) for body, cells in zip(bodies, free)]
    histograms = [Counter(body) for body in bodies]
    for _ in range(DRAWS):
        packet = []
        for body, mask, cells, values, hist in zip(bodies, masks, free, originals, histograms):
            shuffled, _ = draw_body(body, cells, values, rng)
            assert Counter(shuffled) == hist and no_doubles(shuffled)
            assert all(body[cell] == shuffled[cell] for cell in mask)
            packet.append(shuffled)
        yield [score(windows_for(packet, sites, threshold))[0] for sites in observed.values()]


def endpoint_cohort(bodies, observed, positions, threshold):
    rows = defaultdict(list)
    for offset, sites in observed.items():
        for site in sites:
            if window(bodies, site, threshold) is None:
                continue
            choices = positions[site.panel, site.pair, site.width]
            spans = [Site(site.panel, site.pair, i, site.width) for i in choices]
            allowed = {span.site.start: span for span in windows_for(bodies, spans, threshold)}
            assert site.start in allowed
            rows[site.panel, site.pair].append((offset, site.width, allowed))
    return tuple(sorted(rows.items()))


def endpoint_draws(rows, offsets, seed):
    rng = Random(seed)
    prepared = [(sorted(set().union(*(pool for _, _, pool in menus))), menus) for _, menus in rows]
    for _ in range(DRAWS):
        chosen = defaultdict(list)
        for candidates, menus in prepared:
            priority = candidates.copy()
            rng.shuffle(priority)
            for offset, _, pool in menus:
                chosen[offset].append(next(pool[start] for start in priority if start in pool))
        yield [score(chosen[offset])[0] for offset in offsets]


def analyze_offsets(bodies, masks, positions, observed, threshold, increment):
    offsets = tuple(observed)
    detail = {}
    menus = endpoint_cohort(bodies, observed, positions, threshold)
    ratios = {}
    for offset, sites in observed.items():
        counts, witnesses, identical = describe(bodies, sites, threshold)
        candidates = [((panel, pair), [(width, pool) for level, width, pool in pools if level == offset])
                      for (panel, pair), pools in menus]
        edges = edges_of((left, right) for _, left, right in witnesses)
        detail[offset] = {
            "geometric_sites": [sum(site.width == width for site in sites) for width in WIDTHS],
            "counts": counts, "witnesses": summarize_witnesses(bodies, witnesses),
            "literal_identical": len(identical), "matching_size": exact_matching_size(edges),
            "movable_matching_size": exact_matching_size(movable_graph(candidates)),
            "endpoint_pool_sizes": dict(sorted(Counter(
                len(pool) for _, pools in candidates for _, pool in pools
            ).items())),
        }
        ratios[offset] = maximum(counts)
    top = max(ratios.values())
    tails = {}
    tally = {}
    for label, packets in (
        ("shuffle", list(shuffles(bodies, masks, observed, threshold, SHUFFLE_SEED + increment))),
        ("endpoint", list(endpoint_draws(menus, offsets, ENDPOINT_SEED + increment))),
    ):
        fractions = [max(map(maximum, packet)) for packet in packets]
        ties = fractions.count(top)
        exceed = sum(value > top for value in fractions)
        # Cross multiplication gives the same inclusive rank without fraction construction.
        inclusive = sum(any(max(sum(row[2] for row in counts), sum(row[3] for row in counts))
                            * top.denominator >= top.numerator * max(1, sum(row[1] for row in counts))
                            for counts in packet) for packet in packets)
        assert ties + exceed == inclusive
        tails[label] = {"ties": ties, "exceed": exceed, "p": (inclusive + 1) / (DRAWS + 1)}
        tally[label] = packets
    winners = [offset for offset, rate in ratios.items() if rate == top]
    support = any(detail[offset]["matching_size"] >= 2 and detail[offset]["movable_matching_size"] >= 2
                  for offset in winners)
    return {
        "threshold": threshold, "offsets": detail, "winners": winners, "tails": tails, "max_rate": str(top),
        "clears_exploratory_bar": support and all(tail["p"] <= .05 / 3 for tail in tails.values()),
        "null_packets": tally,
    }


def summarize_witnesses(bodies, witnesses):
    return [{"component": tag, "sites": (left, right),
             "orders": [bodies[s.panel][s.start:s.start + s.width] for s in (left, right)]}
            for tag, left, right in sorted(witnesses)]


def envelope(bodies, positions, threshold):
    sites = tuple(Site(panel, pair, start, width)
                  for (panel, pair, width), starts in positions.items() for start in starts)
    counts, witnesses, identical = describe(bodies, sites, threshold)
    literal = {(left, right) for tag, left, right in witnesses if tag == "literal"}
    profile = {(left, right) for tag, left, right in witnesses if tag == "profile"} - literal
    menus = {"literal_reordered": literal, "literal_identical": identical, "profile_only": profile}
    return {
        "threshold": threshold, "counts": counts,
        "geometric_sites": [sum(site.width == width for site in sites) for width in WIDTHS],
        "classes": {
            name: {"counts_by_width": [sum(a.width == width for a, _ in pairs) for width in WIDTHS],
                   "matching_size": exact_matching_size(edges_of(pairs)),
                   "witnesses": summarize_witnesses(bodies, ((name, a, b) for a, b in pairs))
                   if name != "profile_only" else []}
            for name, pairs in menus.items()
        },
    }


def main():
    began = perf_counter()
    bodies, rows = read_csv_layout()
    independently_read, replay_rows = physical_inputs()
    assert independently_read == bodies and tuple(replay_rows) == rows
    masks = atlas_masks()
    positions = all_positions(rows, masks)
    for (panel, pair, width), starts in positions.items():
        low, high = next((row[2], row[3]) for row in replay_rows if row[:2] == (panel, pair))
        assert starts == tuple(start for start in range(low, high - width + 1)
                               if all(start + width <= a or b <= start for a, b in EYE_INTERVALS[panel]))
    relaxed = analyze_offsets(bodies, masks, positions, cohort(rows, (0,), positions), 1, 100)
    shifted = analyze_offsets(bodies, masks, positions, cohort(rows, (1, 2, 3), positions), 2, 200)
    envelope_rows = [envelope(bodies, positions, threshold) for threshold in (1, 2)]
    result = {"relaxed": relaxed, "shifted": shifted, "full_within_row_envelope": envelope_rows,
              "elapsed_seconds": perf_counter() - began}
    write_receipt("extensions.json", result)
    print(json.dumps({arm: {k: v for k, v in result[arm].items() if k != "null_packets"}
                      for arm in ("relaxed", "shifted")}))
    print(json.dumps([{**entry, "classes": {
        name: {key: value for key, value in data.items() if key != "witnesses"}
        for name, data in entry["classes"].items()
    }} for entry in envelope_rows]))


if __name__ == "__main__":
    main()
