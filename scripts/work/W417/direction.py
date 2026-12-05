"""Literal inverse traversal and alternating block-sign variants of W417."""

import itertools
import json
import time
from functools import lru_cache

import pair_bounds
import replay
import site_bounds
import support
import trial


MENU = tuple(
    (placement, fill, alternating, sign)
    for placement in trial.ORDERS
    for fill, alternating in (("column", False), ("column", True), ("row", True))
    for sign in (1, -1)
)


def setting_name(setting):
    placement, fill, alternating, sign = setting
    return f"{placement}/{fill}-fill/{'alternating' if alternating else 'constant'}/{sign:+d}"


@lru_cache(maxsize=None)
def schedule(placement, fill, width):
    order = trial.ORDERS[placement]
    all_rows = support.tape(order, trial.WIDTH, "identity")
    all_columns = tuple((orb, depth) for orb in order for depth in range(1, orb + 2))
    source, emitted = (all_rows, all_columns) if fill == "row" else (all_columns, all_rows)
    occupied = {site: index for index, site in enumerate(source[:width])}
    return tuple((occupied[(orb, depth)], orb, depth)
                 for orb, depth in emitted if (orb, depth) in occupied)


@lru_cache(maxsize=None)
def alternate_schedule(placement, fill, width):
    order = trial.ORDERS[placement]
    plane = [(depth, col) for col, orb in enumerate(order) for depth in range(1, orb + 2)]
    row_major = (0, 1)
    column_major = (1, 0)
    sort_key, emit_key = ((row_major, column_major) if fill == "row" else (column_major, row_major))
    entries = sorted(plane, key=lambda rc: (rc[sort_key[0]], rc[sort_key[1]]))[:width]
    active = sorted(enumerate(entries), key=lambda row: (row[1][emit_key[0]], row[1][emit_key[1]]))
    return tuple((i, order[col], depth) for i, (depth, col) in active)


def blocks(length):
    return enumerate(range(0, length, trial.WIDTH))


def forward(text, setting, chart, frame, route):
    placement, fill, alternating, sign = setting
    output = list(frame)
    for block, start in blocks(len(text)):
        chunk = text[start:start + trial.WIDTH]
        multiplier = -sign if alternating and block % 2 else sign
        output.extend(chart[(trial.ALPHABET.index(chunk[index]) + multiplier * orb * depth) % trial.MOD]
                      for index, orb, depth in route(placement, fill, len(chunk)))
    return tuple(output)


def reverse(values, setting, ranks):
    placement, fill, alternating, sign = setting
    values = values[2:]
    output = []
    for block, start in blocks(len(values)):
        chunk = values[start:start + trial.WIDTH]
        letters = [""] * len(chunk)
        multiplier = -sign if alternating and block % 2 else sign
        for glyph, (index, orb, depth) in zip(chunk, schedule(placement, fill, len(chunk))):
            letters[index] = trial.ALPHABET[(ranks[glyph] - multiplier * orb * depth) % trial.MOD]
        assert all(letters)
        output.extend(letters)
    return "".join(output)


def supplied_checks():
    chart = tuple(range(trial.MOD))
    ranks = dict(enumerate(chart))
    frame = (31, 66)
    checked = 0
    packets, _ = trial.plant_texts()
    for setting in MENU:
        for width in range(1, trial.WIDTH + 1):
            placement, fill, _, _ = setting
            assert schedule(placement, fill, width) == alternate_schedule(placement, fill, width)
            probe = "".join(trial.ALPHABET[(i * 19 + width) % trial.MOD]
                            for i in range(2 * trial.WIDTH + width))
            wire = forward(probe, setting, chart, frame, alternate_schedule)
            assert reverse(wire, setting, ranks) == probe
            assert forward(probe, setting, chart, frame, schedule) == wire
            checked += 1
        for packet in packets:
            for text in packet:
                wire = forward(text, setting, chart, frame, alternate_schedule)
                assert reverse(wire, setting, ranks) == text
                assert forward(text, setting, chart, frame, schedule) == wire
    return {"tail_width_checks": checked, "packets": len(MENU) * len(packets),
            "panels": len(MENU) * len(packets) * len(trial.LABELS)}


def decode_packet(packet, chart, messages, profiles, digits_by_value):
    ranks = {glyph: rank for rank, glyph in enumerate(chart)}
    target_rows = [replay.target_rows(values, message) for values, message in zip(packet, messages)]
    target_digits = [tuple(digits_by_value[glyph] for glyph in values) for values in packet]
    outputs = {}
    for setting in MENU:
        texts = []
        counts = []
        for values, profile, rows, digits in zip(packet, profiles, target_rows, target_digits):
            text = reverse(values, setting, ranks)
            rebuilt = forward(text, setting, chart, values[:2], alternate_schedule)
            assert rebuilt == values and rebuilt == forward(text, setting, chart, values[:2], schedule)
            assert tuple(map(replay.base5_digits, rebuilt)) == digits
            assert replay.physical_replay(rebuilt, profile) == rows
            texts.append(text)
            counts.append(sum(letter in trial.PALETTE for letter in text))
        outputs[setting_name(setting)] = {"texts": texts, "counts": counts, "total": sum(counts)}
    return outputs


@lru_cache(maxsize=None)
def phase_groups(placement, fill):
    groups = {(phase, orb, depth): [] for phase in range(2) for orb, depth in site_bounds.SITES}
    for panel, length in enumerate(trial.LENGTHS):
        begin = site_bounds.PANEL_ENDS[panel - 1] if panel else 0
        for block, local in blocks(length):
            width = min(trial.WIDTH, length - local)
            occupied = alternate_schedule(placement, fill, width)
            assert occupied == schedule(placement, fill, width)
            for offset, (_, orb, depth) in enumerate(occupied):
                groups[block % 2, orb, depth].append(begin + local + offset)
    return tuple(map(tuple, groups.values()))


@lru_cache(maxsize=131072)
def phase_cost(observations):
    if len(observations) < 2:
        return 0
    calculated = pair_bounds.loss(observations, pair_bounds.ALLOWED[1])
    assert calculated == pair_bounds.brute_loss(observations, pair_bounds.PALETTES[1])
    return calculated


def phase_scans(values, chart):
    ranks = support.flatten(values, {glyph: rank for rank, glyph in enumerate(chart)})
    panels = [
        frozenset(range(start, end))
        for start, end in zip((0, *site_bounds.PANEL_ENDS), site_bounds.PANEL_ENDS)
    ]
    results = {}
    for placement, fill in itertools.product(trial.ORDERS, ("column", "row")):
        sites = phase_groups(placement, fill)
        assert sorted(itertools.chain.from_iterable(sites)) == list(range(len(ranks)))
        entire = sum(phase_cost(tuple(sorted(ranks[index] for index in site))) for site in sites)
        pairs = {}
        for pair in pair_bounds.PAIRS:
            indices = panels[pair[0]] | panels[pair[1]]
            pairs[pair_bounds.pair_name(pair)] = sum(
                phase_cost(tuple(sorted(ranks[index] for index in site if index in indices)))
                for site in sites
            )
        results[f"{placement}/{fill}-fill"] = {"entire_packet": entire, "pairs": pairs}
    return results


def main():
    start = time.perf_counter()
    supplied = supplied_checks()
    eye, chart, messages, physical, digits_by_value = trial.load_eyes()
    controls, _ = trial.sample_controls(eye)
    eye_readings = decode_packet(eye, chart, messages, physical, digits_by_value)
    eye_phases = phase_scans(eye, chart)
    series = {}
    selection = {}
    phases = {}
    readings = {"eye": trial.write_readings("direction-eye.txt", eye_readings.items())}
    for arm, packets in controls.items():
        candidates = [decode_packet(packet, chart, messages, physical, digits_by_value)
                      for packet in packets]
        series[arm] = {key: [row[key]["total"] for row in candidates] for key in eye_readings}
        selection[arm] = {key: max(range(len(candidates)), key=lambda i: (series[arm][key][i], -i)) + 1
                          for key in eye_readings}
        readings[arm] = trial.write_readings(f"direction-{arm}.txt", [
            (f"{key} | {arm} {replicate}", candidates[replicate - 1][key])
            for key, replicate in selection[arm].items()
        ])
        phases[arm] = []
        for packet in packets:
            result = phase_scans(packet, chart)
            phases[arm].append({
                key: {"entire_packet": row["entire_packet"], "best_pair": min(row["pairs"].values())}
                for key, row in result.items()
            })
        print(f"Finished {arm}: {time.perf_counter() - start:.2f}s", flush=True)
    receipt = {
        "declarations": [setting_name(setting) for setting in MENU],
        "plant_controls": supplied,
        "eye_palette_counts": {key: row["counts"] for key, row in eye_readings.items()},
        "null_palette_totals": series,
        "selected_replicates": selection,
        "reading_files": readings,
        "eye_phase_bounds": eye_phases,
        "null_phase_bounds": phases,
        "settings_tested": len(MENU) * (1 + sum(map(len, controls.values()))),
        "elapsed_seconds": time.perf_counter() - start,
    }
    (trial.RESULTS / "direction.json").write_text(json.dumps(receipt, indent=2) + "\n",
                                                  encoding="utf-8")


if __name__ == "__main__":
    main()
