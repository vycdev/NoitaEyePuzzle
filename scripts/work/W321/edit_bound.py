"""Certify the minimum pupil edits required by each fixed W321 route."""

import argparse
import json
import random
import time
from collections import Counter
from itertools import combinations, product

import controls
import replay
from routing import DIGITS, NAMES, PREFIX, PRIMARY, rank, sources, transform
from trial import RESULTS, load_eye, prepare, utc_now, write_json

CAP_SECONDS = 90


def repair(values, route, start):
    invalid = [i for i, rank_value in enumerate(transform(values, route)) if i >= start and rank_value > 82]
    result = list(values)
    used_source_pupils = set()
    frozen_prefix = 0
    for i in invalid:
        raw_pupils = set(zip(route[i], range(3)))
        assert not used_source_pupils & raw_pupils
        used_source_pupils.update(raw_pupils)
        frozen_prefix += all(raw <= PREFIX for raw, _ in raw_pupils)
        assert route[i][0] == i and values[i] // 25 == 3
        neighbors = result[max(1, i - 1):i] + result[i + 1:i + 2]
        low_digits = result[i] % 25
        result[i] = next(25 * lead + low_digits for lead in range(3) if 25 * lead + low_digits not in neighbors)
    assert all(v <= 82 for v in transform(result, route)[start:])
    assert all(v <= 82 for v in result[1:])
    assert all(a != b for a, b in zip(result[1:], result[2:]))
    assert sum(a != b for glyph_a, glyph_b in zip(values, result)
               for a, b in zip(DIGITS[glyph_a], DIGITS[glyph_b])) == len(invalid)
    return result, invalid, frozen_prefix


def brute(values, scatter, max_edits):
    source_digits = [digit for value in values[1:] for digit in DIGITS[value]]
    for edits in range(max_edits + 1):
        for locations in combinations(range(3, len(source_digits)), edits):
            variants = [[d for d in range(5) if d != source_digits[loc]] for loc in locations]
            for substitutes in product(*variants):
                updated = source_digits.copy()
                for loc, s in zip(locations, substitutes):
                    updated[loc] = s
                cipher = [values[0]] + [rank(updated[i:i + 3]) for i in range(0, len(updated), 3)]
                if max(cipher[1:]) > 82 or any(a == b for a, b in zip(cipher[1:], cipher[2:])):
                    continue
                if max(scatter.decode(scatter.geometry.lay_out(cipher))[1:]) <= 82:
                    return edits
    return None


def synthetic(check_time):
    rng = random.Random(controls.MASTER_SEED + 106)
    totals = Counter()
    for _ in range(10000):
        check_time()
        width = rng.randrange(4, 8)
        setting = PRIMARY[rng.randrange(2)]
        geometry = replay.synthetic_geometry((width + 1,))
        route = sources([0] * (width + 1), setting)
        values = [50, 66] + [rng.randrange(75, 83) if rng.randrange(3) == 0 else rng.randrange(75)
                            for _ in range(width - 1)]
        if any(a == b for a, b in zip(values[1:], values[2:])):
            continue
        bad = sum(rank_value > 82 for rank_value in transform(values, route)[1:])
        if bad > 2 or totals[bad] == 16:
            continue
        scatter = replay.Scatter(geometry, False, False, setting.rule)
        result, indices, _ = repair(values, route, setting.start)
        assert result[1] == 66 and len(indices) == bad
        assert brute(values, scatter, bad) == bad
        totals[bad] += 1
        if sum(totals.values()) == 48:
            return dict(sorted(totals.items()))
    raise RuntimeError("Small exact pupil-edit fixtures did not cover all target counts")


def run(controls_only):
    began = time.perf_counter()
    started = utc_now()

    def check_time():
        if time.perf_counter() - began > CAP_SECONDS:
            raise TimeoutError("W321 pupil-edit test exceeded fixed cap")

    small = synthetic(check_time)
    if controls_only:
        print(small)
        return
    eyes, reference = load_eye()
    plans = prepare(reference)
    trial = json.loads((RESULTS / "trial.json").read_text(encoding="utf-8"))
    counts = {}
    for setting in PRIMARY:
        check_time()
        rows = {}
        for name in NAMES:
            route, scatter, _ = plans[setting][name]
            original = eyes[name]
            edited, invalid, immutable = repair(original, route, setting.start)
            assert len(invalid) == trial["eye"][setting.label]["bodies"][name]["invalid"]
            assert edited[:2] == list(original[:2])
            changed = scatter.geometry.lay_out(edited)
            independent = scatter.decode(changed)
            assert independent == transform(edited, route) and max(independent[setting.start:]) <= 82
            assert scatter.encode_ranks(independent) == changed
            rows[name] = {"minimum_pupil_edits": len(invalid), "prefix_only_invalid": immutable}
        counts[setting.label] = rows
    result = {"start_utc": started, "end_utc": utc_now(), "wall_seconds": time.perf_counter() - began,
              "tiny_exhaustive_controls": small, "eye_edit_bounds": counts}
    write_json(RESULTS / "edit_bound.json", result)
    for setting, bodies in counts.items():
        print(setting, sum(b["minimum_pupil_edits"] for b in bodies.values()),
              sum(b["prefix_only_invalid"] for b in bodies.values()))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--controls-only", action="store_true")
    run(parser.parse_args().controls_only)
