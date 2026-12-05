"""Exact bounded-column erasure for adjacent stationary tiles."""

import argparse
import random
from collections import Counter, defaultdict
from itertools import combinations, product
from time import perf_counter

from one_change import brute_full, exact_rule, segments, substitute
from replay import physical_input
from screen import (
    ALPHABET, NULL_COUNT, PANELS, PREFIX, WIDTHS, dump, legal_draw, merge_components,
    no_doubles, planted_packet, read_eyes, shuffles,
)

MAX_DROPS = 2


def retained(tiles, removed):
    return tuple(tuple(value for i, value in enumerate(tile) if i not in removed) for tile in tiles)


def evidence(tiles, minimum_ties, minimum_held):
    a, b, c = tiles
    return (
        min(len(tile) - len(set(tile)) for tile in tiles) >= minimum_ties
        and len(set(a) & set(b)) >= minimum_held
    )


def conflicts(tiles):
    """Use source and target buckets to generate column conflict edges."""
    a, b, c = tiles
    from_source = defaultdict(list)
    from_target = defaultdict(list)
    graph = set()
    for i, (source, target) in enumerate(zip(a + b, b + c)):
        column = i % len(a)
        for expected, earlier in from_source[source]:
            if expected != target:
                graph.add((min(earlier, column), max(earlier, column)))
        for expected, earlier in from_target[target]:
            if expected != source:
                graph.add((min(earlier, column), max(earlier, column)))
        from_source[source].append((target, column))
        from_target[target].append((source, column))
    return sorted(graph)


def bounded_cover(tiles, minimum_ties=3, minimum_held=3):
    graph = conflicts(tiles)
    solutions = set()

    def extend(remaining, removed):
        if not remaining:
            if evidence(retained(tiles, removed), minimum_ties, minimum_held):
                solutions.add(tuple(sorted(removed)))
            return
        if len(removed) == MAX_DROPS:
            return
        x, y = remaining[0]
        for column in (x,) if x == y else (x, y):
            extend([edge for edge in remaining if column not in edge], removed | {column})

    extend(graph, set())
    least = min(map(len, solutions), default=None)
    return sorted(mask for mask in solutions if len(mask) == least)


def direct_masks(tiles, minimum_ties=3, minimum_held=3):
    """Enumerate all masks using explicit equality of all original arrow pairs."""
    a, b, c = tiles
    width = len(a)
    from_labels = a + b
    to_labels = b + c
    incidents = [0] * width
    mismatches = 0
    for i, j in combinations(range(2 * width), 2):
        if (from_labels[i] == from_labels[j]) != (to_labels[i] == to_labels[j]):
            bit = 1 << mismatches
            incidents[i % width] |= bit
            incidents[j % width] |= bit
            mismatches += 1
    all_pairs = (1 << mismatches) - 1
    for count in range(MAX_DROPS + 1):
        passing = []
        for mask in combinations(range(width), count):
            covered = 0
            for column in mask:
                covered |= incidents[column]
            if covered != all_pairs:
                continue
            kept = retained(tiles, mask)
            if brute_full(sum(kept, ()), width - count, minimum_ties, minimum_held) is not None:
                passing.append(mask)
        if passing:
            return passing
    return []


def local_masks(body):
    """For each origin, build occupancy bitsets for every inspected width."""
    rows = {}
    for start in range(PREFIX, len(body) - min(WIDTHS) + 1):
        bits = 0
        count = 0
        row = [(0, 0)]
        for label in body[start:start + max(WIDTHS)]:
            if not bits & (1 << label):
                count += 1
                bits |= 1 << label
            row.append((bits, count))
        rows[start] = row
    return rows


def scan(bodies, detail=False, audit=False):
    totals = Counter()
    witnesses = []
    for panel, body in zip(PANELS, bodies):
        cache = {} if audit else local_masks(body)
        eligible = []
        for width in WIDTHS:
            for start in range(PREFIX, len(body) - 3 * width + 1):
                totals["menu"] += 1
                end = start + 3 * width
                if audit:
                    tiles = segments(body[start:end], width)
                    if not evidence(tiles, 3, 3):
                        continue
                else:
                    a, b, c = (cache[start + j * width][width] for j in range(3))
                    if max(a[1], b[1], c[1]) > width - 3 or bin(a[0] & b[0]).count("1") < 3:
                        continue
                    tiles = segments(body[start:end], width)
                totals["shortlisted"] += 1
                masks = direct_masks(tiles) if audit else bounded_cover(tiles)
                if not masks:
                    continue
                least = len(masks[0])
                if least == 0:
                    totals["already_exact"] += 1
                    continue
                totals[f"minimum_{least}"] += 1
                totals["witnesses"] += len(masks)
                for mask in masks:
                    kept = retained(tiles, mask)
                    assert brute_full(sum(kept, ()), width - least, 3, 3) is not None
                row = {
                    "panel": panel, "start": start, "width": width,
                    "masks": [list(x) for x in masks], "pass": True,
                }
                eligible.append(row)
                if detail:
                    witnesses.append(row)
        count = len(merge_components(eligible))
        totals["components"] += count
        totals["panel_calls"] += count > 0
    return dict(totals), witnesses


def noise(body, sites, rng):
    altered = body
    for x in sites:
        altered = substitute(altered, x, rng.choice([glyph for glyph in ALPHABET if glyph != body[x]]))
    return altered


def controls():
    rows = []
    for index in range(24):
        rng = random.Random(36561000 + index)
        true, false, targets, _ = planted_packet(index)
        pair = [list(true), list(false)]
        registered = []
        for target in targets:
            p, start, width = (target[k] for k in ("panel", "start", "width"))
            end = start + 3 * width
            a, b = true[p], false[p]
            tiles = segments(a[start:end], width)
            requested = 1 + index % 2
            allowable = [
                mask for mask in combinations(range(width), requested)
                if evidence(retained(tiles, mask), 3, 3)
            ]
            if not allowable and requested == 2:
                allowable = [(i,) for i in range(width) if evidence(retained(tiles, (i,)), 3, 3)]
            if not allowable:
                registered.append({"panel": PANELS[p], "missing_legal_mask": True})
                continue
            chosen = rng.choice(allowable)

            def proposal():
                sites = [start + rng.randrange(3) * width + offset for offset in chosen]
                return sites, noise(a, sites, rng)

            sites, pair[0][p] = legal_draw(
                proposal,
                lambda item: no_doubles(item[1]) and not exact_rule(item[1][start:end], width, 3, 3),
            )
            pair[1][p] = legal_draw(lambda: noise(b, sites, rng), no_doubles)
            registered.append({
                "panel": PANELS[p], "start": start, "width": width,
                "requested": requested, "withheld": list(chosen), "sites": sites,
            })
        pos, neg = [scan(packet, detail=True) for packet in pair]
        for packet, expected in zip(pair, (pos, neg)):
            assert scan(packet, detail=True, audit=True) == expected
        for row in registered:
            if row.get("missing_legal_mask"):
                row["pass"] = False
                continue
            witnesses = next(
                hit["masks"] for hit in pos[1]
                if (hit["panel"], hit["start"], hit["width"]) ==
                (row["panel"], row["start"], row["width"])
            )
            row["pass"] = bool(witnesses)
            row["minimum_masks"] = witnesses
        rows.append({
            "index": index, "sites": registered, "positive": pos[0], "negative": neg[0],
            "true_call": all(row["pass"] for row in registered),
            "false_call": neg[0]["panel_calls"] >= 2,
        })
    return rows


def tiny_oracle():
    n = 0
    possible = Counter()
    for width in (3, 4):
        for cells in product(range(3), repeat=3 * width):
            if not no_doubles(cells):
                continue
            tiles = segments(cells, width)
            fast = bounded_cover(tiles, 1, 1)
            assert fast == direct_masks(tiles, 1, 1)
            n += 1
            if fast:
                possible[len(fast[0])] += 1
    return {"tapes": n, "minimum_masks": dict(possible)}


def main():
    before = perf_counter()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check-only", action="store_true")
    args = parser.parse_args()
    qualification = controls()
    tiny = tiny_oracle()
    if args.check_only:
        print("controls complete", sum(row["true_call"] for row in qualification), tiny)
        return
    control_seconds = perf_counter() - before
    eye = read_eyes()
    reconstructed, _ = physical_input()
    observed, rows = scan(eye, detail=True)
    assert (observed, rows) == scan(reconstructed, detail=True, audit=True)
    null_scores = []
    for i, packet in enumerate(shuffles(eye, seed=36562000)):
        measured, candidates = scan(packet)
        if i < 32:
            independent, _ = scan(packet, audit=True)
            assert measured == independent
        null_scores.append(measured)
    score = observed["components"]
    exceed = sum(row["components"] >= score for row in null_scores)
    result = {
        "controls": qualification,
        "true_calls": sum(row["true_call"] for row in qualification),
        "false_calls": sum(row["false_call"] for row in qualification),
        "tiny": tiny, "eye": observed, "eye_witnesses": rows,
        "null_draws": len(null_scores), "null_replay_count": 32,
        "null_summary": {
            field: dict(Counter(row.get(field, 0) for row in null_scores))
            for field in ("shortlisted", "minimum_1", "minimum_2", "components")
        },
        "inclusive_tail": (1 + exceed) / (NULL_COUNT + 1),
        "control_seconds": control_seconds, "seconds": perf_counter() - before,
    }
    dump("masked_columns.json", result)
    print(observed, result["true_calls"], result["false_calls"], result["inclusive_tail"])


if __name__ == "__main__":
    main()
