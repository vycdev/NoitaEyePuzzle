"""Independent W142 substring and physical-coordinate replay."""

from bisect import bisect_left
from collections import defaultdict
from functools import lru_cache

from screen import LENGTHS, TRAIN, WIDTHS
import corpus
from work.W056.replay import EYE_INTERVALS


def load_physical():
    messages = corpus.load()
    bodies = []
    coordinates = []
    for name in corpus.NAMES:
        entry = messages[name]
        shapes = corpus.triangles(entry["rows"])
        values = tuple(triangle["value"] for triangle in shapes)
        assert shapes == entry["trigrams"]
        assert values == tuple(entry["values"])
        bodies.append(values[1:])
        coordinates.append(tuple(triangle["coordinates"] for triangle in shapes[1:]))
    return tuple(bodies), tuple(coordinates)


def crosses(a, b, intervals):
    return any(a < high and b > low for low, high in intervals)


@lru_cache(maxsize=None)
def route(width, panel, endpoints_only=False):
    """Map starts to the candidate tail ranges using the independent atlas union."""
    n = LENGTHS[panel]
    intervals = EYE_INTERVALS[panel]
    bounds = {}
    for a in range(24, n - 1):
        possible = set()
        for b in range(a + 4, min(a + 13, n - width + 1)):
            if endpoints_only:
                disallowed = crosses(a, a + 2, intervals) or crosses(b, b + width, intervals)
            else:
                disallowed = crosses(a, b + width, intervals)
            if not disallowed:
                possible.add(b)
        if possible:
            bounds[a] = possible
    return bounds


def check_geometry(masks, windows, endpoints_only=False):
    for blocked, intervals in zip(masks, EYE_INTERVALS):
        assert blocked == {i for low, high in intervals for i in range(low, high)}
    for width in WIDTHS:
        for i, observed in enumerate(windows[width]):
            expected = {(a, b) for a, tails in route(width, i, endpoints_only).items()
                        for b in tails}
            assert len(observed) == len(expected) and set(observed) == expected


def substring_index(text, width):
    """Index literal strings; position lists include overlaps."""
    positions = defaultdict(list)
    for start in range(len(text) - width + 1):
        positions[text[start:start + width]].append(start)
    return positions


def literal_hits(text, head, tail, width, panel, endpoints_only):
    by_head = substring_index(text, 2)
    by_tail = substring_index(text, width)
    bounds = route(width, panel, endpoints_only)
    return tuple((start, end) for start in by_head.get(head, ())
                 for end in by_tail.get(tail, ()) if end in bounds.get(start, ()))


def independent_stats(panel_hits, width):
    earliest_end = {}
    latest_start = {}
    for a, b in panel_hits:
        d = b - a
        earliest_end[d] = min(earliest_end.get(d, b + width), b + width)
        latest_start[d] = max(latest_start.get(d, a), a)
    good = tuple(sorted(d for d in earliest_end if any(
        d != e and (earliest_end[d] <= latest_start[e] or earliest_end[e] <= latest_start[d])
        for e in earliest_end
    )))
    return good, len(earliest_end)


def independent_arm(texts, width, endpoints_only):
    counts = defaultdict(int)
    distances = defaultdict(set)
    for panel, text in enumerate(texts[:TRAIN]):
        heads = substring_index(text, 2)
        tails = substring_index(text, width)
        tail_at = {p: literal for literal, places in tails.items() for p in places}
        bounds = route(width, panel, endpoints_only)
        supported = set()
        for head, locations in heads.items():
            for a in locations:
                for b in bounds.get(a, ()):
                    key = (head, tail_at[b])
                    supported.add(key)
                    distances[key].add(b - a)
        for key in supported:
            counts[key] += 1
    top = max((count, len(distances[key])) for key, count in counts.items())
    head, tail = min(key for key in counts if (counts[key], len(distances[key])) == top)
    hits = tuple(literal_hits(text, head, tail, width, i, endpoints_only)
                 for i, text in enumerate(texts))
    parts = tuple(independent_stats(h, width) for h in hits[TRAIN:])
    score = (sum(bool(common) for common, _ in parts),
             sum(len(common) for common, _ in parts),
             sum(bool(n) for _, n in parts), sum(n for _, n in parts))
    return {"key": (tuple(map(ord, head)), tuple(map(ord, tail))),
            "training_menu": len(counts), "hits": hits,
            "score": score, "participating": tuple(partset for partset, _ in parts)}


def assert_replay(bodies, actual, endpoints_only=False):
    texts = tuple("".join(map(chr, body)) for body in bodies)
    for width, observed in actual.items():
        expected = independent_arm(texts, width, endpoints_only)
        assert observed == expected, (width, observed, expected)


def find_overlapping(text, marker):
    """An additional direct substring route for the selected physical hits."""
    starts = []
    a = text.find(marker)
    while a != -1:
        starts.append(a)
        a = text.find(marker, a + 1)
    return starts


def verify_selected_positions(bodies, result):
    for width, arm in result.items():
        head, tail = ("".join(map(chr, unit)) for unit in arm["key"])
        for i, values in enumerate(bodies):
            text = "".join(map(chr, values))
            allowed = route(width, i)
            hits = []
            ends = find_overlapping(text, tail)
            for a in find_overlapping(text, head):
                j = bisect_left(ends, a + 4)
                for b in ends[j:]:
                    if b > a + 12:
                        break
                    if b in allowed.get(a, ()):
                        hits.append((a, b))
            assert tuple(hits) == arm["hits"][i]
