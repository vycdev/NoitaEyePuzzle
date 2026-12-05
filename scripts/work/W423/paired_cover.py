"""Check all legal elementary triangle covers of the fixed Chinese row pairs."""

import json
from functools import lru_cache
from itertools import product
from time import perf_counter

from follow_up import triangles_in_coordinate_order
from sources import OUTPUT, column


THREE = 0b111


def elementary_tiles(occupancy, width):
    return [THREE << start for start in range(width - 2)
            if (THREE << start) & occupancy == (THREE << start)]


def count_cover(occupancy, tiles):
    @lru_cache(maxsize=None)
    def count(uncovered):
        if not uncovered:
            return 1
        leftmost = uncovered & -uncovered
        return sum(count(uncovered ^ tile) for tile in tiles
                   if tile & leftmost and tile & uncovered == tile)

    return count(occupancy)


def count_subsets(occupancy, tiles):
    counts = {0: 1}
    for tile in tiles:
        for used, ways in tuple(counts.items()):
            if not (used & tile):
                counts[used | tile] = counts.get(used | tile, 0) + ways
    return counts.get(occupancy, 0)


def forced_leftmost(occupancy, width):
    runs = []
    length = 0
    for half_col in range(width):
        if occupancy & (1 << half_col):
            length += 1
        elif length:
            runs.append(length)
            length = 0
    if length:
        runs.append(length)
    return int(all(length % 3 == 0 for length in runs))


def all_small_controls():
    counts = {0: 0, 1: 0}
    for occupancy in range(1 << 12):
        tiles = elementary_tiles(occupancy, 12)
        expected = forced_leftmost(occupancy, 12)
        assert count_cover(occupancy, tiles) == count_subsets(occupancy, tiles) == expected
        counts[expected] += 1
    return counts


def positions(upper, lower):
    return {2 * col + parity: digit for parity, row in enumerate((upper, lower))
            for col, digit in enumerate(row)}


def cover_paired_rows(chinese):
    panels = {}
    for name, rows in chinese.items():
        counts = []
        for upper, lower in zip(rows[::2], rows[1::2]):
            cells = positions(upper, lower)
            width = max(cells) + 1
            occupancy = sum(1 << col for col in cells)
            tiles = elementary_tiles(occupancy, width)
            covers = count_cover(occupancy, tiles)
            assert covers == forced_leftmost(occupancy, width)
            counts.append({"pupils": len(cells), "elementary_triangles": len(tiles), "covers": covers})
        panels[name] = counts
    return panels


def base5(value):
    return (value // 25, value // 5 % 5, value % 5)


def in_pair_choices(upper, lower, three_groups):
    cells = positions(upper, lower)
    starts = [tile.bit_length() - 3 for tile in elementary_tiles(sum(1 << c for c in cells),
                                                                max(cells) + 1)]
    footprints = {start: set(range(start, start + 3)) for start in starts}
    multisets = {start: sorted(cells[c] for c in footprint) for start, footprint in footprints.items()}
    # A vertex permutation can emit the requested order exactly when its
    # multiset matches. Then test disjoint triples rooted at the left edge.
    candidate_starts = [[start for start in starts if multisets[start] == sorted(group)]
                        for group in three_groups]
    root = [start for start in candidate_starts[0] if start == 0]
    witnesses = []
    for first, second, third in product(root, *candidate_starts[1:]):
        if len(footprints[first] | footprints[second] | footprints[third]) == 9:
            witnesses.append((first, second, third))
    return {"elementary_triangles": len(starts), "candidate_half_column_starts": candidate_starts,
            "disjoint_witness_count": len(witnesses), "disjoint_witnesses": witnesses}


def main():
    started = perf_counter()
    controls = all_small_controls()
    chinese, example = column()
    covers = cover_paired_rows(chinese)
    rows = chinese["east5"]
    printed = [base5(digits) for digits in example]
    canonical = [digits for _, _, digits in triangles_in_coordinate_order(rows)[:3]]
    positive = in_pair_choices(*rows[:2], canonical)
    assert (0, 3, 6) in positive["disjoint_witnesses"]
    receipt = {"occupancy_controls": controls, "panels": covers,
               "printed_E5": in_pair_choices(*rows[:2], printed),
               "canonical_E5_control": positive, "seconds": perf_counter() - started}
    (OUTPUT / "paired_cover.json").write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({key: value for key, value in receipt.items() if key != "panels"}, indent=2))


if __name__ == "__main__":
    main()
