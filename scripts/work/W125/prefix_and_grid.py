"""Reconstruct both ragged column orders from a fixed exact 20-rank stencil."""

import argparse
from bisect import bisect_right
from collections import Counter
from itertools import accumulate, combinations, product
import json
from math import isqrt
from pathlib import Path
from random import Random
import signal
from time import perf_counter

import competing_orders as competing
import rank_transfer as rank


NOTE_SECTION = "## Follow-up 4 as fixed before running"
SITES = (tuple(range(13)), tuple(range(14, 99, 14)))
ARMS = (*rank.ARMS, "near")
SEED = 20261203155000
STAGE_CAP = 180
PACKET = rank.BULK / "prefix_grid_packet.json"
PREDICTIONS = rank.BULK / "prefix_grid_predictions.json"
SEAL = rank.BULK / "prefix_grid_seal.json"
RESULT = rank.RESULT.with_name("prefix_and_grid.json")


def frozen():
    text = rank.NOTE.read_text(encoding="utf-8").split(NOTE_SECTION + "\n", 1)[1]
    return {
        "protocol": rank.digest_json(text.split("\n## ", 1)[0].strip()),
        "script": rank.pin(Path(__file__)),
        "competing": rank.pin(Path(competing.__file__)),
        "primary": rank.protocol_pins(),
    }


def signature(orders):
    maps = [rank.literal_forward(length, orders) for length in rank.LENGTHS[:2]]
    return tuple(tuple(tape[pos] for pos in sites) for tape, sites in zip(maps, SITES))


def exact_decode(sketch):
    head, grid = sketch
    counts = Counter(diff for diff in rank.differences(head) if diff > 0)
    modes = [diff for diff, count in counts.items() if count >= 2]
    if len(modes) != 1:
        return None
    stride = modes[0]
    first = ()
    if stride in rank.WIDTHS:
        width = stride
        lead = head[0]
        middle = grid
    else:
        width = isqrt(stride)
        if width not in rank.WIDTHS or width**2 != stride:
            return None
        seen = tuple(dict.fromkeys(source % width for source in head))
        if len(seen) < width - 1:
            return None
        first = seen + tuple(sorted(set(range(width)) - set(seen)))
        starts_head, _ = rank.geometry(rank.LENGTHS[0], first)
        starts_grid, _ = rank.geometry(rank.LENGTHS[1], first)
        lead = rank.output_offset(head[0], starts_head)
        middle = tuple(rank.output_offset(source, starts_grid) for source in grid)
    if lead >= width:
        return None
    starts = {lead: 0}
    for position, offset in zip(SITES[1], middle):
        row, column = divmod(offset, width)
        start = position - row
        if start < 0 or starts.get(column, start) != start:
            return None
        starts[column] = start
    if len(starts) < width - 1 or len(starts.values()) != len(set(starts.values())):
        return None
    second = tuple(sorted(starts, key=starts.get)) + tuple(sorted(set(range(width)) - starts.keys()))
    model = (first, second) if first else (second,)
    return model if signature(model) == tuple(map(tuple, sketch)) else None


def allowed_signatures(sketch):
    for fixed in product(*(options for row in sketch for options in row)):
        yield fixed[:len(SITES[0])], fixed[len(SITES[0]):]


def masked_decode(sketch):
    return sorted({model for fixed in allowed_signatures(sketch)
                   if (model := exact_decode(fixed)) is not None})


def random_masks(sketch, seed):
    rng = Random(seed)
    masked = [[[source] for source in row] for row in sketch]
    for length, values in zip(rank.LENGTHS, masked):
        position = rng.randrange(len(values))
        source = values[position][0]
        pool = list(range(source)) + list(range(source + 1, length))
        values[position].extend(rng.sample(pool, 2))
        values[position].sort()
    return masked


def near_witness(first, sketch):
    candidates = []
    for pass_index, (left, right) in product((0, 1), combinations(range(len(first)), 2)):
        edited = list(first)
        edited[left], edited[right] = edited[right], edited[left]
        model = (edited, first) if pass_index == 0 else (first, edited)
        other = signature(model)
        diff = [(row, pos) for row in range(len(SITES)) for pos in range(len(SITES[row]))
                if sketch[row][pos] != other[row][pos]]
        candidates.append((len(diff), pass_index, left, right, diff, other, model))
    return min(candidates)


def adverse_mask(sketch, other, differences):
    changed = differences.copy()
    for row in range(len(SITES)):
        for pos in range(len(SITES[row])):
            if len(changed) < 2 and (row, pos) not in changed:
                changed.append((row, pos))
    masked = [[[source] for source in sources] for sources in sketch]
    for row, pos in changed:
        choices = {sketch[row][pos], other[row][pos]}
        for source in range(rank.LENGTHS[row]):
            if len(choices) == 3:
                break
            choices.add(source)
        masked[row][pos] = sorted(choices)
    return masked


def build_packets():
    packets, truth = [], []
    for case, width in enumerate((5,) * 16 + (6,) * 16 + (7,) * 16 + (8,) * 16, start=1):
        seed = SEED + 100 * case
        first = Random(seed + 1).sample(range(width), width)
        independent = Random(seed + 2).sample(range(width), width)
        near = first.copy()
        slot = Random(seed + 3).randrange(width - 1)
        near[slot], near[slot + 1] = near[slot + 1], near[slot]
        for arm_index, (arm, orders) in enumerate(zip(ARMS, ((first, first), (first, independent),
                                                            (first,), (first, near)))):
            sketch = signature(orders)
            packet = {"case": case, "arm": arm, "exact": sketch,
                      "random_mask": random_masks(sketch, seed + 20 + arm_index)}
            expected = {"orders": orders, "forward": rank.literal_forward(rank.LENGTHS[-1], orders)}
            if arm == "reused":
                distance, pass_index, left, right, locations, rival, model = near_witness(first, sketch)
                expected["minimum_distance"] = distance
                expected["closest_neighbor"] = {"orders": model, "pass": pass_index + 1,
                                                "swap_slots": (left, right), "differences": locations}
                if distance <= 2:
                    packet["adverse_mask"] = adverse_mask(sketch, rival, locations)
            packets.append(packet)
            truth.append(expected)
    return packets, truth


def generate():
    packets, truth = build_packets()
    rank.write(PACKET, {"frozen": frozen(), "packets": packets, "truth": rank.digest_json(truth)})


def fit():
    book = rank.read(PACKET)
    assert book["frozen"] == frozen()
    fitted = []
    for packet in book["packets"]:
        exact = exact_decode(packet["exact"])
        models = {
            "exact": [exact] if exact else [],
            "random_mask": masked_decode(packet["random_mask"]),
        }
        if "adverse_mask" in packet:
            models["adverse_mask"] = masked_decode(packet["adverse_mask"])
        fitted.append(models)
    rank.write(PREDICTIONS, fitted)
    rank.write(SEAL, {"packet": rank.pin(PACKET), "models": rank.pin(PREDICTIONS)})


def height_patterns(length, width):
    base, rest = divmod(length, width)
    for long_slots in combinations(range(width), rest):
        yield tuple(base + (index in long_slots) for index in range(width))


def geometry_oracle():
    totals = {}
    first_length, second_length = rank.LENGTHS[:2]
    for width in rank.WIDTHS:
        count_head = count_grid = 0
        floor = first_length // width
        assert floor > width and len(SITES[0]) <= 2 * floor
        assert min(len(SITES[0]), floor) - width >= 2
        for heights in height_patterns(first_length, width):
            ends = list(accumulate(heights))
            for first_second_col in range(width):
                second_height = (first_length + width - 1 - first_second_col) // width
                touched = {bisect_right(ends, width * site + first_second_col)
                           for site in SITES[0] if site < second_height}
                assert set(range(width - 1)) <= touched
                count_head += 1
        for heights in height_patterns(second_length, width):
            cuts = [0, *accumulate(heights)]
            assert all(any(start <= site < end for site in SITES[1])
                       for start, end in zip(cuts[1:-2], cuts[2:-1]))
            count_grid += 1
        totals[width] = {"head_patterns_and_first_columns": count_head, "grid_patterns": count_grid}
    return totals


def physical_signature(model):
    pattern = []
    for length, sites in zip(rank.LENGTHS, SITES):
        # Send position tags back through a literal inverse grid, then read the
        # source rank carrying each tag. This route does not use forward decoding.
        inverse = rank.literal_inverse(length, model)
        source_for_position = {position: source for source, position in enumerate(inverse)}
        pattern.append([source_for_position[site] for site in sites])
    return pattern


def grade_models(models, expected, sketch, masked):
    correct = list(expected["orders"]) in models
    assert correct
    width = len(expected["orders"][0])
    target = expected["forward"]
    keys = Counter()
    exact_maps = 0
    reused = []
    for model in models:
        keys[competing.model_kind(model)] += 1
        physically_observed = physical_signature(model)
        if masked:
            assert all(source in possibilities for row, options in zip(physically_observed, sketch)
                       for source, possibilities in zip(row, options))
        else:
            assert physically_observed == sketch
        forward = rank.literal_forward(rank.LENGTHS[-1], model)
        inverse = rank.literal_inverse(rank.LENGTHS[-1], model)
        assert rank.arithmetic_maps(rank.LENGTHS[-1], model) == (forward, inverse)
        assert [inverse[source] for source in forward] == list(range(rank.LENGTHS[-1]))
        exact_maps += forward == target
        if competing.model_kind(model) == "reused":
            reused.append({"order": model[0], "forward": forward})
    heldout = rank.grade_menu(reused, target, width, list(range(rank.LENGTHS[-1] - 1)))
    return {
        "keys": len(models),
        "classes": dict(keys),
        "maps_exact": exact_maps,
        "reused_qualified": heldout["qualified"],
    }


def canonical(models):
    return [tuple(map(tuple, model)) for model in models]


def grade():
    book = rank.read(PACKET)
    assert book["frozen"] == frozen()
    seal = rank.read(SEAL)
    assert seal == {"packet": rank.pin(PACKET), "models": rank.pin(PREDICTIONS)}
    selections = rank.read(PREDICTIONS)
    seed_packets, truth = build_packets()
    assert rank.digest_json(seed_packets) == rank.digest_json(book["packets"])
    assert rank.digest_json(truth) == book["truth"]
    packets = book["packets"]
    assert len(packets) == len(selections) == len(truth) == 256
    geometry = geometry_oracle()

    exact_replay_ids = [index for index, packet in enumerate(packets) if (packet["case"] - 1) % 16 < 4]
    replay_packets = [{"anchors": packets[index]["exact"]} for index in exact_replay_ids]
    masked_ids = [0, 4 * (49 - 1) + 3]
    replay_packets.extend({"anchors": sketch} for index in masked_ids
                          for sketch in allowed_signatures(packets[index]["random_mask"]))
    replay = competing.reverse_search(replay_packets, rank.WIDTHS, rank.LENGTHS[:2], SITES)
    assert replay[:len(exact_replay_ids)] == [canonical(selections[index]["exact"])
                                             for index in exact_replay_ids]
    for num, index in enumerate(masked_ids):
        start = len(exact_replay_ids) + 9 * num
        all_models = sorted({model for matches in replay[start:start + 9] for model in matches})
        assert all_models == canonical(selections[index]["random_mask"])

    cases = []
    for packet, expected, fit_models in zip(packets, truth, selections):
        row = {"case": packet["case"], "arm": packet["arm"], "width": len(expected["orders"][0]),
               "orders": expected["orders"],
               "exact": grade_models(fit_models["exact"], expected, packet["exact"], False),
               "random_mask": grade_models(fit_models["random_mask"], expected, packet["random_mask"], True)}
        assert row["exact"]["keys"] == row["exact"]["maps_exact"] == 1
        if packet["arm"] == "reused":
            row["transposition_minimum_distance"] = expected["minimum_distance"]
            row["closest_neighbor"] = expected["closest_neighbor"]
            if "adverse_mask" in packet:
                assert len(fit_models["adverse_mask"]) >= 2
                rival = expected["closest_neighbor"]["orders"]
                assert tuple(map(tuple, rival)) in canonical(fit_models["adverse_mask"])
                row["adverse_mask"] = grade_models(fit_models["adverse_mask"], expected,
                                                  packet["adverse_mask"], True)
                row["adverse_mask_options"] = packet["adverse_mask"]
        cases.append(row)
    summary = {}
    for arm in ARMS:
        rows = [row for row in cases if row["arm"] == arm]
        summary[arm] = {
            "exact": len(rows),
            "random_keys_unique": sum(row["random_mask"]["keys"] == 1 for row in rows),
            "random_class_unique": sum(len(row["random_mask"]["classes"]) == 1 for row in rows),
            "random_reused_qualified": sum(row["random_mask"]["reused_qualified"] for row in rows),
        }
    adverse = Counter(row["transposition_minimum_distance"] for row in cases if row["arm"] == "reused")
    rank.write(RESULT, {
        "counts": summary,
        "transposition_minimum_distances": dict(sorted(adverse.items())),
        "adverse_class_ambiguity": sum(len(row["adverse_mask"]["classes"]) > 1
                                       for row in cases if "adverse_mask" in row),
        "adverse_reused_qualified": sum(row["adverse_mask"]["reused_qualified"]
                                        for row in cases if "adverse_mask" in row),
        "geometry_oracle": geometry,
        "expanded_replay_packets": len(replay_packets),
        "predictions": seal,
        "cases": cases,
        "pins": book["frozen"],
    })
    print(json.dumps({"counts": summary, "transposition_minimum_distances": adverse,
                      "expanded_replay_packets": len(replay_packets)}))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    stages = {"generate": generate, "fit": fit, "grade": grade}
    parser.add_argument("stage", choices=stages)
    args = parser.parse_args()
    signal.alarm(STAGE_CAP)
    started = perf_counter()
    stages[args.stage]()
    print(f"{args.stage}: {perf_counter() - started:.6f} seconds")
    signal.alarm(0)


if __name__ == "__main__":
    main()
