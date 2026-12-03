"""Exact common-singleton, two-block feasibility for partial bijections."""

from itertools import product


def zero_candidates(order, packet):
    bad = {endpoint for arrow in packet for x, y in arrow if x != y
           for endpoint in (x, y)}
    return tuple(z for z in range(order) if z not in bad)


def validate_packet(order, packet):
    assert order % 2 == 1
    for arrow in packet:
        assert len({x for x, _ in arrow}) == len(arrow)
        assert len({y for _, y in arrow}) == len(arrow)
        assert all(0 <= x < order and 0 <= y < order for x, y in arrow)


def modes(packet):
    return product((0, 1), repeat=len(packet))


def check_witness(order, packet, zero, mode, side):
    assert len(mode) == len(packet)
    assert len(side) == order // 2 and zero not in side
    assert all(0 <= label < order for label in side)
    for arrow, bit in zip(packet, mode):
        for x, y in arrow:
            assert (x == zero) == (y == zero)
            if x != zero:
                assert ((x in side) != (y in side)) == bool(bit)


def graph(order, packet):
    adjacency = [[] for _ in range(order)]
    for index, arrow in enumerate(packet):
        for x, y in arrow:
            adjacency[x].append((y, index))
            if x != y:
                adjacency[y].append((x, index))
    return adjacency


def components(adjacency, zero, mode):
    """Return both color classes for each component, or None on a contradiction."""
    colors = {zero: 0}
    classes = []
    for root in range(len(adjacency)):
        if root in colors:
            continue
        colors[root] = 0
        parts = ([], [])
        stack = [root]
        while stack:
            x = stack.pop()
            parts[colors[x]].append(x)
            for y, index in adjacency[x]:
                required = colors[x] ^ mode[index]
                if y in colors:
                    if colors[y] != required:
                        return None
                else:
                    colors[y] = required
                    stack.append(y)
        classes.append(parts)
    return classes


def balance(classes, half, want_witness):
    counts = [1] + [0] * half
    parents = []
    for parts in classes:
        following = [0] * (half + 1)
        predecessor = {}
        for orientation, part in enumerate(parts):
            size = len(part)
            for total in range(size, half + 1):
                old_total = total - size
                if counts[old_total]:
                    following[total] += counts[old_total]
                    if want_witness:
                        predecessor[total] = (old_total, orientation)
        counts = following
        parents.append(predecessor)
    side = None
    if counts[half] and want_witness:
        side = set()
        total = half
        for parts, predecessor in zip(reversed(classes), reversed(parents)):
            total, orientation = predecessor[total]
            side.update(parts[orientation])
        assert total == 0
    return counts[half], side


def solve(order, packet, want_witness=False):
    validate_packet(order, packet)
    adjacency = graph(order, packet)
    zero_set = set(zero_candidates(order, packet))
    cells = {}
    witnesses = {}
    for zero in range(order):
        for mode in modes(packet):
            key = zero, mode
            if zero not in zero_set:
                cells[key] = "singleton", 0
                continue
            classes = components(adjacency, zero, mode)
            if classes is None:
                cells[key] = "parity", 0
                continue
            count, side = balance(classes, order // 2, want_witness)
            cells[key] = ("pass" if count else "balance"), count
            if side is not None:
                check_witness(order, packet, zero, mode, side)
                witnesses[key] = sorted(side)
    return cells, witnesses
