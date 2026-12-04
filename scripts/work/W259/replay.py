"""Independent W259 replay using the physical eye strips, not the CSV scorer."""

import csv
import itertools
import json
import random
import time
from collections import Counter, defaultdict
from pathlib import Path


ROOT = Path(__file__).resolve().parents[3]
OUTPUT = ROOT / "results/work/W259"
ATLAS = ROOT / "notes/EYE_PASSAGE_CONTEXT_ATLAS_20261029.md"
NATURAL = ["E1", "W1", "E2", "W2", "E3", "W3", "E4", "W4", "E5"]
SIZES = (42, 41)


def physical_labels():
    messages = json.loads((ROOT / "data/derived/messages.json").read_text())["messages"]
    cells = {}
    csv_expected = []
    for short in NATURAL:
        full = {"E": "east", "W": "west"}[short[0]] + short[1:]
        message = messages[full]
        rows = message["rows"]
        assert len(rows) % 2 == 0
        reconstructed = []
        for band, (upper, lower) in enumerate(zip(rows[::2], rows[1::2])):
            strip = sorted((2 * x + y, digit) for y, row in enumerate((upper, lower)) for x, digit in enumerate(row))
            assert [x for x, _ in strip] == list(range(len(strip))) and len(strip) % 3 == 0
            for position in range(0, len(strip), 3):
                left, tip, right = [digit for _, digit in strip[position:position + 3]]
                if position % 2 == 0:
                    digits, kind = (left, right, tip), "up"
                else:
                    digits, kind = (right, left, tip), "down"
                encoded = "".join(map(str, digits))
                label = int(encoded, 5)
                csv_expected.append((full, str(len(reconstructed)), str(band), kind, encoded, str(label)))
                reconstructed.append(label)
        assert reconstructed == message["values"] and reconstructed[1] == 66
        cells.update({(short, i): label for i, label in enumerate(reconstructed[1:])})
    with (ROOT / "data/derived/trigrams.csv").open(newline="") as handle:
        header, *saved = csv.reader(handle)
    assert tuple(header) == ("message", "index", "row_pair", "type", "digits_base5", "value")
    assert csv_expected == list(map(tuple, saved)) and len(saved) == 1036 and len(cells) == 1027
    return cells


def coordinate_order(cell):
    body, index = cell
    return NATURAL.index(body), index


def leg_pairs():
    result = {}
    for line in ATLAS.read_text().splitlines():
        if not line.startswith("| P") or "[" not in line:
            continue
        _, code, intervals, displacement, size, *_ = [value.strip() for value in line.split("|")]
        a, b = [interval.split() for interval in intervals.split("/")]
        a_start, a_end = map(int, a[1][1:-1].split(","))
        b_start, b_end = map(int, b[1][1:-1].split(","))
        assert int(displacement) == b_start - a_start
        assert int(size) == a_end - a_start == b_end - b_start
        result[int(code[1:])] = [tuple(sorted(((a[0], left), (b[0], right)), key=coordinate_order))
                                for left, right in zip(range(a_start, a_end), range(b_start, b_end))
                                if a_start >= 24 and b_start >= 24]
    assert sorted(result) == list(range(1, 19))
    return result


def independent_panel(legs, which, blocked):
    origins = defaultdict(set)
    transitions = set()
    for row_id in which:
        pairs = legs[row_id]
        for i, pair in enumerate(pairs):
            if any(cell in blocked for cell in pair):
                continue
            origins[pair].add(row_id)
            if i + 1 < len(pairs) and not any(cell in blocked for cell in pairs[i + 1]):
                transitions.add((pair, pairs[i + 1]))
    edges = set(origins)
    by_first = defaultdict(set)
    for left, right in edges:
        by_first[left].add(right)
    triples = set()
    for source, targets in by_first.items():
        for b, c in itertools.combinations(sorted(targets, key=coordinate_order), 2):
            if c in by_first.get(b, ()):
                triples.add(((source, b), (source, c), (b, c)))
    return edges, transitions, triples, origins


def charts():
    labels = tuple(range(83))
    swap = str.maketrans("24", "42")

    def key(label):
        canonical_digits = "%d%d%d" % (label // 25, (label % 25) // 5, label % 5)
        return int(canonical_digits[::-1].translate(swap), 5)

    return labels, tuple(sorted(labels, key=key))


def edge_data(edges, cells, positions):
    data = {}
    for edge in edges:
        source, target = edge
        pair = [cells[source], cells[target]]
        ranks = [positions[letter] for letter in pair]
        a, b = ranks
        rail = a & 1
        offset = (b // 2 - a // 2) % SIZES[rail] if rail == (b & 1) else None
        data[edge] = (pair, ranks, (rail, offset) if offset is not None else (-1, None))
    return data


def phase_step(offset_at_first, offset_at_second):
    rail, a = offset_at_first
    other, b = offset_at_second
    if rail < 0 or rail != other:
        return None
    n = SIZES[rail]
    return min(abs(a - b - n), abs(a - b), abs(a - b + n))


def digest(panel, data):
    edges, transitions, triples, _ = panel
    phases = {edge: record[2] for edge, record in data.items()}
    matches = sum(track >= 0 for track, _ in phases.values())
    steps = [distance for a, b in transitions if (distance := phase_step(phases[a], phases[b])) is not None]
    triple_count = 0
    for triangle in triples:
        rails = {phases[edge][0] for edge in triangle}
        triple_count += len(rails) == 1 and -1 not in rails
    return {"pairs": len(edges), "matched_pairs": matches, "breaks": len(edges) - matches,
            "transitions": len(steps), "jumps": sum(gap >= 2 for gap in steps), "covered_triples": triple_count}


def audit_records(panel, recorded, actual):
    edges, transitions, triples, _ = panel
    logged_edges = [tuple(map(tuple, edge)) for edge, *_ in recorded["pairs"]]
    assert len(logged_edges) == len(set(logged_edges)) and set(logged_edges) == edges
    for edge, (_, labels, ranks, offsets) in zip(logged_edges, recorded["pairs"]):
        for chart, data in enumerate(actual):
            assert data[edge] == (labels, ranks[chart], tuple(offsets[chart]))
    logged_transitions = {(logged_edges[i], logged_edges[j]) for i, j, _ in recorded["steps"]}
    assert len(logged_transitions) == len(recorded["steps"]) and logged_transitions == transitions
    for i, j, steps in recorded["steps"]:
        first, second = logged_edges[i], logged_edges[j]
        assert steps == [phase_step(data[first][2], data[second][2]) for data in actual]
    logged_triples = {tuple(logged_edges[i] for i in triple) for triple in recorded["triples"]}
    assert len(logged_triples) == len(recorded["triples"]) and logged_triples == triples


def selected_chart(scores):
    def merits(chart):
        stats = scores[chart]
        return (-(stats["matched_pairs"] + stats["covered_triples"]), stats["jumps"] + stats["breaks"], chart)

    return sorted(range(2), key=merits)[0]


def testing_rank(row):
    return (row["pairs"] >= 24 and row["transitions"] >= 8, -(row["jumps"] + row["breaks"]),
            row["matched_pairs"], row["transitions"])


def main():
    start = time.perf_counter()
    observed = json.loads((OUTPUT / "eye.json").read_text())
    cells = physical_labels()
    rows = leg_pairs()
    training = independent_panel(rows, range(1, 10), set())
    training_cells = set(itertools.chain.from_iterable(training[0]))
    held_out = independent_panel(rows, range(10, 19), training_cells)
    assert not training_cells.intersection(itertools.chain.from_iterable(held_out[0]))
    order = charts()
    assert [list(c) for c in order] == observed["chart_orders"]
    positions = [{glyph: rank for rank, glyph in enumerate(chart)} for chart in order]
    for name, statistics, panel in (("train", "training", training), ("held", "held_out", held_out)):
        results = [edge_data(panel[0], cells, pos) for pos in positions]
        audit_records(panel, observed["coordinates"][name], results)
        assert [digest(panel, result) for result in results] == observed[statistics]
    chosen = selected_chart(observed["training"])
    rank = testing_rank(observed["held_out"][chosen])
    assert (chosen, list(rank)) == (observed["selected"], observed["rank"])
    rng = random.Random(25901)
    draws = []
    for _ in range(399):
        names = list(range(83))
        rng.shuffle(names)
        null_cells = {cell: names[glyph] for cell, glyph in cells.items()}
        chosen = selected_chart([digest(training, edge_data(training[0], null_cells, pos)) for pos in positions])
        test = digest(held_out, edge_data(held_out[0], null_cells, positions[chosen]))
        draws.append([chosen, *testing_rank(test)])
    assert draws == observed["null_draws"]
    assert Counter(row[0] for row in draws) == Counter(dict(enumerate(observed["null_selected_counts"])))
    assert sum(row[1] for row in draws) == observed["null_exposed"]
    at_least = sum(tuple(row[1:]) >= rank for row in draws)
    assert at_least == observed["at_least"] and (at_least + 1) / 400 == observed["p"]
    summary = {"physical_rows_to_trigrams": 1036, "body_cells": len(cells), "training_cells": len(training_cells),
               "held_out_cells": len(set(itertools.chain.from_iterable(held_out[0]))),
               "pair_records_per_chart": [len(training[0]), len(held_out[0])],
               "adjacency_records_per_chart": [len(training[1]), len(held_out[1])],
               "triangle_records_per_chart": [len(training[2]), len(held_out[2])],
               "matching_selector_permutations": len(draws), "inclusive_tail": observed["p"]}
    (OUTPUT / "replay.json").write_text(json.dumps(summary, indent=2) + "\n")
    print(json.dumps({**summary, "elapsed_seconds": time.perf_counter() - start}))


if __name__ == "__main__":
    main()
