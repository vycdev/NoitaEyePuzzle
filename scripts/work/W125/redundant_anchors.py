"""Use exact Hamming neighborhoods to test rank-anchor redundancy."""

import argparse
from collections import Counter
from itertools import permutations, product
import json
from pathlib import Path
from random import Random
import signal
from time import perf_counter

import competing_orders as competing
import prefix_and_grid as stencil
import rank_transfer as rank


NOTE_SECTION = "## Follow-up 5 as fixed before running"
CALIBRATION = rank.BULK / "redundancy_calibration.json"
VALIDATION = rank.BULK / "redundancy_validation.json"
RESULT = rank.RESULT.with_name("redundant_anchors.json")
EXTRA_LIMIT = 8
SEED = 20261203155400
STAGE_CAP = 360


def frozen():
    text = rank.NOTE.read_text(encoding="utf-8").split(NOTE_SECTION + "\n", 1)[1]
    return {
        "protocol": rank.digest_json(text.split("\n## ", 1)[0].strip()),
        "script": rank.pin(Path(__file__)),
        "stencil": stencil.frozen(),
    }


def options_with_two_errors(masks, universe):
    exact = one = two = universe
    for matches in masks:
        if matches:
            two, one, exact = (two & matches) | one, (one & matches) | exact, exact & matches
        else:
            two, one, exact = one, exact, 0
        if not two:
            return
    while two:
        low_bit = two & -two
        yield low_bit.bit_length() - 1
        two ^= low_bit


def neighborhood(sketches, widths, lengths, sites, enumerate_second):
    results = [set() for _ in sketches]
    for width in widths:
        orders = list(permutations(range(width)))
        tables = competing.start_index(orders, lengths)
        universe = (1 << len(orders)) - 1
        contacts = [competing.exact_contacts({"anchors": sketch}, width, sites) for sketch in sketches]
        for entry, models in zip(contacts, results):
            constraints = (table.get((column, pos - row), 0)
                           for row_contacts, table in zip(entry, tables)
                           for pos, row, column in row_contacts)
            models.update((orders[index],) for index in options_with_two_errors(constraints, universe))
        for known in orders:
            if enumerate_second:
                geometries = [rank.geometry(length, known)[1] for length in lengths]
                middle = [[rank.input_rank(pos, known, ends) for pos in positions]
                          for positions, ends in zip(sites, geometries)]
                for entry, models in zip(contacts, results):
                    constraints = (table.get((column, offset - row), 0)
                                   for row_contacts, offsets, table in zip(entry, middle, tables)
                                   for (_, row, column), offset in zip(row_contacts, offsets))
                    models.update((orders[index], known)
                                  for index in options_with_two_errors(constraints, universe))
            else:
                first_starts = [rank.geometry(length, known)[0] for length in lengths]
                for entry, models in zip(contacts, results):
                    def constraints():
                        for row_contacts, starts, table in zip(entry, first_starts, tables):
                            for pos, row, col in row_contacts:
                                middle_row, middle_col = divmod(starts[col] + row, width)
                                yield table.get((middle_col, pos - middle_row), 0)

                    models.update((known, orders[index])
                                  for index in options_with_two_errors(constraints(), universe))
    return [sorted(models) for models in results]


def tiny_oracle():
    checked = {}
    for width in (2, 3, 4):
        lengths = (2 * width + 1, 3 * width + 2)
        sites = tuple((0, 1, length // 2, length - 1) for length in lengths)
        identity = tuple(range(width))
        reverse = identity[::-1]
        plants = [(identity,), (reverse, reverse), (identity, reverse)]
        orders = list(permutations(range(width)))
        models = [(order,) for order in orders] + list(product(orders, repeat=2))

        def compact(model):
            tapes = [rank.literal_forward(length, model) for length in lengths]
            return tuple(tuple(tape[pos] for pos in positions) for tape, positions in zip(tapes, sites))

        sketches = [compact(plant) for plant in plants]
        expected = [sorted(model for model in models if hamming(compact(model), sketch) <= 2)
                    for sketch in sketches]
        for enumerate_second in (True, False):
            found = neighborhood(sketches, (width,), lengths, sites, enumerate_second)
            assert found == expected
        checked[width] = {"models": len(models), "sketches": len(sketches)}
    return checked


def hamming(left, right):
    return sum(a != b for row_left, row_right in zip(left, right) for a, b in zip(row_left, row_right))


def classify(orders, extra=()):
    sketches = [stencil.signature(model) for model in orders]
    models = neighborhood(sketches, rank.WIDTHS, rank.LENGTHS[:2], stencil.SITES, True)
    replayed = neighborhood(sketches, rank.WIDTHS, rank.LENGTHS[:2], stencil.SITES, False)
    assert models == replayed
    found = []
    for plant, signature, rivals in zip(orders, sketches, models):
        kind = competing.model_kind(plant)
        plant_maps = [rank.literal_forward(length, plant) for length in rank.LENGTHS[:2]]
        assert tuple(map(tuple, plant)) in rivals
        rows = []
        for model in rivals:
            tapes = [rank.literal_forward(length, model) for length in rank.LENGTHS[:2]]
            ranks = [[tape[pos] for pos in sites] for tape, sites in zip(tapes, stencil.SITES)]
            distance = hamming(ranks, signature)
            assert distance <= 2
            differences = [(row, pos) for row, (left, right) in enumerate(zip(plant_maps, tapes))
                           for pos, (a, b) in enumerate(zip(left, right)) if a != b]
            after = distance + sum((row, pos) in differences for row, pos in extra)
            if after <= 2:
                forward, inverse = rank.arithmetic_maps(rank.LENGTHS[-1], model)
                assert forward == rank.literal_forward(rank.LENGTHS[-1], model)
                assert inverse == rank.literal_inverse(rank.LENGTHS[-1], model)
                assert [inverse[source] for source in forward] == list(range(rank.LENGTHS[-1]))
            rows.append({"model": model, "class": competing.model_kind(model), "base": distance,
                         "augmented": after, "differences": differences})
        found.append({"plant": plant, "class": kind, "width": len(plant[0]), "rows": rows})
    return found


def calibrate():
    receipt = rank.read(stencil.RESULT)
    assert receipt["pins"] == stencil.frozen()
    plants = [row["orders"] for row in receipt["cases"]
              if row["arm"] == "reused" and (row["case"] - 1) % 16 < 4]
    assert len(plants) == 16
    verified = tiny_oracle()
    rows = classify(plants)
    gaps = [[3 - rival["base"], set(rival["differences"])] for row in rows
            for rival in row["rows"] if rival["class"] != row["class"]]
    candidates = {(row, pos) for row, length in enumerate(rank.LENGTHS[:2])
                  for pos in range(length) if pos not in stencil.SITES[row]}
    selected, gains = [], []
    for _ in range(EXTRA_LIMIT):
        scores = Counter(pos for deficit, sites in gaps if deficit > 0 for pos in sites & candidates)
        if not scores:
            break
        chosen = min(scores, key=lambda pos: (-scores[pos], pos))
        gains.append(scores[chosen])
        selected.append(chosen)
        candidates.remove(chosen)
        for gap in gaps:
            if chosen in gap[1]:
                gap[0] -= 1
    rank.write(CALIBRATION, {
        "frozen": frozen(),
        "stencil_receipt": rank.pin(stencil.RESULT),
        "oracle": verified,
        "cross_class_rivals": len(gaps),
        "rivals_remaining": sum(deficit > 0 for deficit, _ in gaps),
        "selected": selected,
        "gains": gains,
        "cases": rows,
    })
    print(json.dumps({"selected": selected, "gains": gains, "rivals_remaining":
                      sum(deficit > 0 for deficit, _ in gaps)}))


def validate():
    calibration = rank.read(CALIBRATION)
    assert calibration["frozen"] == frozen()
    assert calibration["stencil_receipt"] == rank.pin(stencil.RESULT)
    before = rank.pin(CALIBRATION)
    extra = list(map(tuple, calibration["selected"]))
    plants = []
    for case, width in enumerate((5,) * 8 + (6,) * 8 + (7,) * 8 + (8,) * 8, start=1):
        seed = SEED + 100 * case
        first = Random(seed + 1).sample(range(width), width)
        near = first.copy()
        slot = Random(seed + 3).randrange(width - 1)
        near[slot], near[slot + 1] = near[slot + 1], near[slot]
        plants.extend(((first, first), (first, near)))
    rows = classify(plants, extra)
    assert rank.pin(CALIBRATION) == before
    rank.write(VALIDATION, {"calibration": before, "cases": rows})
    counts = {}
    for model_class in ("reused", "distinct"):
        subset = [row for row in rows if row["class"] == model_class]
        assert len(subset) == 32
        counts[model_class] = {}
        for mode in ("base", "augmented"):
            nearby = [[rival for rival in row["rows"] if rival[mode] <= 2] for row in subset]
            counts[model_class][mode] = {
                "class_robust": sum(all(rival["class"] == model_class for rival in models) for models in nearby),
                "key_robust": sum(len(models) == 1 for models in nearby),
                "cross_class_rivals": sum(rival["class"] != model_class for models in nearby for rival in models),
                "widths_with_cross_class_rivals": dict(Counter(row["width"] for row, models in zip(subset, nearby)
                                                              if any(m["class"] != model_class for m in models))),
            }
    qualified = all(row["augmented"]["class_robust"] >= 28 for row in counts.values())
    rank.write(RESULT, {
        "qualified": qualified, "counts": counts, "extra_anchors": extra,
        "selector": {key: calibration[key] for key in ("cross_class_rivals", "rivals_remaining", "gains", "oracle")},
        "calibration": before, "validation": rank.pin(VALIDATION), "frozen": frozen(),
    })
    print(json.dumps({"qualified": qualified, "counts": counts}))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    stages = {"calibrate": calibrate, "validate": validate}
    parser.add_argument("stage", choices=stages)
    args = parser.parse_args()
    signal.alarm(STAGE_CAP)
    started = perf_counter()
    stages[args.stage]()
    print(f"{args.stage}: {perf_counter() - started:.6f} seconds")
    signal.alarm(0)
