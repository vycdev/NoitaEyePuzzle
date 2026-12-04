"""Certify block-order and fixed-cell repair bounds without deriving text."""

import hashlib
import itertools
import json
import sys
import time
from collections import Counter
from functools import lru_cache
from pathlib import Path

from edges import padded_blocks, paired_plan, vectors
from seriated import NOTE, QUOTES, ROOT, anchor, file_hash, layout, read_eye_bodies


def block_profiles(blocks):
    counts = [Counter(block) for block in blocks]
    symbols = set().union(*counts)
    return Counter(tuple(c[k] for c in counts) for k in symbols)


def profiles_by_masks(blocks):
    cursor = 0
    symbol_masks = {}
    window_masks = []
    for block in blocks:
        start = cursor
        for symbol in block:
            symbol_masks[symbol] = symbol_masks.get(symbol, 0) | (1 << cursor)
            cursor += 1
        window_masks.append(((1 << cursor) - 1) ^ ((1 << start) - 1))
    return Counter(tuple(bin(positions & window).count("1") for window in window_masks)
                   for positions in symbol_masks.values())


def verify_block_profiles():
    source_packets = list(itertools.product(range(2), repeat=8))
    grouped = {s: [s[i:i + 2] for i in range(0, 8, 2)] for s in source_packets}
    profiles = {s: block_profiles(g) for s, g in grouped.items()}
    assert all(profiles[s] == profiles_by_masks(g) for s, g in grouped.items())
    signatures = {s: tuple(s.index(k) for k in s) for s in source_packets}
    reordered_signatures = {}
    for s, blocks in grouped.items():
        reordered = [tuple(itertools.chain.from_iterable(order)) for order in
                     itertools.product(*(set(itertools.permutations(block)) for block in blocks))]
        reordered_signatures[s] = {signatures[x] for x in reordered}
    checks = 0
    for src, glyph in itertools.product(source_packets, repeat=2):
        assert (profiles[src] == profiles[glyph]) == (
            signatures[src] in reordered_signatures[glyph]
        )
        checks += 1
    return checks


def max_retained(pairs, glyphs):
    """Solve independent components of the weighted pair-to-glyph incidence."""
    weight = Counter(zip(pairs, glyphs))
    remaining = set(weight)
    value = 0
    while remaining:
        first_pair, first_glyph = next(iter(remaining))
        pair_side, glyph_side = {first_pair}, {first_glyph}
        component = set()
        frontier = {(first_pair, first_glyph)}
        while frontier:
            component.update(frontier)
            remaining.difference_update(frontier)
            pair_side.update(a for a, _ in frontier)
            glyph_side.update(b for _, b in frontier)
            frontier = {(a, b) for a, b in remaining if a in pair_side or b in glyph_side}

        # Size the bit mask by the smaller side of the connected component.
        if len(pair_side) >= len(glyph_side):
            left, right = sorted(pair_side), sorted(glyph_side)
            matrix = [[weight[a, b] for b in right] for a in left]
        else:
            left, right = sorted(glyph_side), sorted(pair_side)
            matrix = [[weight[a, b] for a in right] for b in left]
        options = [[(1 << j, w) for j, w in enumerate(row) if w] for row in matrix]

        @lru_cache(maxsize=None)
        def finish(i, used):
            if i == len(options):
                return 0
            best = finish(i + 1, used)
            for bit, w in options[i]:
                if bit & used == 0:
                    best = max(best, w + finish(i + 1, used | bit))
            return best

        value += finish(0, 0)
    return value


def minimum_cover(pairs, glyphs):
    """Branch on an observed equality conflict and remove one endpoint."""
    neighbors = [0] * len(pairs)
    for i, j in itertools.combinations(range(len(pairs)), 2):
        if (pairs[i] == pairs[j]) != (glyphs[i] == glyphs[j]):
            neighbors[i] |= 1 << j
            neighbors[j] |= 1 << i
    all_conflicted = sum(1 << i for i, mask in enumerate(neighbors) if mask)

    @lru_cache(maxsize=None)
    def cover(mask):
        for u, adj in enumerate(neighbors):
            if (mask & (1 << u)) and (adj & mask):
                edge = adj & mask
                v_bit = edge & -edge
                return 1 + min(cover(mask ^ (1 << u)), cover(mask ^ v_bit))
        return 0

    return cover(all_conflicted)


def direct_minimum(pairs, glyphs):
    for size in range(len(pairs), -1, -1):
        for cols in itertools.combinations(range(len(pairs)), size):
            kept = {(pairs[i], glyphs[i]) for i in cols}
            if len({a for a, _ in kept}) == len(kept) == len({b for _, b in kept}):
                return len(pairs) - size
    raise AssertionError("an empty chart is always consistent")


def verify_repair():
    checks = 0
    for alphabet, limit in ((range(2), 6), (range(3), 4)):
        for length in range(limit + 1):
            for p, g in itertools.product(itertools.product(alphabet, repeat=length), repeat=2):
                removed = len(p) - max_retained(p, g)
                assert removed == minimum_cover(p, g) == direct_minimum(p, g)
                checks += 1
    return checks


def chunk(sequence, sizes):
    start = 0
    result = []
    for size in sizes:
        result.append(sequence[start:start + size])
        start += size
    assert start == len(sequence)
    return result


def fixed_setting(arm, w, bodies, physical, omission=None):
    if arm == "required_x":
        blocks = [padded_blocks(q, w, offset)
                  for q, offset in zip(QUOTES, (0, omission))]
        assert all(prep and prep[0] for prep in blocks)
        assert blocks[1][1] == len(QUOTES[1])
        plans = [paired_plan(q, prep[0], False) for q, prep in zip(QUOTES, blocks)]
    else:
        plans = [layout(q, w, False, i == 1, ragged=(arm == "short"))
                 for i, q in enumerate(QUOTES)]
    tracts = [anchor(plan, body, i == 1) for i, (plan, body) in enumerate(zip(plans, bodies))]
    for tract, ledger in zip(tracts, physical):
        assert all(c.glyph == ledger[c.body_index]["value"] for c in tract)

    def minimum_for(cells):
        p, g = [c.pair for c in cells], [c.glyph for c in cells]
        removed = len(p) - max_retained(p, g)
        assert removed == minimum_cover(p, g)
        return removed

    block_sizes = []
    for i, seq in enumerate(tracts):
        full, edge = divmod(len(seq), w)
        sizes = [w] * full
        if edge:
            sizes = [edge] + sizes if i == 1 else sizes + [edge]
        block_sizes.append(sizes)
    by_tract = [chunk(t, sizes) for t, sizes in zip(tracts, block_sizes)]
    joint = list(itertools.chain.from_iterable(tracts))
    all_blocks = list(itertools.chain.from_iterable(by_tract))
    pair_rows = [[c.pair for c in b] for b in all_blocks]
    glyph_rows = [[c.glyph for c in b] for b in all_blocks]
    source = block_profiles(pair_rows)
    glyphs = block_profiles(glyph_rows)
    assert source == profiles_by_masks(pair_rows)
    assert glyphs == profiles_by_masks(glyph_rows)
    whole_tract_profile = (
        vectors(*[[c.pair for c in t] for t in tracts])
        == vectors(*[[c.glyph for c in t] for t in tracts])
    )
    assert source != glyphs or whole_tract_profile
    return {
        "width": w,
        "e1_omission": omission,
        "block_sizes": block_sizes,
        "body_windows": [[t[0].body_index, t[-1].body_index + 1] for t in tracts],
        "whole_tract_reordering_compatible": whole_tract_profile,
        "block_reordering_compatible": source == glyphs,
        "first_block_profile_mismatch": next((profile for profile in sorted(source.keys() | glyphs.keys())
                                              if source[profile] != glyphs[profile]), None),
        "minimum_joint_cell_deletions": minimum_for(joint),
        "minimum_local_cell_deletions": [minimum_for(tract) for tract in tracts],
    }


def main(started_utc):
    timer = time.perf_counter()
    histogram_checks = verify_block_profiles()
    repair_checks = verify_repair()
    bodies, physical = read_eye_bodies()
    results = {"complete": [], "short": [], "required_x": []}
    receipt = json.loads((ROOT / "results/work/W218/edges.json").read_text())
    for w in (1, *range(4, 11)):
        complete = fixed_setting("complete", w, bodies, physical)
        if w != 1:
            assert complete["whole_tract_reordering_compatible"] == (
                receipt["primary_histogram_check"][str(w)]["joint_reordering_compatible"]
            )
        results["complete"].append(complete)
        if w != 1:
            short = fixed_setting("short", w, bodies, physical)
            assert short["whole_tract_reordering_compatible"] == (
                receipt["eyes"]["short"][f"{w}-top"]["histograms"]["joint_reordering_compatible"]
            )
            results["short"].append(short)
    for name in receipt["eyes"]["required_x"]:
        width, order, trim = name.split("-")
        if order == "top":
            padded = fixed_setting("required_x", int(width), bodies, physical, int(trim[4:]))
            expected = receipt["eyes"]["required_x"][name]
            assert padded["body_windows"] == expected["body_windows"]
            assert padded["whole_tract_reordering_compatible"] == (
                expected["histograms"]["joint_reordering_compatible"]
            )
            results["required_x"].append(padded)
    protocol = NOTE.read_text(encoding="utf-8").split(
        "### Follow-up — Block-order and transcription-error certificates\n", 1
    )[1].split("\n### Certificate results\n", 1)[0]
    print(json.dumps({
        "started_utc": started_utc,
        "elapsed_seconds": time.perf_counter() - timer,
        "protocol_sha256": hashlib.sha256(protocol.encode("utf-8")).hexdigest(),
        "program_sha256": file_hash(Path(__file__)),
        "exhaustive_block_profile_checks": histogram_checks,
        "exhaustive_repair_checks": repair_checks,
        "preparations": results,
    }, separators=(",", ":"), sort_keys=True))


if __name__ == "__main__":
    main(sys.argv[1])
