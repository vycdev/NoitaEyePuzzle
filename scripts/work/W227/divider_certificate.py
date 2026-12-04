"""Common divider feasibility bounds, independent of signs, ends and pair phase."""

import itertools
import json
from time import perf_counter

import oriented
import relations
import screen

D = relations.D
UNARY_COUNT = 75
PRIMARY = sum(1 << (D * i + i) for i in range(UNARY_COUNT))
SPLIT = ((1 << UNARY_COUNT) - 1) * sum(1 << (D * i) for i in range(UNARY_COUNT))
MENUS = {"primary": PRIMARY, "split": SPLIT, "relation": relations.UNIVERSE}


def columns(packet, flags):
    return [[relations.MASKS[face][glyph] for face, glyph in zip(side, body)]
            for body, side in zip(packet, flags)]


def bits(mask):
    return bin(mask).count("1")


def feasible(seq, cap, universe):
    remaining = universe
    for i, decision in enumerate(seq):
        if i >= 1:
            remaining &= ~(seq[i - 1] & decision)
        if i >= cap:
            hit = 0
            for value in seq[i - cap:i + 1]:
                hit |= value
            remaining &= hit
        if not remaining:
            return remaining
    return remaining


def jointly(masks, universe):
    for mask in masks:
        universe &= mask
    return universe


def prefix_witness(columns_by_body, universe):
    remaining = universe
    for i in range(max(map(len, columns_by_body))):
        for seq in columns_by_body:
            if i >= len(seq):
                continue
            if i >= 1:
                remaining &= ~(seq[i - 1] & seq[i])
            if i >= 4:
                remaining &= (seq[i - 4] | seq[i - 3] | seq[i - 2] | seq[i - 1] | seq[i])
        if not remaining:
            return i + 1
    return None


def smallest_panel_sets(by_body, universe):
    for n in range(1, len(by_body) + 1):
        solutions = []
        for batch in itertools.combinations(range(len(by_body)), n):
            if not jointly([by_body[index] for index in batch], universe):
                solutions.append(batch)
        if solutions:
            return solutions
    return []


def full_sheet(observed, universe):
    cap_counts = []
    panel_masks = None
    for cap in range(1, 9):
        individual = [feasible(seq, cap, universe) for seq in observed]
        cap_counts.append(bits(jointly(individual, universe)))
        if cap == 4:
            panel_masks = individual
    assert panel_masks is not None
    return {"divider_menu_size": bits(universe), "joint_counts_by_max_run_1_through_8": cap_counts,
            "cap_4_panel_counts": [bits(mask) for mask in panel_masks],
            "cap_4_smallest_obstructing_panels": smallest_panel_sets(panel_masks, universe),
            "cap_4_first_common_prefix_length": prefix_witness(observed, universe)}


def main():
    before = perf_counter()
    bodies, faces = screen.eye_input()
    observed = columns(bodies, faces)
    result = {}
    for name, mask in MENUS.items():
        target = full_sheet(observed, mask)
        seed = screen.NULL_SEED if name == "primary" else oriented.ORIENTED_NULL_SEED
        restricted = None if name == "primary" else faces
        controls = []
        for packet, draws in screen.shuffles(bodies, seed, screen.NULL_COUNT, restricted):
            controls.append({"earliest": prefix_witness(columns(packet, faces), mask),
                             "sha": screen.compact_sha([list(body) for body in packet]), "draws": draws})
        first = target["cap_4_first_common_prefix_length"]
        tail = None if first is None else [1 + sum(row["earliest"] is not None and row["earliest"] <= first
                                                   for row in controls), 1 + len(controls)]
        result[name] = {"eye": target, "nulls": controls, "prefix_lower_tail": tail}
    result["seconds"] = perf_counter() - before
    screen.dump(screen.RESULTS / "divider_certificate.json", result)
    print(json.dumps({name: {"eye": row["eye"], "prefix_lower_tail": row["prefix_lower_tail"]}
                      for name, row in result.items() if name != "seconds"}))


if __name__ == "__main__":
    main()
