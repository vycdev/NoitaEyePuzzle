"""Extend the physical Eye triangle traversals using archived row widths."""

from itertools import chain, groupby, pairwise
from random import Random

from ro2114_geometry import LAYOUT, MENU as LEGACY_MENU, NAMES, make_orders, read, triangulate


ADDED = {
    "bottom_first": "Visit row pairs bottom to top and each pair left to right.",
    "odd_first": "Visit 1-based odd row pairs, then even ones, left to right within each pair.",
}
MENU = LEGACY_MENU | ADDED


def row_pair(triangle):
    return triangle[0][0] // 2


def chunks(body):
    return [list(group) for _, group in groupby(body, row_pair)]


def triangle_id(triangle):
    return tuple(map(tuple, triangle))


def order_proof(orders, frames, widths):
    covered = {}
    for name in MENU:
        total = 0
        for body, frame, shape in zip(orders, frames, widths, strict=True):
            triangles = body[name]
            assert sorted(map(triangle_id, triangles)) == sorted(map(triangle_id, body["canonical"]))
            used = [tuple(cell) for triangle in [frame, *triangles] for cell in triangle]
            expected = [(r, c) for r, width in enumerate(shape) for c in range(width)]
            assert sorted(used) == expected
            total += len(triangles)
        covered[name] = total
    distinct = {tuple(tuple(map(triangle_id, body[name])) for body in orders) for name in MENU}
    assert len(distinct) == len(MENU)
    assert set(covered.values()) == {1027}
    return covered


def geometry():
    layout = read(LAYOUT)["messages"]
    orders, frames, widths = [], [], []
    for name in NAMES:
        spec = layout[name]
        shape = spec["row_widths"]
        # The historical reader's triangle ownership depends only on the row widths.
        frame, body = make_orders(triangulate([[0] * width for width in shape]))
        canonical = chunks(body["canonical"])
        body["bottom_first"] = list(chain.from_iterable(reversed(canonical)))
        body["odd_first"] = list(chain.from_iterable(canonical[::2] + canonical[1::2]))
        assert len(body["canonical"]) == spec["body_glyphs"]
        orders.append(body)
        frames.append(frame["coordinates"])
        widths.append(shape)
    return orders, frames, widths, order_proof(orders, frames, widths)


def seam_witnesses(orders, windows):
    inverse = {name: [{triangle_id(triangle): k for k, triangle in enumerate(body[name])}
                      for body in orders] for name in ADDED}
    broken = {name: [] for name in ADDED}
    for window in windows:
        i, s, j, t, width = window
        for name in ADDED:
            for b, start in ((i, s), (j, t)):
                span = orders[b]["canonical"][start:start + width]
                if len({row_pair(triangle) for triangle in span}) <= 1:
                    continue
                positions = [inverse[name][b][triangle_id(triangle)] for triangle in span]
                if any(y != x + 1 for x, y in pairwise(positions)):
                    broken[name].append(list(window))
                    break
    assert all(broken.values())
    return broken


def mixed_directions(orders, rng: Random):
    packets, directions = [], []
    for body in orders:
        by_pair = chunks(body["canonical"])
        flags = [rng.randrange(2) for _ in by_pair]
        mixed = list(chain.from_iterable(pair[::-1] if flag else pair
                                        for flag, pair in zip(flags, by_pair, strict=True)))
        packets.append(body | {"off_menu": mixed})
        directions.append(flags)
    if any(all(body["off_menu"] == body[name] for body in packets) for name in MENU):
        return None, directions
    return packets, directions
