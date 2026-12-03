#!/usr/bin/env python3
"""Attribute schedule rejection to within-body or shared-deck constraints."""

import time
from itertools import combinations

import model
import oracle
from run import BULK, ROOT, codes, file_pin, load, save, verified_menu


DEPTHS = (2, 5, 9, 20, 24)
FRONTIER = BULK / "leave-one-out.json.gz"
ARMS = (*model.ARMS, "split_reset")
CAP = 300


def local_track(crib, wire, deck_size, schedule):
    a, b, depth = schedule
    tape = list(range(deck_size))
    slot_glyph, glyph_slot = {}, {}
    events = []
    for i, (p, glyph) in enumerate(zip(crib, wire)):
        slot = tape.pop((a * p + b) % deck_size)
        if slot_glyph.get(slot, glyph) != glyph or glyph_slot.get(glyph, slot) != slot:
            return i, events
        if slot not in slot_glyph:
            events.append((i, slot, glyph))
            slot_glyph[slot] = glyph
            glyph_slot[glyph] = slot
        tape.insert(depth, slot)
    return len(crib), events


def joint_depth(tracks):
    upper = min(length for length, _ in tracks)
    events = sorted(event for _, row in tracks for event in row if event[0] < upper)
    slots, glyphs = {}, {}
    for i, slot, glyph in events:
        if slots.get(slot, glyph) != glyph or glyphs.get(glyph, slot) != slot:
            return i
        slots[slot], glyphs[glyph] = glyph, slot
    return upper


def add_subsets(tracks, index, subsets, frontiers):
    """A subset fits iff each unary map and every map pair is consistent."""
    valid = [i for i, (length, _) in enumerate(tracks) if length == model.CRIB]
    compatible = [0] * len(tracks)
    maps = {}
    for i in valid:
        events = tracks[i][1]
        maps[i] = ({s: g for _, s, g in events}, {g: s for _, s, g in events})
    for i, j in combinations(valid, 2):
        js, jg = maps[j]
        if all(js.get(s, g) == g and jg.get(g, s) == s for s, g in maps[i][0].items()):
            compatible[j] |= 1 << i
    live = [0]
    for j in valid:
        bit = 1 << j
        live.extend([mask | bit for mask in live if mask & compatible[j] == mask])
    for mask in live[1:]:
        subsets[mask] += 1
        if mask in frontiers:
            frontiers[mask].append(index)


def reset_control(cipher, seed):
    altered, maps = [], []
    for i, (row, fork) in enumerate(zip(cipher, model.FORKS)):
        fixed = set(row[:fork + 1])
        others = [g for g in range(model.SIZE) if g not in fixed]
        shuffled = others.copy()
        model.stream(seed, f"split-reset:{i}").shuffle(shuffled)
        mapping = {**{g: g for g in fixed}, **dict(zip(others, shuffled))}
        maps.append(mapping)
        altered.append([mapping[g] for g in row])
    model.check_tree(altered)
    return altered, maps


def profile(cribs, wire, menu, correct, expected, seed, arm, began):
    shared = [0] * len(DEPTHS)
    separate = [0] * len(DEPTHS)
    independent, joint = [], []
    num_bodies = len(cribs)
    final = (1 << num_bodies) - 1
    subset_counts = [0] * (1 << num_bodies)
    frontiers = {final ^ (1 << i): [] for i in range(num_bodies)}
    sample = set(model.stream(seed, f"depth-check:{arm}").sample(range(len(menu)), 32))
    decks_checks = 0
    for index, schedule in enumerate(menu):
        if index % 256 == 0 and time.process_time() - began >= CAP:
            raise TimeoutError("Attribution menu cap exhausted")
        tracks = [local_track(crib, row, model.SIZE, schedule) for crib, row in zip(cribs, wire)]
        local = min(length for length, _ in tracks)
        combined = joint_depth(tracks)
        for i, d in enumerate(DEPTHS):
            separate[i] += local >= d
            shared[i] += combined >= d
        if local == model.CRIB:
            independent.append(index)
            # Every candidate which could survive with a separate deck gets
            # the full independent joint check, including the reset control.
            fits = oracle.scan(cribs, wire, schedule, model.SIZE)[0] is None
            assert fits == (combined == model.CRIB)
            decks_checks += 1
        if combined == model.CRIB:
            joint.append(index)
        if arm == "true":
            add_subsets(tracks, index, subset_counts, frontiers)
        if index in sample or index == correct:
            for d in DEPTHS:
                short_cribs = [row[:d] for row in cribs]
                short_wire = [row[:d] for row in wire]
                fits = oracle.scan(short_cribs, short_wire, schedule, model.SIZE)[0] is None
                assert fits == (combined >= d)
                for (length, _), crib, observed in zip(tracks, short_cribs, short_wire):
                    fits = oracle.scan([crib], [observed], schedule, model.SIZE)[0] is None
                    assert fits == (length >= d)
    if expected is not None:
        assert joint == expected

    record = {
        "shared_curve": shared,
        "separate_curve": separate,
        "shared_indices": joint,
        "separate_indices": independent,
        "joint_rechecks": decks_checks,
        "plant_in_separate": correct in independent,
        "plant_in_joint": correct in joint,
    }
    if arm == "true":
        assert subset_counts[final] == len(joint)
        target = len(joint)
        assert target > 0
        minima = []
        smallest = min(bin(mask).count("1") for mask in range(1, final + 1) if subset_counts[mask] == target)
        for mask in range(1, final + 1):
            if subset_counts[mask] == target and bin(mask).count("1") == smallest:
                minima.append([name for i, name in enumerate(model.NAMES) if mask & (1 << i)])
        record["minimum_body_subsets"] = minima
        record["single_body_counts"] = [subset_counts[1 << i] for i in range(num_bodies)]
        for omitted in range(num_bodies):
            mask = final ^ (1 << omitted)
            indexes = [i for i in range(num_bodies) if i != omitted]
            remaining_cribs = [cribs[i] for i in indexes]
            remaining_wire = [wire[i] for i in indexes]
            for i in frontiers[mask]:
                assert oracle.scan(remaining_cribs, remaining_wire, menu[i], model.SIZE)[0] is None
        record["leave_one_out_sizes"] = [len(frontiers[final ^ (1 << i)]) for i in range(num_bodies)]
    return record, [frontiers[final ^ (1 << i)] for i in range(num_bodies)]


def main():
    began, wall = time.process_time(), time.monotonic()
    packets = load(BULK / "prefix.json.gz")
    answers = load(BULK / "answers.json.gz")
    primary = load(ROOT / "results/work/W122/primary.json")
    menus = {inventory: verified_menu(inventory) for inventory in model.SEEDS}
    out, frontiers = [], []
    for packet, expected, scored in zip(packets, answers, primary["packets"]):
        seed, inventory, wire = packet["seed"], packet["inventory"], packet["cipher"]
        menu = menus[inventory]
        assert seed == expected["seed"] == scored["seed"]
        plant = scored["plant_index"]
        split_cipher, remaps = reset_control(expected["cipher"], seed)
        for body, wire_full, remap in zip(codes(expected["bodies"], inventory), split_cipher, remaps):
            permuted_deck = [remap[g] for g in expected["deck"]]
            assert oracle.trace(body, permuted_deck, menu[plant])[0] == wire_full
        result = {"seed": seed, "inventory": inventory, "arms": {}}
        for arm in ARMS:
            is_reset = arm == "split_reset"
            arm_cipher = [row[:model.CRIB] for row in split_cipher] if is_reset else wire
            arm_crib = codes(packet["cribs"]["true" if is_reset else arm], inventory)
            prior = None if is_reset else scored["arms"][arm]["survivor_indices"]
            rec, leave_out = profile(arm_crib, arm_cipher, menu, plant, prior, seed, arm, began)
            if arm == "true":
                frontiers.append({"seed": seed, "survivors_without_body": leave_out})
            if is_reset:
                parent = result["arms"]["true"]
                assert rec["separate_indices"] == parent["separate_indices"]
                assert rec["separate_curve"] == parent["separate_curve"] and rec["plant_in_separate"]
                rec["wire_cells_renamed"] = sum(
                    x != y for old, new in zip(wire, arm_cipher) for x, y in zip(old, new)
                )
            result["arms"][arm] = rec
        print(seed, [(arm, row["separate_curve"][-1], row["shared_curve"][-1])
                     for arm, row in result["arms"].items()], flush=True)
        out.append(result)
    save(FRONTIER, frontiers)
    reset_survivors = sum(bool(row["arms"]["split_reset"]["shared_indices"]) for row in out)
    save(ROOT / "results/work/W122/attribution.json", {
        "depths": DEPTHS, "packets": out, "split_reset_common_survivors": reset_survivors,
        "split_reset_control_pass": reset_survivors <= 1, "frontiers": file_pin(FRONTIER),
        "cpu_seconds": time.process_time() - began, "wall_seconds": time.monotonic() - wall,
        "code": file_pin(ROOT / "scripts/work/W122/attribution.py"),
    })


if __name__ == "__main__":
    main()
