#!/usr/bin/env python3
"""Certify which fixed-comparison reference supports admit qualifying hits."""

import json
import time
from collections import Counter, defaultdict
from itertools import product

from replay import check_edges, edges, local_view, reference_score
from screen import MODES, RESULTS, geometry, load_inputs, no_double

PLACEMENT_CAP = 20_000


def paired_colors(color):
    a, b, c, d = color
    return b, a, d, c


def rotate(items, shift):
    return items[shift:] + items[:shift]


def component_rows(weights, forward):
    next_label = {a: b for a, b in (forward or {}).items() if a in weights and b in weights}
    previous = {b: a for a, b in next_label.items()}
    unseen = set(weights)
    roots = sorted(unseen - previous.keys())
    paths = []
    cycles = []
    for root in roots:
        path = []
        current = root
        while current in unseen:
            path.append(current)
            unseen.remove(current)
            current = next_label.get(current)
        paths.append(tuple(path))
    while unseen:
        root = min(unseen)
        cycle = []
        current = root
        while current in unseen:
            cycle.append(current)
            unseen.remove(current)
            current = next_label[current]
        assert current == root
        cycles.append(tuple(cycle))
    return [(False, path) for path in paths] + [(True, cycle) for cycle in cycles]


def component_key(is_cycle, colors):
    if is_cycle:
        colors = min(rotate(colors, shift) for shift in range(len(colors)))
    return is_cycle, colors


def max_involution(weights, forward, fixed, split=False):
    """Find a glyph involution that moves as many labels of each color as possible."""
    reflected = {a: paired_colors(color) if split else color for a, color in weights.items()}
    mate = {a: a for a in weights}
    groups = defaultdict(list)
    for is_cycle, labels in component_rows(weights, forward):
        if fixed.intersection(labels):
            if any(reflected[a] != weights[a] for a in labels):
                return None
            continue
        key = component_key(is_cycle, tuple(weights[a] for a in labels))
        groups[key].append(labels)

    def exchange(a, b):
        offsets = range(len(b)) if key[0] else (0,)
        target = tuple(reflected[label] for label in a)
        shift = next(shift for shift in offsets
                     if tuple(weights[label] for label in rotate(b, shift)) == target)
        for u, v in zip(a, rotate(b, shift)):
            mate[u], mate[v] = v, u

    while groups:
        key, components = groups.popitem()
        cycle, colors = key
        mirror_colors = tuple(paired_colors(color) if split else color for color in colors)
        reciprocal_key = component_key(cycle, mirror_colors)
        if reciprocal_key != key:
            other = groups.pop(reciprocal_key, [])
            if len(other) != len(components):
                return None
            for a, b in zip(components, other):
                exchange(a, b)
            continue

        for a, b in zip(components[::2], components[1::2]):
            exchange(a, b)
        if len(components) % 2:
            labels = components[-1]
            half = len(labels) // 2
            if cycle and len(labels) % 2 == 0 and all(
                reflected[a] == weights[b] for a, b in zip(labels, rotate(labels, half))
            ):
                mate.update(zip(labels, rotate(labels, half)))
            elif any(reflected[a] != weights[a] for a in labels):
                return None
    assert all(mate[mate[a]] == a and reflected[a] == weights[b] for a, b in mate.items())
    return mate


def arrangements(columns, center):
    """Place reflected column pairs from the center out, with no adjacent doubles."""
    counts = Counter(columns)
    pairs = sorted(counts, key=lambda pair: (-counts[pair], pair))
    remaining = [counts[pair] for pair in pairs]
    seen = set()
    chosen = []

    def place(previous):
        if len(chosen) == len(columns):
            return True
        state = tuple(remaining), previous
        if state in seen:
            return False
        if len(seen) == PLACEMENT_CAP:
            raise TimeoutError("mirror placement cap")
        seen.add(state)
        for index, (a, b) in enumerate(pairs):
            if not remaining[index]:
                continue
            if previous is None and a == b:
                continue
            if previous is not None and (a == previous[0] or b == previous[1]):
                continue
            remaining[index] -= 1
            chosen.append((a, b))
            if place((a, b)):
                return True
            remaining[index] += 1
            chosen.pop()
        return False

    previous = (center, center) if center is not None else None
    if not place(previous):
        return None
    return tuple(a for a, _ in reversed(chosen)) + (center,) * (center is not None) + tuple(
        b for _, b in chosen
    )


def columns_for(histogram, mate, forced_first=None):
    if forced_first is not None:
        return [(a, mate[a]) for a, count in sorted(forced_first.items()) for _ in range(count)]
    columns = []
    for a, count in sorted(histogram.items()):
        b = mate[a]
        if a == b:
            columns.extend([(a, a)] * (count // 2))
        elif a < b:
            flipped = 2 if count >= 4 else 0
            columns.extend([(a, b)] * (count - flipped))
            columns.extend([(b, a)] * flipped)
    return columns


def repeat_max(columns):
    return tuple(sum(n >= 2 for n in Counter(part).values()) for part in zip(*columns))


def center_choices(histograms, widths, forward, fixed_centers):
    if fixed_centers is not None:
        return [fixed_centers]
    left = sorted(histograms[0]) if widths[0] % 2 else [None]
    if forward is not None:
        return [(a, forward[a] if a is not None else None) for a in left]
    right = sorted(histograms[1]) if widths[1] % 2 else [None]
    return list(product(left, right))


def evaluate_centers(histograms, centers, forward, mode, repeat_floor, swap_floor, margins):
    remaining = [counts.copy() for counts in histograms]
    for center, counts in zip(centers, remaining):
        if center is not None:
            counts[center] -= 1
            if counts[center] == 0:
                del counts[center]
    labels = set().union(*remaining)
    if margins is None:
        weights = {a: (remaining[0][a], remaining[1][a]) for a in labels}
    else:
        weights = {a: tuple(counts[a] for part in margins for counts in part) for a in labels}
    active_forward = {a: forward[a] for a in remaining[0]} if forward is not None else None
    if active_forward is not None:
        assert set(active_forward.values()) == set(remaining[1])
    fixed = {a for a in centers if a is not None} if mode == "whole" else set()
    mate = max_involution(weights, active_forward, fixed, split=margins is not None)
    if mate is None:
        return "color_mismatch", None
    if any(n % 2 for histogram in remaining for a, n in histogram.items() if mate[a] == a):
        return "odd_fixed_multiplicity", None
    if sum(a < b for a, b in mate.items()) < swap_floor:
        return "too_few_swaps", None
    columns = [columns_for(counts, mate, None if margins is None else margins[i][0])
               for i, counts in enumerate(remaining)]
    assert all(Counter(a for column in part for a in column) == counts
               for part, counts in zip(columns, remaining))
    if mode == "half" and any(min(repeat_max(part), default=0) < repeat_floor for part in columns):
        return "too_few_half_repeats", None
    if any(center is None and all(a == b for a, b in part)
           for center, part in zip(centers, columns)):
        return "forced_central_double", None

    try:
        left = arrangements(columns[0], centers[0])
        right = (tuple(forward[a] for a in left) if left is not None else None) if forward else (
            arrangements(columns[1], centers[1])
        )
    except TimeoutError:
        return "placement_unknown", None
    if left is None or right is None:
        # This exact order check covers the chosen maximal matching and orientation.
        return "placement_unknown", None
    windows = left, right
    assert [Counter(window) for window in windows] == histograms
    assert all(no_double(window) for window in windows)
    views = [local_view(window, mode) for window in windows]
    assert all(tuple(mate.get(a, a) for a in first) == last for first, last in views)
    assert len(check_edges(edges(views))) >= swap_floor
    assert all(sum(n >= 2 for n in Counter(part).values()) >= repeat_floor
               for view in views for part in view)
    if margins is not None:
        assert [tuple(Counter(part) for part in local_view(window, "half"))
                for window in windows] == margins
    return "witness", windows


def opportunity(histograms, forward, mode, repeat_floor=2, swap_floor=2,
                margins=None, fixed_centers=None):
    widths = [sum(counts.values()) for counts in histograms]
    choices = center_choices(histograms, widths, forward, fixed_centers)
    early = None
    if mode == "whole" and any(sum(n >= 2 for n in counts.values()) < repeat_floor
                               for counts in histograms):
        early = "too_few_whole_repeats"
    if mode == "half":
        if any(width - len(counts) < 2 * repeat_floor for width, counts in zip(widths, histograms)):
            early = "too_few_total_repeats"
        if margins is not None and any(
            sum(n >= 2 for n in counts.values()) < repeat_floor for leg in margins for counts in leg
        ):
            early = "fixed_halves_too_few_repeats"
    if early is not None:
        return {"status": "impossible", "centers": len(choices), "reasons": {early: len(choices)}}
    reasons = Counter()
    witness = None
    for centers in choices:
        outcome, windows = evaluate_centers(histograms, centers, forward, mode,
                                            repeat_floor, swap_floor, margins)
        reasons[outcome] += 1
        if witness is None and windows is not None:
            witness = {"windows": windows, "centers": centers}
    status = "impossible"
    if witness is not None:
        status = "possible"
        assert repeat_floor != 2 or swap_floor != 2 or reference_score(witness["windows"], mode)[1]
    elif reasons["placement_unknown"]:
        status = "unknown"
    assert sum(reasons.values()) == len(choices)
    return {"status": status, "centers": len(choices), "reasons": dict(reasons), "witness": witness}


def main():
    start = time.monotonic()
    atlas, bodies, _ = load_inputs()
    items, _ = geometry(atlas, bodies)
    rows = []
    totals = Counter()
    for ident, _, _, windows, forward in items:
        histograms = [Counter(window) for window in windows]
        margins = [tuple(Counter(part) for part in local_view(window, "half")) for window in windows]
        fixed_centers = tuple(window[len(window) // 2] if len(window) % 2 else None for window in windows)
        for mode in MODES:
            primary = opportunity(histograms, forward, mode)
            split = opportunity(histograms, forward, mode, margins=margins, fixed_centers=fixed_centers)
            rows.append({"comparison": ident, "mode": mode, "primary_support": primary,
                         "half_margin_support": split})
            totals[f"primary_{mode}_{primary['status']}"] += 1
            totals[f"half_margin_{mode}_{split['status']}"] += 1
    output = {"rows": rows, "totals": dict(totals), "seconds": time.monotonic() - start}
    (RESULTS / "opportunity.json").write_text(json.dumps(output, indent=2) + "\n")
    print(output["totals"])


if __name__ == "__main__":
    main()
