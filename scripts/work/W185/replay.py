"""Independently replay emitted W185 decisions and controls from physical rows."""

import argparse
import csv
import hashlib
import itertools
import json
import time
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
RESULTS = ROOT / "results/work/W185"
BULK = ROOT / "generated/work_W185"
NAMES = ("east1", "west1", "east2", "west2", "east3", "west3", "east4", "west4", "east5")
SLOTS = [(start, width) for start in range(1, 5) for width in range(1, 4)]
DEVELOPMENT = tuple(itertools.combinations(range(6), 2))
HOLDOUT = [(source, target) for source in [0, 1, 3] for target in [6, 7, 8]]


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def physical_bodies():
    archive = load(ROOT / "data/derived/messages.json")["messages"]
    cells = {}
    packet = []
    for name in NAMES:
        segment = archive[name]
        rows = segment["rows"]
        specimens, covered = [], set()
        for row_number, (top, lower) in enumerate(zip(rows[::2], rows[1::2])):
            top_y = 2 * row_number
            for x in range(len(top)):
                if x % 3 == 2:
                    coords = ((top_y + 1, x), (top_y + 1, x - 1), (top_y, x))
                    direction = "down"
                elif x % 3 == 0:
                    coords = ((top_y, x), (top_y, x + 1), (top_y + 1, x))
                    direction = "up"
                else:
                    continue
                assert all(col < len(rows[y]) and (y, col) not in covered for y, col in coords)
                covered.update(coords)
                digits = tuple(rows[y][col] for y, col in coords)
                value = int("".join(map(str, digits)), base=5)
                position = len(specimens)
                entry = segment["trigrams"][position]
                assert entry == {"index": position, "row_pair": row_number, "type": direction,
                                 "coordinates": list(map(list, coords)), "digits": list(digits), "value": value}
                cells[name, position] = (row_number, direction, "".join(map(str, digits)), value)
                specimens.append(value)
        assert len(covered) == sum(map(len, rows))
        assert specimens == segment["values"] and len(specimens) == len(segment["trigrams"])
        packet.append(tuple(specimens[1:]))
    with (ROOT / "data/derived/trigrams.csv").open(newline="", encoding="utf-8") as handle:
        reader = csv.reader(handle)
        assert next(reader) == ["message", "index", "row_pair", "type", "digits_base5", "value"]
        for name, pos, row, direction, digits, value in reader:
            expected = cells.pop((name, int(pos)))
            assert expected == (int(row), direction, digits, int(value))
    assert not cells
    return tuple(packet)


def first_difference(a, b):
    stop = min(len(a), len(b))
    length = 0
    while length < stop and a[length] == b[length]:
        length += 1
    assert length < stop
    return length


def locations(slot):
    start, width = slot
    stream = list(range(40))
    del stream[start:start + width]
    return stream[:24]


def binding(left, right, sites):
    by_arrow = {}
    left_options, right_options = {}, {}
    for site in sites:
        x, y = left[site], right[site]
        by_arrow.setdefault((x, y), []).append(site)
        left_options.setdefault(x, set()).add(y)
        right_options.setdefault(y, set()).add(x)
    return {
        arrow: sites for arrow, sites in by_arrow.items()
        if len(sites) > 1 and left_options[arrow[0]] == {arrow[1]} and right_options[arrow[1]] == {arrow[0]}
    }


def transfer(packet, cohort, slot):
    sites = locations(slot)
    good_arrows, good_cells, conflicts = set(), 0, 0
    provenance = []
    for i, j in cohort:
        a, b = packet[i], packet[j]
        learned = binding(a, b, sites)
        events = []
        for pos in range(27, 40):
            arrow = (a[pos], b[pos])
            if arrow in learned:
                good_arrows.add(arrow)
                good_cells += 1
                events.append((pos, arrow, "correct", (arrow, learned[arrow]), None))
                continue
            direct = next(((arc, training) for arc, training in learned.items() if arc[0] == arrow[0]), None)
            inverse = next(((arc, training) for arc, training in learned.items() if arc[1] == arrow[1]), None)
            if direct or inverse:
                conflicts += 1
                events.append((pos, arrow, "conflict", direct, inverse))
        provenance.append({"pair": (i, j), "events": events, "supported": sorted(learned.items())})
    return {"slot": slot, "correct": len(good_arrows), "correct_cells": good_cells, "conflicts": conflicts,
            "pairs": provenance, "distinct_correct": sorted(good_arrows), "training_sites": sites}


def eligible(forks, pairs, start):
    return [pair for pair in pairs if forks[pair] < start]


def repeats(packet, pairs, start, width):
    return [
        (a, b) for a, b in pairs
        if sum(packet[a][index] == packet[b][index] for index in range(start, start + width)) == width
    ]


def exhaustive_matching(edges):
    bound = 0
    for bitmask in range(1 << len(edges)):
        subset = [edge for index, edge in enumerate(edges) if bitmask & (1 << index)]
        if len({a for a, _ in subset}) == len(subset) == len({b for _, b in subset}):
            bound = max(bound, len(subset))
    return bound


def evaluate(packet):
    forks = {(i, j): first_difference(packet[i], packet[j]) for i, j in itertools.combinations(range(9), 2)}
    menu = []
    bases = {pair: len(binding(packet[pair[0]], packet[pair[1]], range(24))) for pair in DEVELOPMENT}
    for start, width in SLOTS:
        slot = start, width
        cohort = eligible(forks, DEVELOPMENT, start)
        gains = [len(binding(packet[a], packet[b], locations(slot))) - bases[a, b] for a, b in cohort]
        menu.append((slot, cohort, repeats(packet, cohort, start, width), sum(gains)))
    menu_by_name = {(start, width): (pairs, edges, gain) for (start, width), pairs, edges, gain in menu}
    ranked = sorted(SLOTS, key=lambda x: (-len(menu_by_name[x][1]), -menu_by_name[x][2], x[1], x[0]))
    start, width = slot = ranked[0]
    _, edges, gain = menu_by_name[slot]
    cohort = eligible(forks, HOLDOUT, start)
    repeat_edges = repeats(packet, cohort, start, width)
    size = exhaustive_matching(repeat_edges)
    held = transfer(packet, cohort, slot)
    alternatives = [transfer(packet, cohort, alt) for alt in [(0, 0)] + [(s, width) for s in range(1, 5)]
                    if alt != slot]
    improvement = held["correct"] - max(x["correct"] for x in alternatives)
    passed = all((edges, size >= 2, held["correct"] >= 3, not held["conflicts"], improvement > 0))
    score = (int(passed), min(len(edges), size), improvement, held["correct"],
             -held["conflicts"], len(edges), size)
    return {"slot": slot, "train_reuse": len(edges), "train_gain": gain, "test_reuse": repeat_edges,
            "matching": size, "eligible": cohort, "predictions": held, "alternatives": alternatives,
            "margin": improvement, "call": passed, "score": score, "menu": menu, "forks": sorted(forks.items())}


def verify_margins(packet, source, preserve_suffix):
    for observed, variant in zip(source, packet):
        assert len(observed) == len(variant)
        assert all(a != b for a, b in zip(variant, variant[1:]))
        for i, j in itertools.combinations(range(24), 2):
            assert (observed[i] == observed[j]) == (variant[i] == variant[j])
        assert sorted(observed[24:]) == sorted(variant[24:])
        if preserve_suffix:
            assert list(observed[24:]) == list(variant[24:])
    for i, j in itertools.combinations(range(9), 2):
        assert first_difference(packet[i], packet[j]) == first_difference(source[i], source[j])
    assert {v for row in packet for v in row} == {v for row in source for v in row}


def recognize_json(value):
    return json.loads(json.dumps(value))


def higher_or_equal(left, right):
    for a, b in zip(left, right):
        if a != b:
            return a > b
    return True


def replay(eye, decision, stem):
    receipt = load(RESULTS / (stem + ".json"))
    packets_path = BULK / (stem + "_packets.json")
    assert hashlib.sha256(packets_path.read_bytes()).hexdigest() == receipt["packets_sha256"]
    packets = load(packets_path)
    assert len(packets) == len(receipt["scores"]) == 399
    null_scores = []
    changed_edges = Counter()
    seen_edge_patterns = {slot: set() for slot in SLOTS}
    cohorts = {}
    fork_map = dict(decision["forks"])
    for start, width in SLOTS:
        cohorts[start, width] = eligible(fork_map, list(dict.fromkeys([*DEVELOPMENT, *HOLDOUT])), start)
    for packet, expected_score in zip(packets, receipt["scores"]):
        verify_margins(packet, eye, receipt["fixed_suffix"])
        result = evaluate(packet)
        actual_score = result["score"]
        assert list(actual_score) == expected_score
        null_scores.append(actual_score)
        for (start, width), cohort in cohorts.items():
            parent = repeats(eye, cohort, start, width)
            variant = repeats(packet, cohort, start, width)
            seen_edge_patterns[start, width].add(tuple(variant))
            if variant != parent:
                changed_edges[start, width] += 1
    for cell in receipt["tuple_variation"]:
        slot = tuple(cell["slot"])
        assert cell["draws_with_changed_edges"] == changed_edges[slot]
        assert cell["edge_patterns"] == len(seen_edge_patterns[slot])
    count = 1 + sum(higher_or_equal(row, decision["score"]) for row in null_scores)
    assert count == receipt["tail_numerator"] and receipt["tail_denominator"] == 400
    return {"independent_scores": len(null_scores), "checked_margins": len(null_scores),
            "tail": [count, len(null_scores) + 1]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fixed-suffix", action="store_true")
    args = parser.parse_args()
    started = time.monotonic()
    eye = physical_bodies()
    result = evaluate(eye)
    assert recognize_json(result) == load(RESULTS / "eyes.json")
    summary = {"physical_raw_cells": sum(map(len, eye)) + len(eye),
               "eye_body_cells": sum(map(len, eye)), "forks": len(result["forks"]),
               "menu_cells": len(result["menu"]),
               "eye_all_fields_and_provenance_match": True}
    if not args.fixed_suffix:
        packets = load(BULK / "calibration_packets.json")
        rows = load(RESULTS / "calibration.json")
        assert len(packets) == len(rows) == 48
        for packet, expected in zip(packets, rows):
            replayed = evaluate(packet)
            assert all(all(a != b for a, b in zip(row, row[1:])) for row in packet)
            assert list(replayed["slot"]) == expected["chosen"]
            assert list(replayed["score"]) == expected["score"]
            assert replayed["call"] == expected["structure"]
        summary["replayed_calibrations"] = len(packets)
    stem = "fixed_suffix" if args.fixed_suffix else "null"
    summary[stem] = replay(eye, result, stem)
    summary["elapsed_seconds"] = round(time.monotonic() - started, 3)
    path = RESULTS / ("replay_fixed_suffix.json" if args.fixed_suffix else "replay.json")
    path.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary), flush=True)


if __name__ == "__main__":
    main()
