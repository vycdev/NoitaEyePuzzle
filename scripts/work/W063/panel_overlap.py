"""Reproduce the overlap in the selected transport windows in plants and nulls."""

import json
import random
import time
from collections import defaultdict, deque

import blocks
import replay
from localize import ORDER, RECEIPTS, largest_component
from run import PASSAGES, assess, summarize, w005


NULL_SEED = 20261203963
PLANT_SEED = 20261204063


def positions():
    return tuple(tuple(((source, start + t), (target, dest + t)) for t in range(length))
                 for _, source, start, target, dest, length in replay.WINDOWS)


def triangles(windows):
    p8, p10, p14, _ = map(dict, windows)
    triple = tuple((start, mid, p10[start]) for start, mid in p8.items()
                   if mid in p14 and start in p10 and p10[start] == p14[mid])
    assert len(triple) == 14
    return triple


def positions_to_symbols(windows, rows):
    placed = {}
    for window, row in zip(windows, rows):
        assert len(window) == len(row)
        for (src, dst), (x, y) in zip(window, row):
            assert placed.setdefault(src, x) == x
            assert placed.setdefault(dst, y) == y
    return placed


def unique_packet(rows):
    return tuple(tuple(dict.fromkeys(row)) for row in rows)


def panels_of_windows(windows):
    names = []
    for window in windows:
        src, dst = window[0]
        names.append((src[0], dst[0]))
    return tuple(names)


def panel_strata(packet, panel_pairs):
    supports = defaultdict(list)
    for arrow, (src, dst) in zip(packet, panel_pairs):
        supports[src].append({x for x, _ in arrow})
        supports[dst].append({y for _, y in arrow})
    strata = {}
    for panel, support in supports.items():
        classes = defaultdict(list)
        for label in range(ORDER):
            classes[tuple(label in used for used in support)].append(label)
        strata[panel] = tuple(classes.values())
    return strata


def equality_patterns(placed):
    palette = defaultdict(dict)
    pattern = []
    for (panel, t), label in sorted(placed.items()):
        chart = palette[panel]
        pattern.append((panel, t, chart.setdefault(label, len(chart))))
    return tuple(pattern)


def prescribe_product(rng, index, motion, keys, images):
    moves = [rng.randrange(len(images)) for _ in range(2 + (index + motion) % 4)]
    product = tuple(range(ORDER))
    for move in moves:
        product = tuple(images[move][x] for x in product)
    return product, [keys[move] for move in moves]


def place_plant(windows, maps, rng):
    adjacency = defaultdict(list)
    for window, image in zip(windows, maps):
        inverse = [0] * ORDER
        for x, y in enumerate(image):
            inverse[y] = x
        for src, dst in window:
            adjacency[src].append((dst, image))
            adjacency[dst].append((src, inverse))
    placed = {}
    components = 0
    for start in sorted(adjacency):
        if start in placed:
            continue
        components += 1
        placed[start] = rng.randrange(ORDER)
        open_nodes = deque([start])
        while open_nodes:
            here = open_nodes.popleft()
            for dest, action in adjacency[here]:
                required = action[placed[here]]
                if dest in placed:
                    assert placed[dest] == required
                else:
                    placed[dest] = required
                    open_nodes.append(dest)
    return placed, components


def plants(windows, overlaps, keys, images):
    rng = random.Random(PLANT_SEED)
    receipts = []
    for index in range(8):
        w8, w14, w17 = [prescribe_product(rng, index, i, keys, images) for i in range(3)]
        maps = w8[0], tuple(w14[0][x] for x in w8[0]), w14[0], w17[0]
        rename = rng.sample(range(ORDER), ORDER)
        inverse = {x: rank for rank, x in enumerate(rename)}
        renamed = tuple(tuple(rename[image[inverse[x]]] for x in range(ORDER)) for image in maps)
        zero = rename[0]
        side = {rename[x] for x in w005.SQUARES}
        mode = tuple(int(image[1] not in w005.SQUARES) for image in maps)
        placed, components = place_plant(windows, renamed, rng)
        rows = tuple(tuple((placed[src], placed[dst]) for src, dst in window) for window in windows)
        assert all(renamed[2][renamed[0][placed[src]]] == renamed[1][placed[src]] == placed[dst]
                   for src, _, dst in overlaps)
        blocks.check_witness(ORDER, rows, zero, mode, side)
        packet = unique_packet(rows)
        decision = assess(ORDER, packet, rows, want_witness=True)
        assert decision[0][zero, mode][0] == "pass"
        receipts.append({
            "zero": zero, "mode": mode, "side": sorted(side), "components": components,
            "factors": [w8[1], w14[1], w17[1]], "rows": rows,
            "distinct_pair_counts": list(map(len, packet)),
        })
    return receipts


def audit_triangle(rows, overlaps, windows):
    placed = positions_to_symbols(windows, rows)
    p8, p10, p14, _ = map(dict, unique_packet(rows))
    for src, mid, dst in overlaps:
        x, y, z = (placed[pos] for pos in (src, mid, dst))
        assert p8[x] == y and p14[y] == z and p10[x] == z
    return placed


def nulls(windows, overlaps, rows, subsets):
    packet = unique_packet(rows)
    panel_pairs = panels_of_windows(windows)
    strata = panel_strata(packet, panel_pairs)
    original_supports = [(set(dict(arrow)), set(dict(arrow).values())) for arrow in packet]
    original_pattern = equality_patterns(audit_triangle(rows, overlaps, windows))
    rng = random.Random(NULL_SEED)
    records = []
    for _ in range(1023):
        charts = {
            panel: {x: y for group in groups for x, y in zip(group, rng.sample(group, len(group)))}
            for panel, groups in strata.items()
        }
        mapped = tuple(tuple((charts[src][x], charts[dst][y]) for x, y in row)
                       for (src, dst), row in zip(panel_pairs, rows))
        candidate = unique_packet(mapped)
        assert [(set(dict(arrow)), set(dict(arrow).values())) for arrow in candidate] == original_supports
        assert equality_patterns(audit_triangle(mapped, overlaps, windows)) == original_pattern
        datum = []
        for subset in subsets:
            restricted = tuple(candidate[i] for i in subset)
            decision = summarize(ORDER, assess(ORDER, restricted), compact=True)
            datum.extend([decision["compatibility"], largest_component(ORDER, restricted)])
        records.append(datum)
    return {
        "records": records,
        "subsets": [[PASSAGES[i] for i in subset] for subset in subsets],
        "compatible_packets": [sum(row[2 * i] for row in records) for i in range(len(subsets))],
        "columns_per_subset": ["compatible", "largest_component"],
        "stratum_sizes": {panel: list(map(len, groups)) for panel, groups in strata.items()},
    }


def main():
    began = time.perf_counter()
    primary = json.loads((RECEIPTS / "block_invariant.json").read_text())
    local = json.loads((RECEIPTS / "localize.json").read_text())
    _, rows, _ = replay.extract(primary["input"]["chart_in_rank_order"])
    windows = positions()
    overlaps = triangles(windows)
    eye = audit_triangle(rows, overlaps, windows)
    keys, images, _ = w005.census()
    positives = plants(windows, overlaps, keys, images)
    subsets = [tuple(range(len(PASSAGES)))]
    subsets.extend(tuple(PASSAGES.index(p) for p in row["passages"])
                   for row in local["subsets"] if row["minimal_incompatible"])
    null_outputs = nulls(windows, overlaps, rows, subsets)
    output = {"overlap": overlaps, "eye_overlap_distinct_inputs": len({eye[src] for src, _, _ in overlaps}),
              "plants": positives, "nulls": null_outputs, "seeds": [PLANT_SEED, NULL_SEED],
              "seconds": time.perf_counter() - began}
    (RECEIPTS / "panel_overlap.json").write_text(json.dumps(output, indent=2) + "\n")
    print(json.dumps({key: output[key] for key in ("eye_overlap_distinct_inputs", "seconds")}))
    print(json.dumps({key: null_outputs[key] for key in ("subsets", "compatible_packets")}))


if __name__ == "__main__":
    main()
