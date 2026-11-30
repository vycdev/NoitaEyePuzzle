"""Read or fill Noita Eye triangles without changing their physical boundaries."""

import csv
from itertools import chain

from rl1824_layout import CSV, DERIVED, NAMES, RAW, ROOT, read, triangulate, unpack_grid


LENGTHS = (98, 102, 117, 101, 136, 123, 118, 119, 113)
LAYOUT = "results/rowlayout_1824_20261126/LAYOUT.json"
MENU = {
    "canonical": "Row pairs top to bottom, triangles left to right.",
    "pair_reverse": "Row pairs top to bottom, triangles right to left within each pair.",
    "snake": "Reverse the triangle direction on odd-indexed row pairs, counting from zero.",
    "orientation_first": "Per row pair, visit top-heavy triangles first, then bottom-heavy; both left to right.",
    "column_first": "Across all pairs in a body, visit triangle centroids left to right, then top to bottom.",
}
OMITTED = {
    "reset_body_permutation": (
        "A presentation permutation retaining body identities leaves the detector input unchanged. "
        "Reassigning identities can change its earlier-body opening cutoff."
    ),
    "whole_body_reverse": (
        "Reversing both sides preserves each maximal alignment, width, repeat richness, and "
        "literal count with reflected masks. The detector's recomputed prefix mask breaks "
        "this symmetry, so an apparent preference could come from which end was masked."
    ),
    "whole_row_pair_permutation": (
        "A common reorder preserves every matched span wholly inside one pair on each side, "
        "away from new endpoints and masks. Cross-seam windows can change, so this is not "
        "an exact equivalence. Omitted to keep the menu focused on within-pair direction "
        "and row-versus-column scan."
    ),
}


def make_orders(groups):
    frame = groups[0][0]
    by_pair = [groups[0][1:], *groups[1:]]
    canonical = list(chain.from_iterable(by_pair))
    orders = {
        "canonical": canonical,
        "pair_reverse": list(chain.from_iterable(g[::-1] for g in by_pair)),
        "snake": list(chain.from_iterable(g[::-1] if p % 2 else g for p, g in enumerate(by_pair))),
        "orientation_first": list(chain.from_iterable(
            sorted(g, key=lambda triangle: triangle["type"] != "up") for g in by_pair
        )),
        "column_first": sorted(canonical, key=lambda triangle: (
            sum(col for _, col in triangle["coordinates"]), triangle["coordinates"][0][0] // 2
        )),
    }
    assert tuple(orders) == tuple(MENU)

    def triangle_id(triangle):
        return tuple(map(tuple, triangle["coordinates"]))

    expected = sorted(map(triangle_id, canonical))
    for order in orders.values():
        assert sorted(map(triangle_id, order)) == expected
        assert triangle_id(frame) not in set(map(triangle_id, order))
    assert len({tuple(map(triangle_id, order)) for order in orders.values()}) == len(MENU)
    return frame, {name: [triangle["coordinates"] for triangle in order]
                   for name, order in orders.items()}


def rebuild():
    raw, canonical = read(RAW)["messages"], read(DERIVED)["messages"]
    sizes = read(LAYOUT)["messages"]
    assert tuple(raw) == tuple(canonical) == NAMES
    physical, frames, orders, csv_expected = [], [], [], []
    for name in NAMES:
        rows = unpack_grid(raw[name])
        assert list(map(len, rows)) == sizes[name]["row_widths"] and rows == canonical[name]["rows"]
        groups = triangulate(rows)
        frame, order = make_orders(groups)
        rebuilt = []
        for pair, group in enumerate(groups):
            for triangle in group:
                index = len(rebuilt)
                rebuilt.append(dict(index=index, row_pair=pair, **triangle))
                csv_expected.append(dict(
                    message=name, index=str(index), row_pair=str(pair), type=triangle["type"],
                    digits_base5="".join(map(str, triangle["digits"])), value=str(triangle["value"]),
                ))
        assert rebuilt == canonical[name]["trigrams"]
        assert [triangle["value"] for triangle in rebuilt] == canonical[name]["values"]
        assert len(order["canonical"]) == sizes[name]["body_glyphs"]
        physical.append(rows)
        frames.append(frame["coordinates"])
        orders.append(order)
    with (ROOT / CSV).open(newline="") as stream:
        assert list(csv.DictReader(stream)) == csv_expected
    canonical_bodies = read_order(physical, orders, "canonical")
    assert tuple(map(len, canonical_bodies)) == LENGTHS
    assert [canonical[name]["values"][1:] for name in NAMES] == canonical_bodies
    return physical, frames, orders


def read_order(physical, orders, name):
    return [[25 * sheet[a][x] + 5 * sheet[b][y] + sheet[c][z]
             for ((a, x), (b, y), (c, z)) in order[name]]
            for sheet, order in zip(physical, orders, strict=True)]


def fill_order(bodies, widths, frames, orders, name):
    physical = []
    for body, shape, frame, order in zip(bodies, widths, frames, orders, strict=True):
        sheet = [[None] * width for width in shape]
        for value, triangle in zip([0, *body], [frame, *order[name]], strict=True):
            for (row, col), digit in zip(triangle, (value // 25, value // 5 % 5, value % 5), strict=True):
                assert sheet[row][col] is None
                sheet[row][col] = digit
        assert all(digit in range(5) for row in sheet for digit in row)
        physical.append(sheet)
    return physical
