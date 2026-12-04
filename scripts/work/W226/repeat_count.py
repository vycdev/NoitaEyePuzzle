"""Replay the two-pair obstruction using only the two A cells of ASANGU."""

from collections import Counter
from itertools import combinations
import json
import time

from protocol import CLASSES, COORDINATES, FLANK, GREETING, NAMES, OUT, depths, utc
from run import input_and_walk


FORKS = COORDINATES["published"]


def parent_counts(uses, pair_depths, inherited):
    a_offsets = tuple(i for i, letter in enumerate(GREETING) if letter == "A")
    locations = [set() for _ in NAMES]
    for (a, _), d in uses:
        for offset in a_offsets:
            p = d - FLANK + offset
            threshold = p + 1 if inherited else d
            for body in range(len(NAMES)):
                if body == a or pair_depths[tuple(sorted((a, body)))] >= threshold:
                    locations[body].add(p)
    return tuple(map(len, locations))


def replay(uses, packet, inherited):
    marks = set()
    for (anchor, _), fork in uses:
        required = (fork - 6, fork - 4)
        for p in required:
            prefix_end = p + 1 if inherited else fork
            prefix = packet[anchor][:prefix_end]
            for i, row in enumerate(packet):
                if row[:prefix_end] == prefix:
                    marks.add((i, p))
    count = Counter(body for body, _ in marks)
    return tuple(count[i] for i in range(len(packet)))


def deficits(profile, inventory):
    result = []
    for glyph in range(CLASSES):
        gap = sum(max(0, n - row[glyph]) for n, row in zip(profile, inventory))
        result.append(gap)
    assert min(result) == min(
        sum(n - min(n, row[glyph]) for n, row in zip(profile, inventory))
        for glyph in range(CLASSES)
    )
    return {
        "profile": dict(zip(NAMES, profile)), "labels_meeting_counts": result.count(0),
        "minimum_deficit": min(result), "labels_at_minimum": result.count(min(result)),
    }


def main():
    started, elapsed = utc(), time.monotonic()
    packet, *_ = input_and_walk()
    pair_depths = depths(packet)
    relevant = [(pair, d) for pair, d in pair_depths.items() if d in FORKS]
    inventory = tuple(map(Counter, packet))
    summary = {}
    for left, right in combinations(relevant, 2):
        if set(left[0]).intersection(right[0]):
            continue
        key = "+".join(map(str, sorted((left[1], right[1]))))
        uses = (left, right)
        row = {}
        for mode, inherited in (("parent", False), ("all_shared_cells", True)):
            profile = parent_counts(uses, pair_depths, inherited)
            assert profile == replay(uses, packet, inherited)
            row[mode] = deficits(profile, inventory)
        aggregate = summary.setdefault(key, {**row, "disjoint_pairings": 0})
        assert all(aggregate[mode] == values for mode, values in row.items())
        aggregate["disjoint_pairings"] += 1
    result = {
        "start": started, "end": utc(), "seconds": time.monotonic() - elapsed,
        "summary": summary,
    }
    (OUT / "repeat_count.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result))


if __name__ == "__main__":
    main()
