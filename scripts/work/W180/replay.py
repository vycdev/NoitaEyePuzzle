"""Independent physical and modular arc-start checks for W180."""

import json
from functools import lru_cache


def physical_bodies(payload, names):
    messages = json.loads(payload)["messages"]
    physical = []
    for name in names:
        message = messages[name]
        output = []
        rows = message["rows"]
        assert len(rows) % 2 == 0
        for row in range(0, len(rows), 2):
            upper, lower = rows[row:row + 2]
            used = set()
            for column in range(0, max(len(upper), len(lower)), 3):
                # Each tuple is (row with respect to the pair, column).
                upward = ((0, column), (0, column + 1), (1, column))
                downward = ((1, column + 2), (1, column + 1), (0, column + 2))
                for triangle in (upward, downward):
                    pair = (upper, lower)
                    present = [(r, c) for r, c in triangle if c < len(pair[r])]
                    if not present:
                        continue
                    assert len(present) == 3 and not used.intersection(present)
                    used.update(present)
                    digits = "".join(str(pair[r][c]) for r, c in present)
                    output.append(int(digits, 5))
            assert len(used) == len(upper) + len(lower)
        assert output == message["values"]
        physical.append(output)
    return physical


def all_starts(values, width, modulus):
    return [start for start in range(modulus)
            if all((value - start) % modulus < width for value in values)]


@lru_cache(maxsize=83)
def arc_masks(width):
    """For each F83 label, represent the allowed arc starts as bits."""
    return tuple(sum(1 << ((value - offset) % 83) for offset in range(width))
                 for value in range(83))


def contains(values, masks):
    possible = (1 << 83) - 1
    for value in values:
        possible &= masks[value]
        if not possible:
            return False
    return True


def verify_setting(groups, scale, expected):
    scaled = [tuple((value * scale) % 83 for value in group) for group in groups]
    cap = arc_masks(30)
    upper = arc_masks(expected)
    lower = arc_masks(expected - 1)
    first, lower_witness = -1, False
    for phase, values in enumerate(scaled):
        assert contains(values, upper)
        if not lower_witness:
            lower_witness = not contains(values, lower)
        if first < 0 and not contains(values, cap):
            first = phase
            assert all_starts(values, 30, 83) == []
    assert lower_witness and (first >= 0) == (expected > 30)
    return first


def verify_grid(bodies, periods, local, pooled):
    first_local, first_pooled = [], []
    for period, local_grid, pooled_grid in zip(periods, local, pooled):
        bucket_sets = [[set() for _ in range(period)] for _ in bodies]
        pooled_sets = [set() for _ in range(period)]
        for body, groups in zip(bodies, bucket_sets):
            for position, value in enumerate(body):
                phase = position % period
                groups[phase].add(value)
                pooled_sets[phase].add(value)
        first_local.append([
            [verify_setting(groups, scale, expected) for groups, expected in zip(bucket_sets, widths)]
            for scale, widths in enumerate(local_grid, 1)
        ])
        first_pooled.append([
            verify_setting(pooled_sets, scale, expected)
            for scale, expected in enumerate(pooled_grid, 1)
        ])
    return {"first_local_reject_by_period_scale_body": first_local,
            "first_pooled_reject_by_period_scale": first_pooled}
