"""Replay W056 by comparing literal slices between pairs of panels."""

from itertools import combinations

import corpus


# Independently merged from the passage table, including the opening.
EYE_INTERVALS = (
    ((0, 24), (52, 77)),              # E1
    ((0, 24), (28, 56), (59, 86)),    # W1
    ((0, 24), (33, 61), (64, 96)),    # E2
    ((0, 24),),                      # W2
    ((0, 24), (62, 90)),              # E3
    ((0, 24),),                      # W3
    ((0, 24), (56, 107)),             # E4
    ((0, 24), (33, 66), (67, 110)),   # W4
    ((0, 24), (32, 100)),             # E5
)


def physical_bodies():
    messages = corpus.load()
    bodies = []
    for name in corpus.NAMES:
        message = messages[name]
        trigrams = corpus.triangles(message["rows"])
        assert trigrams == message["trigrams"], name
        values = tuple(glyph["value"] for glyph in trigrams)
        assert values == tuple(message["values"]), name
        bodies.append(values[1:])
    return tuple(bodies)


def direct_scan(bodies, intervals):
    results = {}
    for width in (2, 3):
        windows = []
        for body, blocked in zip(bodies, intervals):
            eligible = []
            for start in range(len(body) - width + 1):
                if any(start < high and start + width > low for low, high in blocked):
                    continue
                unit = body[start:start + width]
                labels = set(unit)
                if len(labels) == width:
                    eligible.append((start, unit, labels))
            windows.append(eligible)

        matches = {}
        for left, right in combinations(range(len(bodies)), 2):
            for a, first, left_labels in windows[left]:
                for b, second, right_labels in windows[right]:
                    if first != second and left_labels == right_labels:
                        key = (tuple(sorted(left_labels)), left, right)
                        matches.setdefault(key, []).append((a, b))
        results[width] = matches
    return results
