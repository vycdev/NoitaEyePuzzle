"""Screen canonical physical row prefixes for cross-panel reorderings."""

import hashlib
import json
import sys
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import combinations
from pathlib import Path
from random import Random
from time import perf_counter
from typing import NamedTuple

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts"))
from work.W056.screen import atlas_masks, draw_body, free_cells, no_doubles
from work.W007.delayed_parity import LENGTHS, ORDER
from work.W086.terminal import NAMES, load_csv

OUT = ROOT / "results/work/W107"
INPUTS = (
    "data/derived/messages.json",
    "data/derived/trigrams.csv",
    "notes/EYE_PASSAGE_CONTEXT_ATLAS_20261029.md",
)
WIDTHS = (6, 8, 10)
DRAWS = 399
SHUFFLE_SEED = 2026120310701
ENDPOINT_SEED = 2026120310702
CONTROL_SEED = 2026120310703


class PhysicalRow(NamedTuple):
    panel: int
    pair: int
    low: int
    high: int


class Site(NamedTuple):
    panel: int
    pair: int
    start: int
    width: int


class Window(NamedTuple):
    site: Site
    order: tuple
    multiset: tuple
    profile: tuple
    partition: tuple


def read_csv_layout():
    panels = load_csv()
    bodies = tuple(tuple(cell.value for cell in panels[name][1:]) for name in NAMES)
    assert tuple(map(len, bodies)) == LENGTHS
    assert all(map(no_doubles, bodies))
    assert len(set().union(*map(set, bodies))) == 83
    rows = []
    for panel, name in enumerate(NAMES):
        assert panels[name][1].value == 66
        by_row = defaultdict(list)
        for cell in panels[name]:
            by_row[cell.pair].append(cell.index - 1)
        for pair, indices in by_row.items():
            assert indices == list(range(indices[0], indices[-1] + 1))
            rows.append(PhysicalRow(panel, pair, indices[0], indices[-1] + 1))
    return bodies, tuple(rows)


def geometry(rows, masks):
    """Keep row-start registration independent of clipping and repeat content."""
    starts = []
    pools = {}
    for row in rows:
        for width in WIDTHS:
            allowed = tuple(
                start for start in range(max(row.low, 0), row.high - width + 1)
                if masks[row.panel].isdisjoint(range(start, start + width))
            )
            if row.low in allowed:
                site = Site(row.panel, row.pair, row.low, width)
                starts.append(site)
                pools[site] = allowed
    return tuple(starts), pools


def make_window(body, site):
    unit = tuple(body[site.start:site.start + site.width])
    assert len(unit) == site.width
    counts = Counter(unit)
    if site.width - len(counts) < 2:
        return None
    first_position = {}
    partition = tuple(first_position.setdefault(label, i) for i, label in enumerate(unit))
    return Window(site, unit, tuple(sorted(unit)), tuple(sorted(counts.values())), partition)


def window_menu(bodies, sites):
    return tuple(
        window for site in sites
        if (window := make_window(bodies[site.panel], site)) is not None
    )


def rows_of_candidates(bodies, sites, pools, repeat_only=True):
    """Group uniform endpoint choices by row and width in deterministic order."""
    rows = defaultdict(list)
    for site in sites:
        options = [Site(site.panel, site.pair, start, site.width) for start in pools[site]]
        windows = tuple((option.start, make_window(bodies[site.panel], option))
                        for option in options)
        allowed = {start: window for start, window in windows
                   if not repeat_only or window is not None}
        assert site.start in allowed
        rows[site.panel, site.pair].append((site.width, allowed))
    return tuple(rows.items())


def prepare_endpoints(rows):
    return tuple(
        (sorted(set().union(*(pool for _, pool in menus))), tuple(pool for _, pool in menus))
        for _, menus in rows
    )


def draw_endpoints(prepared, rng):
    windows = []
    for starts, menus in prepared:
        order = starts.copy()
        rng.shuffle(order)
        for pool in menus:
            window = next(pool[start] for start in order if start in pool)
            if window is not None:
                windows.append(window)
    return tuple(windows)


def score(windows, keep_witnesses=False):
    counts = []
    witnesses = []
    for width in WIDTHS:
        group = [window for window in windows if window.site.width == width]
        panels = Counter(window.site.panel for window in group)
        eligible = sum(count * (len(group) - count) for count in panels.values()) // 2
        multiset = defaultdict(list)
        profile = defaultdict(list)
        for window in group:
            multiset[window.multiset].append(window)
            profile[window.profile].append(window)

        hits = []
        for component, classes, distinct in (
            ("literal", multiset, "order"), ("profile", profile, "partition")
        ):
            n = 0
            for matches in classes.values():
                for left, right in combinations(matches, 2):
                    if left.site.panel != right.site.panel and getattr(left, distinct) != getattr(right, distinct):
                        n += 1
                        if keep_witnesses:
                            witnesses.append((component, left.site, right.site))
            hits.append(n)
        counts.append((len(group), eligible, *hits))
    return tuple(counts), tuple(witnesses)


def maximum(counts):
    _, eligible, literal, profile = map(sum, zip(*counts))
    return Fraction(max(literal, profile), eligible) if eligible else Fraction(0)


def disjoint(edges):
    return any(len(set(first + second)) == 4 for first, second in combinations(sorted(edges), 2))


def movable_graph(rows):
    sites = [(panel, width, len(pool) > 1)
             for (panel, _), menus in rows for width, pool in menus]
    return sorted({tuple(sorted((p, q))) for (p, width, moves), (q, other, shifts)
                   in combinations(sites, 2) if p != q and width == other and (moves or shifts)})


def shuffle_draws(bodies, masks, sites, rng):
    free = free_cells(bodies, masks)
    originals = [tuple(body[cell] for cell in cells) for body, cells in zip(bodies, free)]
    histograms = [Counter(body) for body in bodies]
    for _ in range(DRAWS):
        packet = []
        attempts = []
        for body, mask, cells, values, histogram in zip(bodies, masks, free, originals, histograms):
            shuffled, tries = draw_body(body, cells, values, rng)
            assert Counter(shuffled) == histogram
            assert all(shuffled[cell] == body[cell] for cell in mask)
            assert no_doubles(shuffled)
            packet.append(shuffled)
            attempts.append(tries)
        yield score(window_menu(packet, sites))[0], attempts


def endpoint_draws(rows, rng):
    prepared = prepare_endpoints(rows)
    for _ in range(DRAWS):
        windows = draw_endpoints(prepared, rng)
        yield score(windows)[0], [window.site.start for window in windows]


def evaluate(bodies, masks, sites, pools, shuffle_seed, endpoint_seed):
    windows = window_menu(bodies, sites)
    counts, witnesses = score(windows, keep_witnesses=True)
    rows = rows_of_candidates(bodies, (window.site for window in windows), pools)
    score_eye = maximum(counts)
    shuffle = list(shuffle_draws(bodies, masks, sites, Random(shuffle_seed)))
    endpoint = list(endpoint_draws(rows, Random(endpoint_seed)))
    tails = {}
    for label, packets in (("shuffle", shuffle), ("endpoint", endpoint)):
        scores = [maximum(null_counts) for null_counts, _ in packets]
        ties = scores.count(score_eye)
        exceed = sum(value > score_eye for value in scores)
        tails[label] = {"ties": ties, "exceed": exceed, "p": (1 + ties + exceed) / (DRAWS + 1)}
    witness_edges = sorted({(left.panel, right.panel) for _, left, right in witnesses})
    movable_edges = movable_graph(rows)
    return {
        "counts": counts, "witnesses": witnesses, "witness_edges": witness_edges,
        "disjoint_witnesses": disjoint(witness_edges), "movable_edges": movable_edges,
        "disjoint_movable": disjoint(movable_edges), "tails": tails, "shuffle": shuffle,
        "endpoint": endpoint, "rows": rows,
        "signal_bar": disjoint(witness_edges) and disjoint(movable_edges)
        and all(tail["p"] <= .05 for tail in tails.values()),
    }


def patterned(width, values):
    a, b, c, d, *tail = values
    return (a, b, a, c, b, d, *tail[:width - 6]), (a, b, c, a, d, b, *tail[:width - 6])


def controls():
    rng = Random(CONTROL_SEED)
    rows = tuple(PhysicalRow(panel, pair, 16 * pair - 1, 16 * (pair + 1) - 1)
                 for panel in range(2) for pair in range(4))
    masks = (frozenset(range(31)) | frozenset(range(47, 63)),) * 2
    sites, pools = geometry(rows, masks)
    assert len(sites) == 6 and all(site.start == 31 and site.pair == 2 for site in sites)
    assert all(pools[site] == tuple(range(31, 48 - site.width)) for site in sites)
    # A masked row start may leave valid interior cells, but never registers a substitute.
    clipped, _ = geometry(rows, tuple(mask | {31} for mask in masks))
    assert not clipped
    results = []
    for case in range(16):
        width = WIDTHS[case % 3]
        names = rng.sample(range(3, 83), 2 * (width - 2))
        left, right = patterned(width, names[:width - 2])
        _, renamed = patterned(width, names[width - 2:])
        same_partition = tuple({names[0]: names[1], names[1]: names[0]}.get(x, x) for x in left)
        variants = (left, right, renamed, same_partition)
        nominated = tuple(site for site in sites if site.width == width)
        output = []
        for unit, expected in zip(variants, ((0, 0), (1, 1), (0, 1), (1, 0))):
            background = (0, 1, 2) * 21
            bodies = tuple(background[:31] + prefix + background[31 + width:]
                           for prefix in (left, unit))
            assert all(map(no_doubles, bodies))
            counts, _ = score(window_menu(bodies, nominated))
            assert counts[WIDTHS.index(width)] == (2, 1, *expected)
            output.append({"orders": (left, unit), "counts": counts[WIDTHS.index(width)]})
        results.append({"case": case + 1, "width": width, "variants": output})
    return results


def write_receipt(filename, receipt):
    (OUT / filename).write_text(json.dumps(receipt, separators=(",", ":")) + "\n", encoding="utf-8")


def main():
    began = perf_counter()
    synthetic = controls()
    bodies, rows = read_csv_layout()
    masks = atlas_masks()
    sites, pools = geometry(rows, masks)
    result = evaluate(bodies, masks, sites, pools, SHUFFLE_SEED, ENDPOINT_SEED)
    row_menus = result.pop("rows")
    result.update({
        "input_sha256": {path: hashlib.sha256((ROOT / path).read_bytes()).hexdigest() for path in INPUTS},
        "order": ORDER, "widths": WIDTHS, "rows": rows, "masked_counts": tuple(map(len, masks)),
        "geometric_sites": [(site, pools[site]) for site in sites],
        "repeat_endpoints": [(row, [(width, tuple(pool)) for width, pool in menus])
                             for row, menus in row_menus],
        "seeds": [SHUFFLE_SEED, ENDPOINT_SEED, CONTROL_SEED],
        "controls": synthetic, "elapsed_seconds": perf_counter() - began,
    })
    write_receipt("primary.json", result)
    display = ["counts", "witness_edges", "movable_edges", "tails", "signal_bar", "elapsed_seconds"]
    print(json.dumps({key: result[key] for key in display}))


if __name__ == "__main__":
    main()
