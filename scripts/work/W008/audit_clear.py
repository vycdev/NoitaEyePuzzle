#!/usr/bin/env python3
"""Exercise the interval screen and replay every Eye certificate by segmentation."""

import argparse
import csv
import itertools
import json
import time
from pathlib import Path


ROOT = Path(__file__).resolve().parents[3]
OUTPUT = ROOT / "results/work/W008"
LITERALS = ("A", "B", "C")
CLEARS = (3, 4)
FIRST_EXTENSION = len(LITERALS) + len(CLEARS)
PANEL_NAMES = (
    "east1", "west1", "east2", "west2", "east3", "west3", "east4", "west4", "east5"
)


def first_duplicate(bodies, markers, step):
    for name, body in bodies.items():
        indexed = zip(range(len(body))[::step], body[::step])
        for is_marker, run in itertools.groupby(indexed, lambda cell: cell[1] in markers):
            if is_marker:
                continue
            data = list(run)
            seen = {}
            for (position, first), (_, second) in zip(data, data[1:]):
                pair = first, second
                if pair in seen:
                    return name, seen[pair], position, *pair
                seen[pair] = position
    return None


def encode(text):
    phrases = {phrase: code for code, phrase in enumerate(LITERALS)}
    codes = []
    start = 0
    while start < len(text):
        end = start + 1
        while end < len(text) and text[start : end + 1] in phrases:
            end += 1
        codes.append(phrases[text[start:end]])
        if end < len(text):
            phrases[text[start : end + 1]] = FIRST_EXTENSION + len(codes) - 1
        start = end
    return codes


def decode(codes):
    phrases = dict(enumerate(LITERALS))
    previous = phrases[codes[0]]
    decoded = [previous]
    for next_code, code in enumerate(codes[1:], FIRST_EXTENSION):
        phrase = previous + previous[0] if code == next_code else phrases[code]
        decoded.append(phrase)
        phrases[next_code] = previous + phrase[0]
        previous = phrase
    return "".join(decoded)


def controls():
    from screen_clear import candidate_menu, scan_intervals

    start = time.perf_counter()
    source = "ABABABABABABABAB"
    segment = encode(source)
    assert any(code >= FIRST_EXTENSION for code in segment)
    plant = segment + [CLEARS[0]] + segment + [CLEARS[1]] + segment
    parts = [list(run) for marker, run in itertools.groupby(plant, lambda code: code in CLEARS)
             if not marker]
    assert [decode(part) for part in parts] == [source] * 3
    assert encode(decode(parts[0])) + [3] + encode(decode(parts[1])) + [4] + encode(
        decode(parts[2])
    ) == plant

    pairs, memberships = candidate_menu(sorted(set(plant) | {99}))
    proposed = {(3, 4): True, (3, 99): False, (4, 99): False}
    for hidden_prefix in (0, 1):
        for step in (1, -1):
            bodies = {"plant": plant[hidden_prefix:][::step]}
            survivors, _ = scan_intervals(bodies, memberships, len(pairs), step)
            for markers, expected in proposed.items():
                assert (first_duplicate(bodies, markers, step) is None) == expected
                assert bool(survivors & (1 << pairs.index(markers))) == expected

    duplicate = [0, 1, 0, 1]
    decoded = decode(duplicate)
    greedy = encode(decoded)
    assert decoded == "ABAB" and greedy == [0, 1, 5]
    fixtures = {
        "noncanonical": (duplicate, False),
        "overlap": ([0, 0, 0], False),
        "cross_clear": ([0, 4, 1, 0, 1], True),
        "empty_segments": ([3, 0, 1, 3, 4, 0, 1, 4], True),
    }
    pairs, memberships = candidate_menu(range(5))
    for name, (body, expected) in fixtures.items():
        for step in (1, -1):
            bodies = {name: body}
            actual, _ = scan_intervals(bodies, memberships, len(pairs), step)
            assert (first_duplicate(bodies, CLEARS, step) is None) == expected
            assert bool(actual & (1 << pairs.index(CLEARS))) == expected

    comparisons = 0
    pairs, memberships = candidate_menu(range(4))
    for length in range(6):
        for word in itertools.product(range(4), repeat=length):
            bodies = {"tiny": word}
            for step in (1, -1):
                actual, _ = scan_intervals(bodies, memberships, len(pairs), step)
                for index, markers in enumerate(pairs):
                    expected = first_duplicate(bodies, markers, step) is None
                    assert bool(actual & (1 << index)) == expected
                    comparisons += 1

    return {
        "literal_alphabet": dict(enumerate(LITERALS)),
        "plant_segment_text": source,
        "plant_codes": plant,
        "plant_levels": {"directions": 2, "hidden_prefixes": [0, 1]},
        "plant_expected_pass": {str(pair): passing for pair, passing in proposed.items()},
        "decoder_legal_nongreedy_codes": duplicate,
        "decoder_legal_nongreedy_text": decoded,
        "greedy_reencoding": greedy,
        "diagnostic_fixtures": fixtures,
        "tiny_comparisons_passed": comparisons,
        "elapsed_seconds": time.perf_counter() - start,
    }


def replay_eye():
    start = time.perf_counter()
    panels = {name: {} for name in PANEL_NAMES}
    with (ROOT / "data/derived/trigrams.csv").open(encoding="utf-8", newline="") as stream:
        rows = csv.reader(stream)
        assert next(rows) == ["message", "index", "row_pair", "type", "digits_base5", "value"]
        for name, index, _, _, _, value in rows:
            assert int(index) not in panels[name]
            panels[name][int(index)] = int(value)
    bodies = {}
    for name, panel in panels.items():
        assert sorted(panel) == list(range(len(panel)))
        bodies[name[0].upper() + name[-1]] = [panel[cell] for cell in range(1, len(panel))]
    assert sum(map(len, bodies.values())) == 1027

    labels = sorted({value for body in bodies.values() for value in body})
    assert len(labels) == 83
    directions = {"forward": 1, "reverse": -1}
    expected = {(direction, *pair) for direction in directions
                for pair in itertools.combinations(labels, 2)}
    replayed = dict.fromkeys(directions, 0)
    survivor_sets = {direction: set() for direction in directions}
    with (OUTPUT / "witnesses.csv").open(encoding="utf-8", newline="") as stream:
        for row in csv.DictReader(stream):
            direction = row["direction"]
            markers = int(row["marker_1"]), int(row["marker_2"])
            expected.remove((direction, *markers))
            found = first_duplicate(bodies, markers, directions[direction])
            if row["decision"] == "pass":
                assert found is None
                survivor_sets[direction].add(markers)
            else:
                assert row["decision"] == "reject"
                recorded = (
                    row["body"], int(row["first_body_cell"]), int(row["second_body_cell"]),
                    int(row["first_label"]), int(row["second_label"])
                )
                assert found == recorded, (direction, markers, recorded, found)
                replayed[direction] += 1
    assert not expected

    with (OUTPUT / "screen.json").open(encoding="utf-8") as stream:
        receipt = json.load(stream)
    reported = {tuple(pair) for pair in receipt["eye_surviving_pairs"]}
    assert all(pairs == reported for pairs in survivor_sets.values())
    return {
        "rejection_witnesses_replayed": replayed,
        "survivors_confirmed": {name: len(pairs) for name, pairs in survivor_sets.items()},
        "settings_checked_including_prefix_aliases": 2 * sum(
            replayed[name] + len(survivor_sets[name]) for name in directions
        ),
        "elapsed_seconds": time.perf_counter() - start,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("controls", "replay"))
    stage = parser.parse_args().stage
    result = controls() if stage == "controls" else replay_eye()
    OUTPUT.mkdir(parents=True, exist_ok=True)
    (OUTPUT / f"{stage}.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
