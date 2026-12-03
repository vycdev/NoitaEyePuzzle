#!/usr/bin/env python3
"""Screen fixed atlas slices for a shared glyph involution under reflection."""

import gzip
import hashlib
import json
import random
import sys
import time
from collections import Counter
from itertools import combinations
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts/work/W059"))
from scan import BODY_NAMES, bijection, load_bodies, no_double, parse_atlas, pattern

ATLAS = "notes/EYE_PASSAGE_CONTEXT_ATLAS_20261029.md"
CSV = "data/derived/trigrams.csv"
JSON = "data/derived/messages.json"
RESULTS = ROOT / "results/work/W147"
GENERATED = ROOT / "generated/work_W147"
MODES = ("half", "whole")
SEED = 147224017
DRAWS = 1999
NULL_CAP = 10 * DRAWS


def load_inputs():
    payloads = {name: (ROOT / name).read_bytes() for name in (ATLAS, CSV, JSON)}
    atlas = parse_atlas(payloads[ATLAS].decode())
    bodies = load_bodies(payloads[CSV].decode())
    messages = json.loads(payloads[JSON])["messages"]
    json_bodies = tuple(tuple(entry["values"][1:]) for entry in
                        sorted(messages.values(), key=lambda entry: entry["engine_id"]))
    assert bodies == json_bodies
    hashes = {name: hashlib.sha256(data).hexdigest() for name, data in payloads.items()}
    return atlas, bodies, hashes


def overlaps(left, right):
    return (left.body == right.body
            and max(left.start, right.start)
            < min(left.start + left.width, right.start + right.width))


def geometry(atlas, bodies):
    single_cores = [(ident, left, right, True) for ident, left, right in atlas]
    cross_menu = [(f"{i}/{j}", left, right, False)
                  for (i, left, _), (j, right, _) in combinations(atlas, 2)
                  if left.body != right.body and not overlaps(left, right)]
    assert len(cross_menu) >= 8
    pairs = single_cores + cross_menu[:8]
    items = []
    for ident, left, right, coupled in pairs:
        windows = left.extract(bodies), right.extract(bodies)
        assert all(len(values) == end.width for values, end in zip(windows, (left, right)))
        forward = None
        if coupled:
            forward, inverse = bijection(*windows)
            assert tuple(inverse[b] for b in windows[1]) == windows[0]
        items.append((ident, left, right, windows, forward))
    return items, len(cross_menu)


def atlas_overlap(atlas):
    endpoints = [(ident, side, end) for ident, a, b in atlas
                 for side, end in (("L", a), ("R", b))]
    intersections = []
    for (i, side_i, a), (j, side_j, b) in combinations(endpoints, 2):
        if overlaps(a, b):
            start = max(a.start, b.start)
            stop = min(a.start + a.width, b.start + b.width)
            intersections.append([i + side_i, j + side_j, BODY_NAMES[a.body], start, stop, a == b])
    return {
        "occurrences": len(endpoints),
        "unique_intervals": len({end for _, _, end in endpoints}),
        "union_cells_by_body": {
            body: len({pos for _, _, end in endpoints if end.body == number
                       for pos in range(end.start, end.start + end.width)})
            for number, body in enumerate(BODY_NAMES)
        },
        "intersections": intersections,
    }


def repeat_types(values):
    return sum(count >= 2 for count in Counter(values).values())


def alignment(values, mode):
    if mode == "half":
        half = len(values) // 2
        return values[:half], values[-half:][::-1]
    assert mode == "whole"
    return values, values[::-1]


def arrows_for(sequences):
    """Find a consistent matching on literal labels, allowing fixed points."""
    mate = {}
    for left, right in sequences:
        for a, b in zip(left, right):
            for label, partner in ((a, b), (b, a)):
                previous = mate.setdefault(label, partner)
                if previous != partner:
                    return None, [label, previous, partner]
    return mate, None


def swaps(mate):
    return sorted((a, b) for a, b in mate.items() if a < b)


def summarize(windows, mode, detail=False):
    aligned = [alignment(window, mode) for window in windows]
    repeat_counts = [[repeat_types(a), repeat_types(b)] for a, b in aligned]
    rich = all(min(counts) >= 2 for counts in repeat_counts)
    if not rich and not detail:
        return False
    joint, conflict = arrows_for(aligned)
    pair_swaps = swaps(joint) if joint is not None else []
    score = rich and len(pair_swaps) >= 2
    if not detail:
        return score

    legs = []
    for window, (left, right), counts in zip(windows, aligned, repeat_counts):
        mate, obstruction = arrows_for([(left, right)])
        partition = pattern(left) == pattern(right)
        assert mate is None or partition
        assert mode != "whole" or partition == (mate is not None)
        legs.append({
            "width": len(window),
            "multiplicities": sorted(Counter(window).values(), reverse=True),
            "repeat_types": counts,
            "physical_half_repeat_types": [repeat_types(half) for half in alignment(window, "half")],
            "partition_equal": partition,
            "involution": mate is not None,
            "swaps": swaps(mate) if mate is not None else [],
            "arrow_conflict": obstruction,
        })
    return {
        "legs": legs,
        "repeat_eligible": rich,
        "strict_half_repeat_eligible": all(min(leg["physical_half_repeat_types"]) >= 2
                                          for leg in legs),
        "joint_compatible": joint is not None,
        "joint_arrows": sorted(joint.items()) if joint is not None else [],
        "joint_conflict": conflict,
        "swaps": pair_swaps,
        "score": int(score),
    }


def permute_no_doubles(values, rng):
    candidate = list(values)
    for attempts in range(1, NULL_CAP + 1):
        rng.shuffle(candidate)
        if no_double(candidate):
            return tuple(candidate), attempts
    raise RuntimeError("no-double rejection sampler reached its cap")


def draw_pair(windows, forward, rng):
    left, first_count = permute_no_doubles(windows[0], rng)
    if forward is not None:
        return (left, tuple(forward[a] for a in left)), (first_count, 0)
    right, second_count = permute_no_doubles(windows[1], rng)
    return (left, right), (first_count, second_count)


def holm(p_values):
    adjusted = [0.0] * len(p_values)
    last = 0.0
    for rank, (index, p_value) in enumerate(sorted(enumerate(p_values), key=lambda x: x[1])):
        last = min(1.0, max(last, (len(p_values) - rank) * p_value))
        adjusted[index] = last
    return adjusted


def common_witness_pairs(rows):
    witnesses = []
    for a, b in combinations(rows, 2):
        if (a["mode"] != b["mode"] or a["body_pair"] == b["body_pair"]
                or not (a["score"] and b["score"])
                or max(a["p_holm"], b["p_holm"]) > 0.05):
            continue
        aligned = [tuple(zip(*row["joint_arrows"])) for row in (a, b)]
        mate, obstruction = arrows_for(aligned)
        if obstruction is None:
            witnesses.append([a["comparison"], b["comparison"], a["mode"], swaps(mate)])
    return witnesses


def main():
    start = time.monotonic()
    atlas, bodies, hashes = load_inputs()
    items, cross_count = geometry(atlas, bodies)
    draw_bank = bytearray()
    rows = []
    proposals = []
    for index, (ident, left, right, windows, forward) in enumerate(items):
        observed = {mode: summarize(windows, mode, detail=True) for mode in MODES}
        rng = random.Random(SEED * 100 + index + 1)
        hits = Counter()
        attempts = [0, 0]
        for _ in range(DRAWS):
            drawn, costs = draw_pair(windows, forward, rng)
            for leg, values in enumerate(drawn):
                attempts[leg] += costs[leg]
                draw_bank.extend(values)
            for mode in MODES:
                hits[mode] += summarize(drawn, mode)
        proposals.append([ident, attempts])
        for mode, details in observed.items():
            excess = hits[mode] if details["score"] else DRAWS
            rows.append({
                "comparison": ident, "mode": mode, "coupled": forward is not None,
                "endpoints": [end.label() for end in (left, right)],
                "body_pair": sorted((BODY_NAMES[left.body], BODY_NAMES[right.body])),
                "null_hits": hits[mode], "exceedances": excess, "p": (excess + 1) / (DRAWS + 1),
                **details,
            })
    for row, adjusted in zip(rows, holm([row["p"] for row in rows])):
        row["p_holm"] = adjusted
    (GENERATED / "primary_draws.bin.gz").write_bytes(gzip.compress(draw_bank, mtime=0))
    result = {
        "input_sha256": hashes,
        "body_lengths": dict(zip(BODY_NAMES, map(len, bodies))),
        "atlas_overlap": atlas_overlap(atlas),
        "cross_atlas_candidates": cross_count,
        "draws_per_comparison": DRAWS,
        "seed": SEED,
        "proposals_by_comparison": proposals,
        "draw_bank_sha256": hashlib.sha256(draw_bank).hexdigest(),
        "draw_bank_bytes_uncompressed": len(draw_bank),
        "rows": rows,
        "shared_significant_witness_pairs": common_witness_pairs(rows),
        "seconds": time.monotonic() - start,
    }
    (RESULTS / "screen.json").write_text(json.dumps(result, indent=2) + "\n")
    for mode in MODES:
        group = [row for row in rows if row["mode"] == mode]
        print(mode, {key: sum(row[key] for row in group)
                     for key in ("repeat_eligible", "joint_compatible", "score", "null_hits")})
    print(f"{len(rows)} rows; {result['seconds']:.3f}s")


if __name__ == "__main__":
    main()
