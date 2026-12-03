"""Audit the minimum allowed bank size for the fixed overlapping-pair cribs."""

import json
import random
import time
from collections import Counter, defaultdict
from itertools import groupby

from screen import (
    LAWS, LINES, RESULT_DIR, ROLES, bodies_from_csv, bodies_from_physical_rows,
    crib, incidence_crib, letters, plant,
)
from shifted import windows


def bound(observations):
    support = defaultdict(set)
    inverse = defaultdict(set)
    for pair, glyph in observations:
        support[pair].add(glyph)
        inverse[glyph].add(pair)
    sizes = [len(labels) for labels in support.values()]
    collisions = sum(len(pairs) > 1 for pairs in inverse.values())
    return max(sizes), sum(size - 1 for size in sizes), collisions


def replay_bound(observations):
    edges = set(observations)
    sizes = [sum(1 for _ in group) for _, group in groupby(sorted(edges), key=lambda edge: edge[0])]
    reverse = sorted((glyph, pair) for pair, glyph in edges)
    collisions = sum(sum(1 for _ in group) > 1 for _, group in groupby(reverse, key=lambda edge: edge[0]))
    return max(sizes), len(edges) - len(sizes), collisions


def spans(plan, roles):
    a, b, c = roles
    places = plan.training + plan.fourth
    return (a, places + plan.music_attached), (b, places), (c, plan.music_separate)


def aligned(packet, pieces):
    return tuple((pair, glyph) for panel, stream in pieces for pair, glyph in zip(stream, packet[panel]))


def summarize(rows):
    width_histogram = Counter(row[0] for row in rows)
    reversible_histogram = Counter(row[0] for row in rows if row[2] == 0)
    return {
        "settings": len(rows),
        "minimum_bank": min(width_histogram),
        "minimum_extra_labels": min(row[1] for row in rows),
        "bank_width_histogram": dict(sorted(width_histogram.items())),
        "minimum_shared_labels": min(row[2] for row in rows),
        "reverse_unique_width_histogram": dict(sorted(reversible_histogram.items())),
        "caps": [{"cap": cap, "supported": sum(n for k, n in width_histogram.items() if k <= cap),
                  "reverse_unique": sum(n for k, n in reversible_histogram.items() if k <= cap)}
                 for cap in range(1, 9)],
    }


def bank_control(lines, law, width, reverse_unique, rng):
    packet, roles, chart = plant(lines, law, reverse_unique, rng)
    pieces = spans(crib(lines, law), roles)
    inverse_pieces = spans(incidence_crib(lines, law), roles)
    occurrences = defaultdict(list)
    for panel, stream in pieces:
        for i, pair in enumerate(stream):
            occurrences[pair].append((panel, i))
    eligible = [positions for positions in occurrences.values() if len(positions) >= width]
    chosen = rng.sample(rng.choice(eligible), width - 1)
    used = set(chart.values())
    modified = [list(body) for body in packet]
    for panel, site in chosen:
        neighbors = {modified[panel][i] for i in (site - 1, site + 1) if 0 <= i < len(packet[panel])}
        value = rng.choice(sorted(set(range(83)) - used - neighbors))
        modified[panel][site] = value
        used.add(value)
    assert all(x != y for body in modified for x, y in zip(body, body[1:]))
    measured = bound(aligned(modified, pieces))
    assert measured == replay_bound(aligned(modified, inverse_pieces))
    assert measured[:2] == (width, width - 1)
    assert (measured[2] == 0) == reverse_unique
    return {"law": law, "true_width": width, "reverse_unique": reverse_unique, "observed": measured}


def scan(lines, law, packet, other):
    plan = crib(lines, law)
    independent = incidence_crib(lines, law)
    proposals = []
    for roles in ROLES:
        measured = bound(aligned(packet, spans(plan, roles)))
        assert measured == replay_bound(aligned(other, spans(independent, roles)))
        proposals.append(measured)

    def single_body(pairs, replay_pairs):
        observations = []
        width = len(pairs)
        for (panel, start), glyphs in windows(packet, width):
            measured = bound(zip(pairs, glyphs))
            alternate = other[panel][start:start + width]
            assert measured == replay_bound(zip(replay_pairs, alternate))
            observations.append(measured)
        return summarize(observations)

    return {
        "joint_fixed": summarize(proposals),
        "single_training": single_body(plan.training, independent.training),
        "single_attached": single_body(plan.training + plan.fourth + plan.music_attached,
                                       independent.training + independent.fourth + independent.music_attached),
    }


def run():
    started = time.perf_counter()
    rng = random.Random(166041)
    lines = tuple(map(letters, LINES))
    controls = [bank_control(lines, law, width, unique, rng)
                for law in LAWS for width in (2, 3) for unique in (True, False)]
    eyes = bodies_from_csv()
    other = bodies_from_physical_rows()
    assert eyes == other
    result = {"eyes": {law: scan(lines, law, eyes, other) for law in LAWS},
              "controls": controls, "seed": 166041, "wall_seconds": time.perf_counter() - started}
    (RESULT_DIR / "bank_bounds.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({law: {name: {k: row[k] for k in ("minimum_bank", "minimum_extra_labels",
                                                     "minimum_shared_labels")}
                            for name, row in result["eyes"][law].items()} for law in LAWS}, indent=2))


if __name__ == "__main__":
    run()
