"""Position-based, pairwise checks independent of the grouped score."""

from itertools import combinations

import corpus
from work.W056.replay import EYE_INTERVALS, physical_bodies


def physical_starts(lengths, intervals=EYE_INTERVALS):
    return tuple(
        tuple(start for start in range(length - 2)
              if all(start + 2 < low or start >= high for low, high in blocked))
        for length, blocked in zip(lengths, intervals)
    )


def literal_windows(bodies, starts):
    windows = []
    for body, positions in zip(bodies, starts):
        windows.append([
            (pos, body[pos:pos + 3], (1 << body[pos]) | (1 << body[pos + 1]) | (1 << body[pos + 2]))
            for pos in positions
            if body[pos] != body[pos + 1] and body[pos] != body[pos + 2]
            and body[pos + 1] != body[pos + 2]
        ])
    return windows


def pairwise_matches(windows):
    found = {}
    for left, right in combinations(range(len(windows)), 2):
        for pos, order, support in windows[left]:
            for other_pos, other_order, other_support in windows[right]:
                if support == other_support and order != other_order:
                    found.setdefault((tuple(sorted(order)), left, right), []).append((pos, other_pos))
    return found


def physical_audit(bodies, starts, matches):
    rebuilt = physical_bodies()
    assert rebuilt == bodies
    replay_starts = physical_starts(tuple(map(len, rebuilt)))
    assert starts == replay_starts
    windows = literal_windows(rebuilt, replay_starts)
    assert pairwise_matches(windows) == matches
    messages = corpus.load()
    coordinates = []
    for (labels, left, right), occurrences in sorted(matches.items()):
        for first, second in occurrences:
            legs = []
            for panel, start in ((left, first), (right, second)):
                raw_rows = messages[corpus.NAMES[panel]]["trigrams"][start + 1:start + 4]
                assert tuple(row["value"] for row in raw_rows) == rebuilt[panel][start:start + 3]
                legs.append([
                    {"raw_index": row["index"], "physical_eyes": row["coordinates"]}
                    for row in raw_rows
                ])
            coordinates.append({"labels": labels, "panels": (left, right),
                                "body_starts": (first, second), "legs": legs})
    return tuple(map(len, windows)), coordinates
