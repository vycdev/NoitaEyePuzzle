"""Compare jump and straight clocks under more tightly matched controls."""

import json
import random
import time
from bisect import bisect_right
from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path
from statistics import median

import alphabet_bound
import atlas_followup as diagnostic
import trial


FIELD = trial.MODULUS
MENU = diagnostic.MASK_MENU
STRAIGHT = tuple(i for i, (_, phase) in enumerate(MENU) if phase is None)
JUMP = tuple(i for i, (_, phase) in enumerate(MENU) if phase is not None)
SEED = 20261203101
RELABEL_NULLS = 999
SUFFIX_NULLS = 399
SWAP_STEPS = 2048
PREFIX = 24
WIDTH = 30


def atlas_inputs(bodies, parents, atlas, offsets, stepped):
    partitions = (atlas[:5], atlas[5:])
    components = tuple(diagnostic.union_components(
        [edge for row in diagnostic.physical_edges(part).values() for edge in row]
    ) for part in partitions)
    replay_groups = tuple(diagnostic.flood_components(part) for part in partitions)
    assert components == replay_groups
    counts = tuple(sum(map(len, groups)) for groups in components)
    cells = tuple({cell for group in groups for cell in group} for groups in components)
    assert not cells[0] & cells[1] and sum(counts) == 363
    coordinates = tuple(sorted(cells[0] | cells[1]))
    lookup = {co: i for i, co in enumerate(coordinates)}
    grouped = tuple(tuple(tuple(lookup[cell] for cell in group) for group in groups)
                    for groups in components)
    independent_groups = tuple(tuple(tuple(lookup[cell] for cell in group) for group in groups)
                               for groups in replay_groups)
    glyphs = tuple(bodies[body][t] for body, t in coordinates)
    replay_glyphs = tuple(parents[body][t] for body, t in coordinates)
    masks = tuple(tuple(offset[t] for _, t in coordinates) for offset in offsets)
    replay_masks = tuple(tuple(offset[t] for _, t in coordinates) for offset in stepped)
    return counts, glyphs, grouped, masks, replay_glyphs, independent_groups, replay_masks


def component_edits(ranks, groups):
    errors = 0
    for group in groups:
        values = tuple(ranks[i] for i in group)
        errors += len(values) - max(map(values.count, values))
    return errors


def atlas_costs(values, groups, masks, cost_function):
    scores = []
    for mask in masks:
        adjusted = diagnostic.correct(values, mask)
        scores.append(tuple(cost_function(adjusted, fold) for fold in groups))
    return scores


def selections(costs):
    folds = []
    for train in (0, 1):
        test = 1 - train
        jump = min(JUMP, key=lambda i: costs[i][train])
        straight = min(STRAIGHT, key=lambda i: costs[i][train])
        heldout_jump, heldout_straight = costs[jump][test], costs[straight][test]
        folds.append({
            "train": train + 1,
            "jump": diagnostic.setting_label(MENU[jump]),
            "straight": diagnostic.setting_label(MENU[straight]),
            "train_costs": [costs[jump][train], costs[straight][train]],
            "test_costs": [heldout_jump, heldout_straight],
            "gain": heldout_straight - heldout_jump,
        })
    return {
        "folds": folds,
        "gain": sum(fold["gain"] for fold in folds),
        "pooled_min": min(map(sum, costs)),
    }


def relabeling(groups, rng):
    mapping = list(range(FIELD))
    for group in groups:
        labels = group.copy()
        rng.shuffle(labels)
        for glyph, label in zip(group, labels):
            mapping[glyph] = label
    return mapping


def inclusive_tail(value, reference, lower=False):
    reference = tuple(reference)
    extreme = sum(other <= value if lower else other >= value for other in reference)
    return [1 + extreme, 1 + len(reference)]


def transfer_plants(groups, masks, seed):
    rng = random.Random(seed)
    plants = []
    for candidates in (JUMP, STRAIGHT):
        for _ in range(24):
            planted = rng.choice(candidates)
            mask = masks[planted]
            ranks = [None] * len(mask)
            for fold in groups:
                for group in fold:
                    rank = rng.randrange(FIELD)
                    for i in group:
                        ranks[i] = rank
            assert None not in ranks
            order = rng.sample(range(len(ranks)), len(ranks))
            corruptions = [rng.randrange(1, FIELD) for _ in ranks]
            report = {"setting": diagnostic.setting_label(MENU[planted]), "doses": []}
            for count in (0, len(ranks) // 10, len(ranks) * 3 // 10):
                perturbed = ranks.copy()
                for i in order[:count]:
                    perturbed[i] = (perturbed[i] + corruptions[i]) % FIELD
                glyphs = tuple((rank + offset) % FIELD for rank, offset in zip(perturbed, mask))
                costs = atlas_costs(glyphs, groups, masks, component_edits)
                assert 0 <= sum(costs[planted]) <= count
                dose = selections(costs)
                dose["corruptions"] = count
                dose["planted_cost"] = sum(costs[planted])
                report["doses"].append(dose)
            plants.append(report)
    return plants


def atlas_check(bodies, parents, atlas, offsets, stepped, seeds):
    counts, glyphs, groups, masks, physical_glyphs, replay_groups, replay_masks = atlas_inputs(
        bodies, parents, atlas, offsets, stepped
    )
    plant_cases = transfer_plants(groups, replay_masks, seeds[4])
    original = atlas_costs(glyphs, groups, masks, component_edits)
    assert original == atlas_costs(physical_glyphs, replay_groups, replay_masks, diagnostic.enumerated_cost)
    selected = selections(original)
    histogram = Counter(glyph for body in bodies for glyph in body)
    equal_count = defaultdict(list)
    movable = [glyph for glyph in range(FIELD) if glyph != 66]
    for glyph in movable:
        equal_count[histogram[glyph]].append(glyph)
    nulls = {}
    arms = (("all_except_66", [movable]), ("equal_frequency", [equal_count[n] for n in sorted(equal_count)]))
    for seed, (name, pools) in zip(seeds, arms):
        rng = random.Random(seed)
        metrics = []
        for draw in range(RELABEL_NULLS):
            labels = relabeling(pools, rng)
            assert labels[66] == 66 and len(set(labels)) == FIELD
            if name == "equal_frequency":
                assert all(histogram[labels[glyph]] == histogram[glyph] for glyph in range(FIELD))
            values = tuple(labels[glyph] for glyph in glyphs)
            costs = atlas_costs(values, groups, masks, component_edits)
            if draw < 9:
                replay_values = tuple(labels[glyph] for glyph in physical_glyphs)
                replay = atlas_costs(replay_values, replay_groups, replay_masks, diagnostic.enumerated_cost)
                assert costs == replay
            null = selections(costs)
            metrics.append([null["gain"], null["pooled_min"]])
        nulls[name] = {
            "draws": metrics,
            "gain_upper_tail": inclusive_tail(selected["gain"], (gain for gain, _ in metrics)),
            "pooled_lower_tail": inclusive_tail(selected["pooled_min"], (pooled for _, pooled in metrics), lower=True),
        }
    return {
        "fold_cells": counts,
        "equal_frequency_class_sizes": {size: len(group) for size, group in sorted(equal_count.items())},
        "eye": selected,
        "per_mask_training_costs": dict(zip(map(diagnostic.setting_label, MENU), original)),
        "relabeled_nulls": nulls,
        "plants": plant_cases,
    }


def starts_by_glyph(bodies):
    times = [[] for _ in range(FIELD)]
    for body in bodies:
        for t, glyph in enumerate(body):
            times[glyph].append(t)
    return times


def width_bound(groups, masks):
    bound = 0
    for group in groups:
        if not group:
            continue
        ordered = sorted(masks[t] for t in group)
        wrapped = ordered + [stop + FIELD for stop in ordered]
        covered = max(bisect_right(wrapped, start + WIDTH - 1, i) - i
                      for i, start in enumerate(ordered))
        bound += len(group) - covered
    return bound


def alphabet_scores(packet, offsets, replay=None):
    groups = starts_by_glyph(packet)
    costs = [width_bound(groups, mask) for mask in offsets]
    if replay is not None:
        total = sum(map(len, packet))
        for cost, mask in zip(costs, replay):
            occupancy = alphabet_bound.occupancy_by_glyph(packet, mask, (WIDTH,))
            assert cost == alphabet_bound.lower_bounds(occupancy, total)[0]
    return costs


def support_gains(costs):
    jump = min(costs[i] for i in JUMP)
    straight = min(costs[i] for i in STRAIGHT)
    return [straight - jump, jump, straight]


def frozen_euler(bodies, rng):
    packet = []
    for body in bodies:
        tail_rng = random.Random(rng.getrandbits(256))
        tail = trial.euler_draw(body[PREFIX - 1:], tail_rng)
        result = body[:PREFIX - 1] + tuple(tail)
        assert trial.same_trail(body, result)
        packet.append(result)
    return tuple(packet)


def column_blocks(bodies):
    by_active = defaultdict(list)
    for t in range(PREFIX, max(map(len, bodies))):
        using = tuple(i for i, body in enumerate(bodies) if len(body) > t)
        by_active[using].append(t)
    return tuple(by_active.items())


def column_counts(bodies, blocks):
    return tuple(Counter(tuple(bodies[i][t] for i in active) for t in positions)
                 for active, positions in blocks)


def column_walk(bodies, proposals, rng):
    packet = [list(body) for body in bodies]
    accepts = 0
    for _ in range(SWAP_STEPS):
        left, right, active, edges = rng.choice(proposals)
        for i in active:
            row = packet[i]
            row[left], row[right] = row[right], row[left]
        if all(packet[i][t] != packet[i][t + 1]
               for i in active for t in edges if t + 1 < len(packet[i])):
            accepts += 1
        else:
            for i in active:
                row = packet[i]
                row[left], row[right] = row[right], row[left]
    return tuple(map(tuple, packet)), accepts


def alphabet_check(bodies, parents, offsets, stepped, seeds):
    scores = alphabet_scores(bodies, offsets, replay=stepped)
    assert scores == alphabet_scores(parents, stepped)
    initial = json.loads((trial.RESULT / "alphabet_bound.json").read_text())
    assert scores == [row["lower_bounds"][0] for row in initial["eyes"]]
    eye = support_gains(scores)
    blocks = column_blocks(bodies)
    proposals = [
        (a, b, active, tuple(sorted({a - 1, a, b - 1, b})))
        for active, positions in blocks for a, b in combinations(positions, 2)
    ]
    expected_columns = column_counts(bodies, blocks)
    expected_counts = tuple(Counter(body) for body in bodies)
    arms = {}
    for seed, arm in zip(seeds[2:4], ("prefix_euler", "column_walk")):
        rng = random.Random(seed)
        data, accepts = [], []
        for draw in range(SUFFIX_NULLS):
            if arm == "prefix_euler":
                packet = frozen_euler(bodies, rng)
            else:
                packet, acceptance = column_walk(bodies, proposals, rng)
                accepts.append(acceptance)
                assert column_counts(packet, blocks) == expected_columns
            assert all(body[:PREFIX] == shuffled[:PREFIX] for body, shuffled in zip(bodies, packet))
            assert all(trial.no_doubles(body) for body in packet)
            assert tuple(map(Counter, packet)) == expected_counts
            changes = sum(a != b for base, shuffled in zip(bodies, packet) for a, b in zip(base, shuffled))
            assert changes > 0
            null_costs = alphabet_scores(packet, offsets, replay=stepped if draw < 3 else None)
            data.append(support_gains(null_costs) + [changes])
        arms[arm] = {
            "draws_gain_jump_straight_changes": data,
            "gain_upper_tail": inclusive_tail(eye[0], (gain for gain, _, _, _ in data)),
            "jump_lower_tail": inclusive_tail(eye[1], (jump for _, jump, _, _ in data), lower=True),
            "movement_min_median_max": [min(row[3] for row in data), median(row[3] for row in data),
                                       max(row[3] for row in data)],
            "swap_acceptances": accepts,
        }
    return {
        "eye_gain_jump_straight": eye,
        "column_block_sizes": [len(positions) for _, positions in blocks],
        "admissible_swap_proposals": len(proposals),
        "nulls": arms,
    }


def main():
    start = trial.utc_now()
    tic = time.perf_counter()
    protocol = trial.NOTE.read_text().split("### Follow-up 4", 1)[1].split("## Limits", 1)[0].split(
        "#### Follow-up 4 results", 1
    )[0]
    bodies, parents, atlas, _ = diagnostic.inputs()
    maximum = max(map(len, bodies))
    offsets = tuple(diagnostic.literal_masks(setting, maximum) for setting in MENU)
    stepped = tuple(diagnostic.stepped_masks(setting, maximum) for setting in MENU)
    assert offsets == stepped
    rng = random.Random(SEED)
    seeds = [rng.getrandbits(64) for _ in range(5)]
    records = {}
    for name, run in (("atlas", lambda: atlas_check(bodies, parents, atlas, offsets, stepped, seeds)),
                      ("alphabet", lambda: alphabet_check(bodies, parents, offsets, stepped, seeds))):
        tick = time.perf_counter()
        records[name] = run()
        records[name]["elapsed_seconds"] = time.perf_counter() - tick
        print(f"{name} controls completed after {time.perf_counter() - tic:.3f}s", flush=True)
    audit = {
        "started_utc": start,
        "finished_utc": trial.utc_now(),
        "elapsed_seconds": time.perf_counter() - tic,
        "protocol_sha256": trial.digest(protocol.encode()),
        "script_sha256": trial.digest(Path(__file__).read_bytes()),
        "seed": SEED,
        "child_seeds": [str(seed) for seed in seeds],
        **records,
    }
    trial.dump(trial.RESULT / "baseline_followup.json", audit)
    print(json.dumps({
        "elapsed_seconds": audit["elapsed_seconds"],
        "atlas_eye": audit["atlas"]["eye"],
        "alphabet_eye_gain_jump_straight": audit["alphabet"]["eye_gain_jump_straight"],
        "atlas_gain_tails": {name: row["gain_upper_tail"]
                             for name, row in audit["atlas"]["relabeled_nulls"].items()},
        "alphabet_gain_tails": {name: row["gain_upper_tail"]
                                for name, row in audit["alphabet"]["nulls"].items()},
    }, indent=2))


if __name__ == "__main__":
    main()
