"""Calibrate the minimum palette-cost rank over all W175 interrupted-clock arms."""

from bisect import bisect_right
from collections import Counter
import json
import random
import time

import interrupted_alphabet as palette
import screen
import source
from euler_controls import draw

CALIBRATION = 64
EVALUATION = 199
CAP = 600
SEED = screen.SEED + 1000
HISTORICAL = ("teeth", -1, 54, "arbitrary")


def packets(eyes, shuffle, seed):
    rng = random.Random(seed)
    codes = [rng.getrandbits(64) for _ in range(CALIBRATION + EVALUATION)]
    samples = [shuffle(eyes, code) for code in codes]
    assert len({tuple(map(tuple, packet)) for packet in samples}) == len(codes)
    return codes, samples


def all_totals(menu, plain, display, eyes, samples, initial, deadline):
    by_name = {symbol: rank for rank, symbol in enumerate(display)}

    def display_ranks(packet):
        return [[by_name[value] for value in raw[1:]] for raw in packet]

    eye = display_ranks(eyes)
    sets = {kind: [display_ranks(sample) for sample in members] for kind, members in samples.items()}
    output = []
    for name, schedule, sign, weights in menu:
        offsets = palette.cycle_displacements(schedule, screen.WIDTH, sign)
        masks = palette.ranked_masks(offsets, screen.WIDTH)
        for repertoire in palette.ALPHABETS:
            allowed = {plain.index(char) for char in repertoire}
            valid = palette.acceptance_masks(allowed, masks)
            for law in palette.MODES:
                key = name, sign, len(repertoire), law
                marker = palette.mode_trigger(plain, law)

                def compute(packet):
                    return [palette.bit_minimum(body, valid, masks, law, marker, len(offsets), palette.LAYER)
                            for body in packet]

                eye_minima = compute(eye)
                assert eye_minima == initial[key]
                cost = {"setting": key, "eye": sum(eye_minima)}
                for kind, population in sets.items():
                    totals = []
                    for i, sample in enumerate(population):
                        if time.process_time() >= deadline:
                            return output, {"arm": key, "null": kind, "draw_index": i + 1}
                        minima = compute(sample)
                        if key == HISTORICAL and CALIBRATION <= i < CALIBRATION + 3:
                            independent_steps = palette.physical_steps(weights)
                            exact = [palette.scalar_minimum(body, allowed, independent_steps,
                                                            screen.WIDTH, sign, law, marker)
                                     for body in sample]
                            assert minima == [min(n, palette.LAYER + 1) for n in exact]
                        totals.append(sum(minima))
                    cost[kind] = totals
                output.append(cost)
    return output, None


def calibrate(rows, kind):
    calibration = [row[kind][:CALIBRATION] for row in rows]
    ordered = [sorted(totals) for totals in calibration]

    def by_rank(column):
        direct = [1 + sum(cal <= value for cal in base) for base, value in zip(calibration, column)]
        assert direct == [bisect_right(base, value) + 1 for base, value in zip(ordered, column)]
        return direct

    eye = by_rank([row["eye"] for row in rows])
    evaluation = [by_rank(col) for col in zip(*(row[kind][CALIBRATION:] for row in rows))]
    assert len(evaluation) == EVALUATION and len(eye) == 48
    best = min(eye)
    extremes = [min(arm_ranks) for arm_ranks in evaluation]
    inclusive_count = sum(rank <= best for rank in extremes)
    assert inclusive_count == bisect_right(sorted(extremes), best)
    target_index = next(i for i, row in enumerate(rows) if row["setting"] == HISTORICAL)
    historic_null = [row[kind][CALIBRATION:] for row in rows if row["setting"] == HISTORICAL][0]
    return {
        "eye_minimum_calibration_rank": [best, CALIBRATION + 1],
        "minimum_driven_by": [row["setting"] for row, rank in zip(rows, eye) if rank == best],
        "minimum_rank_histogram_in_evaluation": sorted(Counter(extremes).items()),
        "whole_menu_rank": [inclusive_count + 1, EVALUATION + 1],
        "historical_calibration_rank": [eye[target_index], CALIBRATION + 1],
        "historical_arm_count_at_or_below_eye_cost": sum(
            val <= rows[target_index]["eye"] for val in historic_null),
        "historical_arm_null_range": [min(historic_null), max(historic_null)],
        "historical_eye_cost": rows[target_index]["eye"],
    }


def run():
    start, tick = screen.START(), screen.STOP()
    deadline = time.process_time() + CAP
    note = screen.NOTE.read_bytes().split(b"### Follow-up 13 protocol", 1)[1]
    definition = note.split(b"\n### ", 1)[0].split(b"\n## ", 1)[0].strip()
    literal = json.loads((screen.RESULTS / "literal.json").read_bytes())
    weighted = json.loads((screen.RESULTS / "weighted_eye.json").read_bytes())
    earlier = (screen.RESULTS / "interrupted_alphabet.json").read_bytes()
    previous = json.loads(earlier)
    initial = {
        (row["schedule"], row["sign"], row["palette"], row["law"]):
            [min(n, palette.LAYER + 1) for n in row["packets"][0]["scalar_exact_minima"]]
        for row in previous["results"]
    }
    assert len(initial) == 48
    schedule = tuple(weighted["schedule"])
    menu = [(name, tuple(steps), sign, weights)
            for name, steps, weights in (("notches", literal["gaps"], None),
                                         ("teeth", schedule, source.fine_weights(schedule)))
            for sign in (1, -1)]
    eyes, _, glyphs, _, inputs = screen.read_inputs()
    histogram = lambda packet, seed: screen.precedent.shuffle_packet(packet, seed)[0]
    samples = {}
    seed_lists = {}
    for kind, sampler, seed in (("histogram", histogram, SEED), ("bigram", draw, SEED + 1)):
        numbers, samples[kind] = packets(eyes, sampler, seed)
        seed_lists[kind] = numbers
    plain, display = screen.charts(glyphs)
    rows, capped = all_totals(menu, plain, display, eyes, samples, initial, deadline)
    calibrated = {}
    if capped is None:
        assert len(rows) == 48
        calibrated = {kind: calibrate(rows, kind) for kind in samples}
    result = {
        "command": "python3 -B scripts/work/W175/palette_nulls.py",
        "start": start, "end": screen.START(), "elapsed_seconds": screen.STOP() - tick,
        "protocol": screen.precedent.pin(definition), "inputs": inputs,
        "eye_cost_receipt": screen.precedent.pin(earlier), "cpu_cap": CAP,
        "calibration_count": CALIBRATION, "evaluation_count": EVALUATION, "packet_seeds": seed_lists,
        "eye_menu_size": 48, "complete_arms": len(rows), "first_unfinished": capped,
        "historical_target": HISTORICAL, "calibrated": calibrated, "results": rows,
        "retained": bool(calibrated) and all(
            rank["whole_menu_rank"][0] <= 2 and HISTORICAL in rank["minimum_driven_by"]
            for rank in calibrated.values()),
    }
    print(json.dumps(screen.precedent.write_json(screen.RESULTS / "palette_nulls.json", result)))


if __name__ == "__main__":
    run()
