"""Certify a finite anchor schedule against all single-pass column swaps."""

import argparse
from collections import Counter
from itertools import combinations, permutations
import json
from pathlib import Path
import signal
from time import perf_counter

import prefix_and_grid as stencil
import rank_transfer as rank
import redundant_anchors as redundancy


NOTE_SECTION = "## Follow-up 6 as fixed before running"
LENGTHS = rank.LENGTHS[:2]
MENU_SIZE = 2_493_600
EXTRA_LIMIT = 20
STAGE_CAP = 360
DESIGN = rank.BULK / "transposition_design.json"
RESULT = rank.RESULT.with_name("transposition_certificate.json")


def frozen():
    text = rank.NOTE.read_text(encoding="utf-8").split(NOTE_SECTION + "\n", 1)[1]
    return {
        "protocol": rank.digest_json(text.split("\n## ", 1)[0].strip()),
        "script": rank.pin(Path(__file__)),
        "stencil": stencil.frozen(),
        "redundancy_receipt": rank.pin(redundancy.RESULT),
    }


def encode(sites):
    return sum(1 << (pos + (LENGTHS[0] if row else 0)) for row, pos in sites)


def decode(site):
    return (0, site) if site < LENGTHS[0] else (1, site - LENGTHS[0])


def bit_count(bits):
    return bin(bits).count("1")


def bit_sites(bits):
    while bits:
        low_bit = bits & -bits
        yield low_bit.bit_length() - 1
        bits ^= low_bit


def local_views(order, length, shift):
    starts, ends = rank.geometry(length, order)
    left = 0
    first_masks, second_masks, heights = [], [], []
    for stop in ends:
        local_mask = 0
        for middle in range(left, stop):
            local_mask |= 1 << (shift + rank.output_offset(middle, starts))
        first_masks.append(local_mask)
        second_masks.append(((1 << (stop - left)) - 1) << (left + shift))
        heights.append(stop - left)
        left = stop
    return heights, (first_masks, second_masks)


def swap_support(views, pass_index, left, right):
    support = 0
    for heights, masks in views:
        view = masks[pass_index]
        support |= view[left] | view[right]
        if heights[left] != heights[right]:
            support |= sum(view[left + 1:right])
    return support


def swapped(order, left, right):
    changed = list(order)
    changed[left], changed[right] = changed[right], changed[left]
    return tuple(changed)


def tiny_oracle():
    totals = {}
    for width in (2, 3, 4):
        length = width**2
        lengths = (length, length + 1)
        count = 0
        for order in permutations(range(width)):
            views = [local_views(order, n, shift) for n, shift in zip(lengths, (0, length))]
            actual = [rank.literal_forward(n, (order, order)) for n in lengths]
            for left, right in combinations(range(width), 2):
                edited = swapped(order, left, right)
                for pass_index, candidate in enumerate(((edited, order), (order, edited))):
                    alternative = [rank.literal_forward(n, candidate) for n in lengths]
                    support = sum(1 << (pos + shift) for shift, original, changed in
                                  zip((0, length), actual, alternative)
                                  for pos, (a, b) in enumerate(zip(original, changed)) if a != b)
                    assert support == swap_support(views, pass_index, left, right)
                    count += 1
        totals[width] = count
    return totals


def generate():
    base = encode([(row, pos) for row, sites in enumerate(stencil.SITES) for pos in sites])
    previous_sites = rank.read(redundancy.RESULT)["extra_anchors"]
    previous = base | encode(previous_sites)
    oracle = tiny_oracle()
    complete = {}
    needed = set()
    for width in rank.WIDTHS:
        counts = Counter()
        for order in permutations(range(width)):
            views = [local_views(order, n, shift) for n, shift in zip(LENGTHS, (0, LENGTHS[0]))]
            for left, right in combinations(range(width), 2):
                for pass_index in (0, 1):
                    support = swap_support(views, pass_index, left, right)
                    base_distance = bit_count(support & base)
                    prior_distance = bit_count(support & previous)
                    assert base_distance >= 1
                    counts["menu"] += 1
                    counts["base_protected"] += base_distance >= 3
                    counts["previous_protected"] += prior_distance >= 3
                    if base_distance < 3:
                        needed.add((support & ~base, 3 - base_distance))
        complete[width] = dict(counts)
    assert sum(counts["menu"] for counts in complete.values()) == MENU_SIZE

    packing, used = [], 0
    for available, deficit in sorted(needed, key=lambda rule: (bit_count(rule[0]), rule[0], -rule[1])):
        if available & used == 0:
            packing.append((list(decode(pos) for pos in bit_sites(available)), deficit))
            used |= available
    remaining = list(needed)
    chosen, gains = [], []
    for _ in range(EXTRA_LIMIT):
        if not remaining:
            break
        scores = Counter(pos for available, _ in remaining for pos in bit_sites(available))
        site = min(scores, key=lambda option: (-scores[option], option))
        bit = 1 << site
        chosen.append(decode(site))
        gains.append(scores[site])
        remaining = [(available & ~bit, deficit - bool(available & bit))
                     for available, deficit in remaining if deficit > bool(available & bit)]
    rank.write(DESIGN, {
        "frozen": frozen(),
        "oracle": oracle,
        "original_and_previous": complete,
        "constraints": len(needed),
        "selected_sites": chosen,
        "gains": gains,
        "remaining_constraints": len(remaining),
        "lower_bound_packing": packing,
    })
    print(json.dumps({"selected": chosen, "remaining": len(remaining), "constraints": len(needed)}))


def physical_replay(sites_by_schedule):
    all_sites = sorted({tuple(site) for sites in sites_by_schedule.values() for site in sites})
    row_sites = [[pos for row, pos in all_sites if row == length_index] for length_index in range(2)]
    schedule_masks = {name: sum(1 << index for index, site in enumerate(all_sites)
                                if site in sites) for name, sites in sites_by_schedule.items()}
    counts = {}
    for width in rank.WIDTHS:
        totals = Counter()
        models = {order: [bytes(rank.literal_forward(length, (order,))) for length in LENGTHS]
                  for order in permutations(range(width))}
        for order, reads in models.items():
            targets = [tuple(tape[tape[pos]] for pos in sites) for tape, sites in zip(reads, row_sites)]
            for left, right in combinations(range(width), 2):
                after = models[swapped(order, left, right)]
                first_changes = second_changes = 0
                bit = 1
                for original, alternative, sites, expected in zip(reads, after, row_sites, targets):
                    for pos, true_rank in zip(sites, expected):
                        if alternative[original[pos]] != true_rank:
                            first_changes |= bit
                        if original[alternative[pos]] != true_rank:
                            second_changes |= bit
                        bit <<= 1
                totals["menu"] += 2
                for name, mask in schedule_masks.items():
                    totals[name + "_protected"] += ((bit_count(first_changes & mask) >= 3)
                                                    + (bit_count(second_changes & mask) >= 3))
        counts[str(width)] = dict(totals)
    return counts


def grade():
    design = rank.read(DESIGN)
    assert design["frozen"] == frozen()
    prior = rank.read(redundancy.RESULT)
    base = [(row, pos) for row, sites in enumerate(stencil.SITES) for pos in sites]
    schedules = {
        "base": base,
        "previous": base + list(map(tuple, prior["extra_anchors"])),
        "universal": base + list(map(tuple, design["selected_sites"])),
    }
    direct = physical_replay(schedules)
    for width, earlier in design["original_and_previous"].items():
        assert all(direct[width][stat] == count for stat, count in earlier.items())
    certified = all(row["universal_protected"] == row["menu"] for row in direct.values())
    assert certified == (design["remaining_constraints"] == 0)
    rank.write(RESULT, {
        "certified": certified,
        "added_sites": design["selected_sites"],
        "counts": direct,
        "lower_bound": sum(deficit for _, deficit in design["lower_bound_packing"]),
        "design": rank.pin(DESIGN),
        "frozen": design["frozen"],
    })
    print(json.dumps({"certified": certified, "added": len(design["selected_sites"]), "counts": direct}))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    stages = {"generate": generate, "grade": grade}
    parser.add_argument("stage", choices=stages)
    args = parser.parse_args()
    signal.alarm(STAGE_CAP)
    started = perf_counter()
    stages[args.stage]()
    print(f"{args.stage}: {perf_counter() - started:.6f} seconds")
    signal.alarm(0)
