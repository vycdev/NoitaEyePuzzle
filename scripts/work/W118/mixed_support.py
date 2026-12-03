"""Fit-free mixed-case alphabet bound across relocated sentinel stops."""

import itertools
import json
import random
import signal
from time import perf_counter

import trial

ALPHABET = trial.ALPHABET
PAIRS = tuple(itertools.product(ALPHABET, repeat=2))
SEED = 20261203123
MIXED = frozenset(symbol for symbol in ALPHABET
                  if symbol.isalpha() or symbol.isdecimal() or symbol in " .,!?:;-'\"()[]/")


def chart_family(chart):
    family = []
    for stop in range(84):
        placed = chart[:stop] + (None,) + chart[stop:]
        places = {symbol: index for index, symbol in enumerate(placed) if symbol is not None}
        family.append((placed, places))
    return family


def all_chart_projections(family, height, width):
    received_rows = {symbol: set() for symbol in ALPHABET}
    projections = {symbol: [set() for _ in range(height)] for symbol in ALPHABET}
    for chart, positions in family:
        for symbol, position in positions.items():
            row, col = divmod(position, width)
            received_rows[symbol].add(row)
            for other_row in range(height):
                projections[symbol][other_row].add(chart[other_row * width + col])
    return received_rows, projections


def possible_at(rows, projection):
    return set().union(*(projection[row] for row in rows))


def interval_projection(chart, symbol, received_rows, width):
    index = chart.index(symbol)
    alternatives = set()
    for lo, hi, column in (
        (0, index, (index + 1) % width),
        (index + 1, len(chart), index % width),
    ):
        for row in received_rows:
            cell = row * width + column
            if lo < cell:
                alternatives.add(chart[cell - 1])
            if lo <= cell <= hi:
                alternatives.add(None)
            if cell < hi:
                alternatives.add(chart[cell])
    return alternatives


def build_support(layout, rng):
    left, right = layout.left[:-1], layout.right[:-1]
    width = layout.width
    left_family = chart_family(left)
    right_family = chart_family(right)
    left_rows, left_targets = all_chart_projections(left_family, layout.height, width)
    right_rows, right_targets = all_chart_projections(right_family, layout.height, width)
    bounds = {}
    left_indices = {symbol: i for i, symbol in enumerate(left)}
    right_indices = {symbol: i for i, symbol in enumerate(right)}
    for first, second in PAIRS:
        implementation = (
            possible_at(right_rows[first], left_targets[second]),
            possible_at(left_rows[second], right_targets[first]),
        )
        first_index, second_index = right_indices[first], left_indices[second]
        independently = (
            interval_projection(left, second, {first_index // width, (first_index + 1) // width},
                                width),
            interval_projection(right, first, {second_index // width, (second_index + 1) // width},
                                width),
        )
        assert implementation == independently
        bounds[first, second] = implementation
    samples = [(symbol, symbol) for symbol in rng.sample(list(ALPHABET), 16)]
    samples.extend(rng.sample([pair for pair in PAIRS if pair[0] != pair[1]], 16))
    for first, second in samples:
        left_values, right_values = set(), set()
        for (left_chart, left_pos), (right_chart, right_pos) in itertools.product(left_family,
                                                                                 right_family):
            right_row, right_col = divmod(right_pos[first], width)
            left_row, left_col = divmod(left_pos[second], width)
            left_values.add(left_chart[right_row * width + left_col])
            right_values.add(right_chart[left_row * width + right_col])
        assert bounds[first, second] == (left_values, right_values)
    return bounds, samples


def forced_stops(body, phase, supports, slots):
    witness = []
    paired_end = phase + 2 * len(trial.paired_text(body, phase))
    for i, symbol in enumerate(body):
        if i < phase or i >= paired_end:
            possible = {symbol}
            pair = symbol
        else:
            index = phase + 2 * ((i - phase) // 2)
            pair = body[index:index + 2]
            possible = supports[tuple(pair)][i - index]
        if MIXED.isdisjoint(possible):
            witness.append({
                "body_clock": i, "wire": pair, "coords": slots[i + 1][2],
                "alternatives": trial.render(sorted(possible, key=lambda x: "" if x is None else x)),
            })
    return witness


def main():
    signal.alarm(120)
    start = perf_counter()
    timestamp = trial.now()
    rng = random.Random(SEED)
    support_by_layout = {}
    finite_replays = {}
    layouts = trial.layouts()
    for layout in layouts:
        support_by_layout[layout.name], finite_replays[layout.name] = build_support(layout, rng)
    base = json.loads((trial.RESULT / "trial.json").read_text(encoding="utf-8"))
    assert base["pins"] == trial.pinned_inputs()
    eyes, _, boards = trial.load_eyes()
    assert base["eye_inputs"] == {str(path.relative_to(trial.ROOT)): trial.sha256(path)
                                  for path in (trial.MESSAGES, trial.TRIGRAMS)}
    all_settings = {}
    for layout, phase in itertools.product(layouts, (0, 1)):
        packets = {
            name: forced_stops(body, phase, support_by_layout[layout.name], slots)
            for name, body, (_, slots, _) in zip(trial.NAMES, eyes, boards)
        }
        all_settings[f"{layout.name}-p{phase}"] = packets
    counts = {setting: [len(body) for body in packet.values()] for setting, packet in all_settings.items()}
    receipt = {
        "start": timestamp, "end": trial.now(), "wall_seconds": perf_counter() - start,
        "script": trial.sha256(trial.HERE / "mixed_support.py"), "input_pins": base["eye_inputs"],
        "planted_seed": SEED, "mixed_inventory": "".join(c for c in ALPHABET if c in MIXED),
        "paired_placement_samples": finite_replays,
        "marginal_witnesses": all_settings, "counts": counts,
        "minimum_per_body": [min(totals[i] for totals in counts.values())
                             for i in range(len(trial.NAMES))],
    }
    trial.write_json(trial.RESULT / "mixed_support.json", receipt)
    signal.alarm(0)
    print("Forced stops under each layout", {key: sum(v) for key, v in counts.items()})
    print("Minimum by body", receipt["minimum_per_body"])
    print(f'Mixed-case support check completed in {receipt["wall_seconds"]:.3f}s')


if __name__ == "__main__":
    main()
