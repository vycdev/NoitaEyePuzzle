"""Bound out-of-interval source ranks without constructing a glyph chart."""

import json
import random
import time
from itertools import product
from pathlib import Path

import atlas_followup as diagnostic
import trial
from gate import EDITIONS, halves


FIELD = trial.MODULUS
WIDTHS = (30, 40, 50, 60)
PLANT_SEED = 20261203100


def buckets(bodies, offsets):
    observed = [[] for _ in range(FIELD)]
    for body in bodies:
        for glyph, offset in zip(body, offsets):
            observed[glyph].append((-offset) % FIELD)
    return observed


def circular_occupancy(histogram, width):
    current = best = sum(histogram[:width])
    for start in range(1, FIELD):
        current += histogram[(start + width - 1) % FIELD] - histogram[start - 1]
        best = max(best, current)
    return best


def occupancy_by_glyph(bodies, offsets, widths):
    output = []
    for places in buckets(bodies, offsets):
        histogram = [0] * FIELD
        for place in places:
            histogram[place] += 1
        output.append(tuple(circular_occupancy(histogram, width) for width in widths))
    return tuple(output)


def enumerated_occupancy(bodies, offsets, widths):
    # Work in the unnegated mask coordinate. Reflecting an arc preserves its width.
    stops = [[] for _ in range(FIELD)]
    for body in bodies:
        assert len(body) <= len(offsets)
        for t, glyph in enumerate(body):
            stops[glyph].append(offsets[t])
    return tuple(
        tuple(max(sum((stop - start) % FIELD < width for stop in glyph_stops) for start in range(FIELD))
              for width in widths)
        for glyph_stops in stops
    )


def lower_bounds(occupancies, total):
    return tuple(total - sum(counts) for counts in zip(*occupancies))


def control_sources():
    rows = {}
    for language in ("EN", "FI"):
        _, held_out = halves(language)
        body_alphabet = bytes(rank for rank in held_out if rank < 30)
        start = 0
        sample = []
        for length in trial.LENGTHS:
            sample.append(body_alphabet[start:start + length])
            start += length
        assert tuple(map(len, sample)) == trial.LENGTHS
        rows[language] = tuple(sample)
    return rows


def emit(bodies, chart, offsets):
    return tuple(
        tuple(chart[(rank + offset) % FIELD] for rank, offset in zip(body, offsets))
        for body in bodies
    )


def plants(offsets, replay_offsets):
    rng = random.Random(PLANT_SEED)
    entries = []
    for language, source in control_sources().items():
        altered = (bytes(range(71, 83)) + source[0][12:],) + source[1:]
        for setting in product(trial.KEYWORDS, (0, 7, 31, None)):
            chart = rng.sample(range(FIELD), FIELD)
            renamed_chart = rng.sample(range(FIELD), FIELD)
            assert chart != renamed_chart and chart != list(range(FIELD))
            entry = {"edition": language, "setting": diagnostic.setting_label(setting)}
            for label, rows, out_of_range in (("clean", source, 0), ("corrupted", altered, 12)):
                bodies = emit(rows, chart, replay_offsets[setting])
                renamed = emit(rows, renamed_chart, replay_offsets[setting])
                occupancy = occupancy_by_glyph(bodies, offsets[setting], WIDTHS)
                assert occupancy == enumerated_occupancy(bodies, replay_offsets[setting], WIDTHS)
                renamed_occupancy = occupancy_by_glyph(renamed, offsets[setting], WIDTHS)
                assert renamed_occupancy == enumerated_occupancy(renamed, replay_offsets[setting], WIDTHS)
                bounds = lower_bounds(occupancy, sum(trial.LENGTHS))
                assert bounds == lower_bounds(renamed_occupancy, sum(trial.LENGTHS))
                assert 0 <= bounds[0] <= out_of_range
                entry[label] = bounds
            entries.append(entry)
    return entries


def summarize(rows):
    return {
        "minimum_by_width": [min(row["lower_bounds"][i] for row in rows) for i in range(len(WIDTHS))],
        "maximum_by_width": [max(row["lower_bounds"][i] for row in rows) for i in range(len(WIDTHS))],
    }


def main():
    start = trial.utc_now()
    start_clock = time.perf_counter()
    protocol = trial.NOTE.read_text().split("### Follow-up 3", 1)[1].split("## Results", 1)[0]
    bodies, physical, _, initial = diagnostic.inputs()
    length = max(map(len, bodies))
    total = sum(map(len, bodies))
    offsets = {setting: diagnostic.literal_masks(setting, length) for setting in diagnostic.MASK_MENU}
    replay_offsets = {setting: diagnostic.stepped_masks(setting, length) for setting in diagnostic.MASK_MENU}
    controls = plants(offsets, replay_offsets)
    expected_direct = {
        (row["keyword"], {"jump": 0, "late": 31, "straight": None}[row["schedule"]]): row["filler"]
        for row in initial["packets"]["eyes"]
        if row["schedule"] != "late"
    }

    eye = []
    for setting in diagnostic.MASK_MENU:
        occupancy = occupancy_by_glyph(bodies, offsets[setting], WIDTHS)
        assert occupancy == enumerated_occupancy(physical, replay_offsets[setting], WIDTHS)
        bounds = lower_bounds(occupancy, total)
        if setting in expected_direct:
            assert bounds[0] <= expected_direct[setting]
        eye.append({"setting": diagnostic.setting_label(setting), "lower_bounds": bounds})

    nulls = {}
    for label, packet, provenance in trial.generate_nulls(bodies):
        assert provenance == initial["null_provenance"][label]
        rows = []
        for setting in diagnostic.MASK_MENU:
            occupancy = occupancy_by_glyph(packet, offsets[setting], WIDTHS)
            rows.append({
                "setting": diagnostic.setting_label(setting),
                "lower_bounds": lower_bounds(occupancy, total),
            })
        nulls[label] = summarize(rows)
    audit = {
        "started_utc": start,
        "finished_utc": trial.utc_now(),
        "elapsed_seconds": time.perf_counter() - start_clock,
        "protocol_sha256": trial.digest(protocol.encode()),
        "script_sha256": trial.digest(Path(__file__).read_bytes()),
        "seed": PLANT_SEED,
        "edition_sha256": {
            str(path.relative_to(trial.ROOT)): trial.digest(path.read_bytes()) for path in EDITIONS.values()
        },
        "widths": WIDTHS,
        "menu_size": len(diagnostic.MASK_MENU),
        "eyes": eye,
        "eye_summary": summarize(eye),
        "nulls": nulls,
        "plants": controls,
    }
    trial.dump(trial.RESULT / "alphabet_bound.json", audit)
    print(json.dumps({key: audit[key] for key in ("elapsed_seconds", "widths", "eye_summary", "nulls")}, indent=2))


if __name__ == "__main__":
    main()
