"""Exhaust disjoint placements of the five Music Machine lines."""

import json
import random
import re
import time
from collections import Counter, defaultdict
from dataclasses import dataclass
from itertools import combinations

from screen import (
    BODY_LENGTHS, BODY_NAMES, LAWS, LINES, RESULT_DIR, SCOPES,
    bodies_from_csv, bodies_from_physical_rows, letters, pair_lines,
)

SUBSETS = tuple(subset for size in range(1, 6) for subset in combinations(range(5), size))


@dataclass(frozen=True)
class Window:
    panel: int
    start: int
    glyphs: tuple
    chart: dict
    reverse: dict

    @property
    def end(self):
        return self.start + len(self.glyphs)

    @property
    def injective(self):
        return len(self.chart) == len(self.reverse)


def line_pairs(lines, law):
    return tuple(pair_lines((line,), law)[0] for line in lines)


def local_candidates(packet, pairs):
    candidates = []
    for panel, body in enumerate(packet):
        for start in range(len(body) - len(pairs) + 1):
            glyphs = body[start:start + len(pairs)]
            chart = dict(zip(pairs, glyphs))
            if all(chart[pair] == glyph for pair, glyph in zip(pairs, glyphs)):
                candidates.append(Window(panel, start, glyphs, chart,
                                         {glyph: pair for pair, glyph in chart.items()}))
    return candidates


def disjoint(left, right):
    return left.panel != right.panel or left.end <= right.start or right.end <= left.start


def inverse_compatible(left, right):
    return left.injective and right.injective and all(
        pair == right.reverse.get(glyph, pair) for glyph, pair in left.reverse.items())


def adjacency(candidates, pairs):
    """Bucket by the glyph values of the types shared by each pair of lines."""
    graph = ({}, {})
    for low, high in combinations(range(5), 2):
        shared = sorted(set(pairs[low]) & set(pairs[high]))
        buckets = defaultdict(list)
        for j, entry in enumerate(candidates[high]):
            buckets[tuple(entry.chart[pair] for pair in shared)].append(j)
        left_edges = [[0] * len(candidates[low]) for _ in SCOPES]
        right_edges = [[0] * len(candidates[high]) for _ in SCOPES]
        for i, left in enumerate(candidates[low]):
            signature = tuple(left.chart[pair] for pair in shared)
            for j in buckets[signature]:
                right = candidates[high][j]
                if not disjoint(left, right):
                    continue
                left_edges[0][i] |= 1 << j
                right_edges[0][j] |= 1 << i
                if inverse_compatible(left, right):
                    left_edges[1][i] |= 1 << j
                    right_edges[1][j] |= 1 << i
        for scope in range(2):
            graph[scope][low, high] = left_edges[scope]
            graph[scope][high, low] = right_edges[scope]
    return graph


def subset_counts(candidates, graph):
    base = [[(1 << len(line)) - 1 for line in candidates],
            [sum(1 << i for i, window in enumerate(line) if window.injective) for line in candidates]]

    def count(remaining, allowed, edges):
        if not all(allowed):
            return 0
        if len(remaining) == 1:
            return bin(allowed[0]).count("1")
        frontier = allowed[0]
        selected = remaining[0]
        total = 0
        while frontier:
            bit = frontier & -frontier
            i = bit.bit_length() - 1
            reduced = tuple(mask & edges[selected, line][i]
                            for line, mask in zip(remaining[1:], allowed[1:]))
            total += count(remaining[1:], reduced, edges)
            frontier ^= bit
        return total

    results = {}
    for subset in SUBSETS:
        order = sorted(subset, key=lambda i: len(candidates[i]))
        results[subset] = tuple(count(order, tuple(base[index][i] for i in order), edges)
                                for index, edges in enumerate(graph))
    return results


def incidence_check(observations):
    forward = defaultdict(set)
    inverse = defaultdict(set)
    for pairs, glyphs in observations:
        for pair, glyph in zip(pairs, glyphs):
            forward[pair].add(glyph)
            inverse[glyph].add(pair)
    functional = all(len(glyphs) == 1 for glyphs in forward.values())
    return functional, functional and all(len(pairs) == 1 for pairs in inverse.values())


def census_by_incidence(lines, packet, law):
    """Rebuild all local windows, then join explicit compatible groups."""
    encoded = tuple(tuple(re.findall(r"(?=(..))", ("^" if law == "reset" else "") + line))
                    for line in lines)
    windows = [[] for _ in lines]
    for v, pairs in enumerate(encoded):
        for body_index, body in enumerate(packet):
            for start in range(len(body) - len(pairs) + 1):
                glyphs = body[start:start + len(pairs)]
                legal = incidence_check(((pairs, glyphs),))
                if legal[0]:
                    windows[v].append((body_index, start, glyphs, legal))

    compat = {}
    for v, w in combinations(range(5), 2):
        for i, (body, start, glyphs, _) in enumerate(windows[v]):
            neighbors = (set(), set())
            for j, (other_body, other_start, other_glyphs, _) in enumerate(windows[w]):
                if body == other_body and max(start, other_start) < min(start + len(glyphs),
                                                                       other_start + len(other_glyphs)):
                    continue
                legal = incidence_check(((encoded[v], glyphs), (encoded[w], other_glyphs)))
                for scope in range(2):
                    if legal[scope]:
                        neighbors[scope].add(j)
            compat[v, w, i] = neighbors

    counts = {}
    for subset in SUBSETS:
        totals = []
        for scope in range(2):
            groups = [()]
            for v in subset:
                options = {i for i, entry in enumerate(windows[v]) if entry[3][scope]}
                if v == subset[-1]:
                    totals.append(sum(len(options.intersection(*(compat[w, v, j][scope]
                                                                  for w, j in group)))
                                      for group in groups))
                    continue
                groups = [group + ((v, i),) for group in groups
                          for i in options.intersection(*(compat[w, v, j][scope] for w, j in group))]
        counts[subset] = tuple(totals)
    return counts


def calculate(lines, packet, law, independent_packet=None):
    pairs = line_pairs(lines, law)
    candidates = tuple(local_candidates(packet, row) for row in pairs)
    graph = adjacency(candidates, pairs)
    counts = subset_counts(candidates, graph)
    if independent_packet is not None:
        assert counts == census_by_incidence(lines, independent_packet, law)
    return counts


def no_double_background(length, offset, placed, rng):
    preset = dict(enumerate(placed, offset))
    seq = []
    for i in range(length):
        if i in preset:
            glyph = preset[i]
        else:
            unavailable = {preset.get(i + 1), seq[-1] if seq else None}
            glyph = rng.randrange(83)
            while glyph in unavailable:
                glyph = rng.randrange(83)
        seq.append(glyph)
    assert all(a != b for a, b in zip(seq, seq[1:]))
    return tuple(seq)


def separated_plant(pairs, injective, rng):
    used = sorted(set().union(*pairs))
    chart = dict(zip(used, rng.sample(range(83), len(used))))
    if not injective:
        adjacency_pairs = {frozenset((a, b)) for row in pairs for a, b in zip(row, row[1:])}
        a, b = rng.choice([(a, b) for a, b in combinations(used, 2)
                           if frozenset((a, b)) not in adjacency_pairs])
        chart[b] = chart[a]
    panels = rng.sample(range(9), 5)
    starts = [rng.randrange(BODY_LENGTHS[panel] - len(row) + 1) for panel, row in zip(panels, pairs)]
    placements = {panel: (start, tuple(chart[pair] for pair in row))
                  for panel, start, row in zip(panels, starts, pairs)}
    packet = tuple(no_double_background(length, *placements.get(panel, (0, ())), rng)
                   for panel, length in enumerate(BODY_LENGTHS))
    known = set().union(*pairs[:3])
    observations = [(row, packet[p][s:s + len(row)]) for p, s, row in zip(panels, starts, pairs)]
    assert incidence_check(observations) == (True, injective)
    for row, output in observations:
        assert tuple(chart[pair] for pair in row) == output
    fourth, music = (sorted(known & set(row)) for row in pairs[3:])
    assert len(fourth) >= 4 and len(music) >= 2
    return packet, {
        "sites": [[BODY_NAMES[p], s] for p, s in zip(panels, starts)], "distinct_predictions": [fourth, music],
    }


def conditionally_relabel(packet, rng):
    result = []
    for body in packet:
        fixed = set(body[:25])
        remaining = sorted(set(range(83)) - fixed)
        values = remaining.copy()
        rng.shuffle(values)
        change = dict(zip(remaining, values))
        transformed = tuple(change.get(value, value) for value in body)
        assert transformed[:25] == body[:25]
        result.append(transformed)
    return tuple(result)


def largest(counts):
    return max((len(subset) for subset, (functional, _) in counts.items() if functional), default=0)


def named_counts(counts):
    return {"".join("1234M"[i] for i in subset): values for subset, values in counts.items()}


def run():
    started = time.perf_counter()
    lines = tuple(map(letters, LINES))
    plant_rng = random.Random(166021)
    plants = []
    for law in LAWS:
        for injective in (True, False):
            for _ in range(4):
                packet, target = separated_plant(line_pairs(lines, law), injective, plant_rng)
                counts = calculate(lines, packet, law, packet)
                assert counts[tuple(range(5))][0] >= 1
                assert not injective or counts[tuple(range(5))][1] >= 1
                plants.append({"law": law, "injective": injective, **target,
                               "full_count": counts[tuple(range(5))]})
    eyes = bodies_from_csv()
    other = bodies_from_physical_rows()
    assert eyes == other
    eye = {law: calculate(lines, eyes, law, other) for law in LAWS}
    null_rng = random.Random(166022)
    null = []
    for _ in range(199):
        packet = conditionally_relabel(eyes, null_rng)
        null.append(max(largest(calculate(lines, packet, law)) for law in LAWS))
    observed = max(map(largest, eye.values()))
    result = {
        "eyes": {law: named_counts(counts) for law, counts in eye.items()},
        "observed_maximum": observed,
        "inclusive_tail": (1 + sum(value >= observed for value in null)) / (1 + len(null)),
        "null_maxima": null, "null_histogram": dict(Counter(null)),
        "plants": plants, "plant_seed": 166021, "null_seed": 166022,
        "wall_seconds": time.perf_counter() - started,
    }
    (RESULT_DIR / "separate.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({key: result[key] for key in
                      ("eyes", "observed_maximum", "inclusive_tail", "null_histogram", "wall_seconds")},
                     indent=2))


if __name__ == "__main__":
    run()
