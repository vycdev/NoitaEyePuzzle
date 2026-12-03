"""Follow-up D exact histogram capacity for stable split-companion roles."""

from collections import Counter
from itertools import combinations
from random import Random
from time import perf_counter

from exposure import PACKETS
from plants import BODY_WORDS, DECOY_SEED, PLANTS, SEED, decoy_packet, generate_packet, verse_words
from replay import load_physical
from screen import LENGTHS, ORDER, atlas_masks, geometry, read_eye_bodies, save, utc

ROLE_COUNTS = (5, 3, 2)
CONTROL_SEED = 14220266000
CONTROL_COUNT = 256
SOURCE_BLOCKS = 10
BLOCK_WORDS = 256


def table(bodies):
    labels = sorted(set().union(*map(set, bodies)))
    counts = tuple(Counter(body) for body in bodies)
    return tuple(tuple(hist[k] for k in labels) for hist in counts)


def capacity_by_threshold(matrix, r):
    """Keep maximal accepted total per set of glyphs still above all thresholds."""
    all_glyphs = range(len(matrix[0]))
    states = {(1 << len(all_glyphs)) - 1: 0}
    peak = 1
    for row in matrix:
        thresholds = []
        for k in range(max(row) + 1):
            eligible = sum(1 << i for i in all_glyphs if row[i] >= k)
            if bin(eligible).count("1") < r:
                break
            thresholds.append(eligible)
        new = {}
        for acceptable, subtotal in states.items():
            for k, eligible in enumerate(thresholds):
                common = acceptable & eligible
                if bin(common).count("1") < r:
                    break
                new[common] = max(new.get(common, 0), subtotal + k)
        states = new
        peak = max(peak, len(states))
    return max(states.values(), default=0), peak


def component_min(a, b):
    return tuple(map(min, zip(a, b)))


def capacity_by_minima(matrix, r):
    """Independently build minima of r full count profiles without reusing a role."""
    n = len(matrix)
    profiles = tuple(zip(*matrix))
    pools = [set() for _ in range(r + 1)]
    pools[0].add((max(map(max, matrix)),) * n)
    peak = 1
    for col in profiles:
        for k in range(r, 0, -1):
            pools[k].update(component_min(allowed, col) for allowed in pools[k - 1])
        peak = max(peak, sum(map(len, pools)))
    return max(map(sum, pools[r]), default=0), peak


def capacity_by_enumeration(matrix, r):
    def total(columns):
        return sum(min(row[i] for i in columns) for row in matrix)
    return max(map(total, combinations(range(len(matrix[0])), r)), default=0)


def finite_controls():
    rng = Random(CONTROL_SEED)
    by_r = Counter()
    for _ in range(CONTROL_COUNT):
        panels, symbols = rng.randrange(1, 8), rng.randrange(5, 11)
        matrix = tuple(tuple(rng.randrange(7) for _ in range(symbols)) for _ in range(panels))
        for r in ROLE_COUNTS:
            result = capacity_by_threshold(matrix, r)[0]
            assert result == capacity_by_minima(matrix, r)[0] == capacity_by_enumeration(matrix, r)
            by_r[r] += 1
    return by_r


def eye_bound(bodies):
    lengths = list(map(len, bodies))
    counts = table(bodies)
    result = {}
    for r in ROLE_COUNTS:
        maximum, threshold_states = capacity_by_threshold(counts, r)
        exact, minima_states = capacity_by_minima(counts, r)
        assert maximum == exact
        caps = [sorted(row, reverse=True)[r - 1] for row in counts]
        assert maximum <= sum(caps)
        aggregate = sorted(map(sum, zip(*counts)), reverse=True)[r - 1]
        assert maximum <= aggregate
        complete = min(14 * maximum, sum(min(n, 14 * cap) for n, cap in zip(lengths, caps)))
        with_edges = min(14 * maximum + 26 * len(lengths),
                         sum(min(n, 14 * cap + 26) for n, cap in zip(lengths, caps)))
        result[r] = {"maximum_complete_words": maximum, "separate_body_count_bounds": caps,
                     "aggregate_count_bound": aggregate, "complete_cell_bound": complete,
                     "cell_bound_allowing_boundary_words": with_edges,
                     "threshold_peak_states": threshold_states, "minima_peak_states": minima_states}
    return result


def verify_fixture_capacity(words):
    masks = atlas_masks()
    windows = geometry(masks)
    random = Random(SEED)
    decoy_random = Random(DECOY_SEED)
    results = []
    for packet_id in range(PLANTS):
        planted, records, marker, _ = generate_packet(words, packet_id, windows, random)
        decoys, _ = decoy_packet(planted, records, marker, masks, decoy_random)
        count = sum(map(len, records))
        counts = table(tuple(p[24:] for p in planted))
        assert counts == table(tuple(p[24:] for p in decoys))
        bound = capacity_by_threshold(counts, 5)[0]
        assert bound == capacity_by_minima(counts, 5)[0] and count <= bound
        assert all(min(Counter(panel[24:])[k] for k in (*marker[0], *marker[1])) == len(layout)
                   for panel, layout in zip(planted, records))
        results.append({"truth": count, "capacity": bound})
    return results


def source_density(words):
    offset = (PLANTS + PACKETS) * len(LENGTHS) * BODY_WORDS
    results = []
    for j in range(SOURCE_BLOCKS):
        start = offset + j * BLOCK_WORDS
        block = words[start:start + BLOCK_WORDS]
        assert len(block) == BLOCK_WORDS
        eligible = [w for w in block if 4 <= len(w) <= 9]
        encoded = sum(map(len, block)) + 5 * len(eligible)
        covered = sum(len(w) + 5 for w in eligible)
        results.append({"start_word": start, "total_words": len(block), "transformed_words": len(eligible),
                        "all_cells": encoded, "transformed_cells": covered})
    return results


def main():
    timer = perf_counter()
    started = utc()
    controls = finite_controls()
    words = verse_words()
    fixtures = verify_fixture_capacity(words)
    densities = source_density(words)
    eye = read_eye_bodies()
    physical, _ = load_physical()
    assert eye == physical
    suffixes = tuple(x[24:] for x in eye)
    bounds = eye_bound(suffixes)
    save("density.json", {
        "started_utc": started, "finished_utc": utc(),
        "elapsed_seconds": perf_counter() - timer, "order": ORDER,
        "controlled_tiny_tables": controls, "tiny_control_seed": CONTROL_SEED,
        "plant_worlds": fixtures, "source_blocks": densities,
        "eye_suffix_lengths": list(map(len, suffixes)), "histogram_bounds": bounds,
    })


if __name__ == "__main__":
    main()
