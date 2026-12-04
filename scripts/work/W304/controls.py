"""Replay the exact slot-length and stage-conditioned controls."""

import itertools
import json
import random
import time
from collections import Counter

from work.W304 import replay, trial

RESULT = trial.ROOT / "results/work/W304/conditioned_controls.json"
BULK = trial.ROOT / "generated/work_W304/conditioned_outputs.jsonl"


def slot_length_orders(lengths):
    groups = [
        tuple(index for index, observed in enumerate(lengths) if observed == length)
        for length in sorted(set(lengths))
    ]
    orders = []
    for product in itertools.product(*(itertools.permutations(group) for group in groups)):
        order = list(trial.IDENTITY)
        for group, permutation in zip(groups, product):
            for stage, index in zip(group, permutation):
                order[stage] = index
        orders.append(tuple(order))
    assert len(orders) == len(set(orders))
    assert trial.IDENTITY in orders
    return sorted(order for order in orders if order != trial.IDENTITY)


def residue_shuffle(body, rng):
    groups = [range(24 + offset, len(body), trial.PERIOD) for offset in range(trial.PERIOD)]
    for attempt in range(1, 10001):
        candidate = body.copy()
        for positions in groups:
            values = [body[index] for index in positions]
            rng.shuffle(values)
            for index, glyph in zip(positions, values):
                candidate[index] = glyph
        if trial.no_doubles(candidate):
            return candidate, attempt
    raise RuntimeError("Stage-matched body shuffle exhausted its attempts")


def assert_matched(original, shuffled):
    assert len(original) == len(shuffled) and original[:24] == shuffled[:24]
    assert all(
        Counter(original[residue::trial.PERIOD]) == Counter(shuffled[residue::trial.PERIOD])
        for residue in range(trial.PERIOD)
    )
    assert trial.no_doubles(shuffled)


def selected_packet(best, outputs, draw, group):
    for setting, output in outputs.items():
        direction = group(setting)
        head = sum(output["head"])
        if direction not in best or head > best[direction]["head_total"]:
            best[direction] = {"draw": draw, "head_total": head, **output}


def main():
    start = time.perf_counter()
    initial = json.loads(trial.RESULT.read_text(encoding="utf-8"))
    normalized, rings = trial.build_rings()
    titles, alphabet, reference = replay.source_rings(trial.SOURCE)
    assert tuple(titles) == trial.TITLES and alphabet == trial.ALPHABET and reference == rings
    physical = replay.physical_bodies(trial.JSON, trial.CSV, trial.NAMES)
    bodies = [physical[name][1:] for name in trial.NAMES]
    chart = sorted({glyph for body in bodies for glyph in body})
    assert chart == initial["chart"]

    lengths = list(map(len, normalized))
    orders = slot_length_orders(lengths)
    residue_rows, residue_by_setting, residue_runs, residue_best = [], {}, [], {}
    length_rows, length_by_setting, length_runs, length_best = [], {}, [], {}
    invariant_checks = 0
    rng = random.Random(trial.MASTER_SEED)
    assert [rng.getrandbits(64) for _ in range(2 * trial.N_NULL)] == [
        row["seed"] for row in initial["histogram_nulls"] + initial["permuted_title_nulls"]
    ]
    with BULK.open("w", encoding="utf-8") as bulk:
        for draw, order in enumerate(orders, 1):
            assert tuple(sorted(order)) == trial.IDENTITY
            assert [lengths[index] for index in order] == lengths
            outputs = trial.decode_packet(
                bodies, chart, rings, reference, trial.TITLE_MENU, order, f"length_{draw}", bulk,
            )
            selected_packet(length_best, outputs, draw, lambda setting: setting.split("_")[1])
            trial.add_null(length_rows, length_by_setting, length_runs, outputs, draw,
                           {"order": order})

        for draw in range(1, trial.N_NULL + 1):
            seed = rng.getrandbits(64)
            packet_rng = random.Random(seed)
            shuffled, attempts = zip(*(residue_shuffle(body, packet_rng) for body in bodies))
            assert list(shuffled) != bodies
            for original, candidate in zip(bodies, shuffled):
                assert_matched(original, candidate)
            outputs = trial.decode_packet(
                shuffled, chart, rings, reference, trial.MENU, trial.IDENTITY,
                f"residue_{draw}", bulk,
            )
            for setting in trial.MENU:
                if setting.growing:
                    continue
                eye_texts = initial["fixed_eye"][setting.label]["texts"]
                for actual, expected in zip(outputs[setting.label]["texts"], eye_texts):
                    assert Counter(actual) == Counter(expected)
                    invariant_checks += 1
            selected_packet(residue_best, outputs, draw, lambda setting: "all")
            changes = sum(
                a != b for original, candidate in zip(bodies, shuffled)
                for a, b in zip(original, candidate)
            )
            trial.add_null(residue_rows, residue_by_setting, residue_runs, outputs, draw,
                           {"seed": seed, "attempts": attempts, "changed_cells": changes})

    result = {
        "command": "PYTHONPATH=scripts python3 -B -m work.W304.controls",
        "slot_lengths": lengths,
        "length_matched": length_rows,
        "length_matched_read": length_best,
        "length_matched_spans_ge_24": length_runs,
        "stage_histogram_matched": residue_rows,
        "stage_histogram_matched_read": residue_best,
        "stage_histogram_matched_spans_ge_24": residue_runs,
        "fixed_winding_plaintext_histograms_equal": invariant_checks,
        "independently_replayed_bodies": {
            "length_matched": len(length_rows) * len(trial.TITLE_MENU) * len(trial.NAMES),
            "stage_histogram_matched": len(residue_rows) * len(trial.MENU) * len(trial.NAMES),
        },
        "bulk": {"path": str(BULK.relative_to(trial.ROOT)), "bytes": BULK.stat().st_size,
                 "sha256": trial.sha256(BULK)},
        "seconds": time.perf_counter() - start,
    }
    RESULT.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({key: result[key] for key in (
        "length_matched_spans_ge_24", "stage_histogram_matched_spans_ge_24",
        "fixed_winding_plaintext_histograms_equal", "independently_replayed_bodies", "seconds",
    )}))


if __name__ == "__main__":
    main()
