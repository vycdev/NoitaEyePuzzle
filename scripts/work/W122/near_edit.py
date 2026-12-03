#!/usr/bin/env python3
"""Exhaust close wrong cribs using their exact eight-body schedule frontiers."""

import itertools
import time
from collections import Counter, defaultdict

import attribution
import model
import oracle
import slots
from run import BULK, ROOT, codes, file_pin, load, save, verified_menu


CAP = 300
FAMILIES = ("one_token", "two_positions", "two_classes")
RANGES = {"EN27": range(122100, 122228), "FI30": range(122300, 122428)}
FRESH = BULK / "near-fresh.json.gz"


def full_track(crib, schedule):
    a, b, depth = schedule
    before = [list(range(model.SIZE))]
    output = []
    for p in crib:
        deck = before[-1].copy()
        card = deck.pop((a * p + b) % model.SIZE)
        output.append(card)
        deck.insert(depth, card)
        before.append(deck)
    return output, before


def transport(trace, before, edits, schedule):
    """Transport baseline slots under a common suffix of positional moves."""
    a, b, depth = schedule
    permutation = list(range(model.SIZE))
    changed_trace = list(trace)
    for i in range(min(edits), len(trace)):
        if i not in edits:
            changed_trace[i] = permutation[trace[i]]
            continue
        read = (a * edits[i] + b) % model.SIZE
        other = [permutation[slot] for slot in before[i]]
        emitted = other.pop(read)
        changed_trace[i] = emitted
        other.insert(depth, emitted)
        permutation = [None] * model.SIZE
        for original, altered in zip(before[i + 1], other):
            permutation[original] = altered
    return changed_trace


def trace_certificate(traces, wire):
    by_slot, by_glyph = {}, {}
    for i, (slot, glyph) in enumerate(zip(itertools.chain(*traces), itertools.chain(*wire))):
        if slot in by_slot and by_slot[slot][0] != glyph:
            return (by_slot[slot][1], i, "slot"), None
        if glyph in by_glyph and by_glyph[glyph][0] != slot:
            return (by_glyph[glyph][1], i, "glyph"), None
        by_slot.setdefault(slot, (glyph, i))
        by_glyph.setdefault(glyph, (slot, i))
    return None, [(slot, glyph, i) for slot, (glyph, i) in by_slot.items()]


def menu_edits(crib_text, crib_codes, n, body):
    row = crib_codes[body]
    open_cells = range(model.FORKS[body] + 1, model.CRIB)
    for pos in open_cells:
        for letter in range(n):
            if letter != row[pos]:
                yield "one_token", {pos: letter}
    for i, j in itertools.combinations(open_cells, 2):
        if row[i] != row[j]:
            yield "two_positions", {i: row[j], j: row[i]}
    for which, a, b in model.swap_choices(crib_text):
        if which == body:
            original = crib_text[body]
            p, q = row[original.index(a)], row[original.index(b)]
            yield "two_classes", {i: q if x == p else p for i, x in enumerate(row) if x in (p, q)}


def tail_condition(body, new_letter, schedule, baseline, wire):
    """Necessary and sufficient condition for a different final read."""
    a, b, _ = schedule
    trace, tape = baseline[body]
    seen = {
        (slot, card)
        for j, ((slots_at_reads, _), row) in enumerate(zip(baseline, wire))
        for cell, (slot, card) in enumerate(zip(slots_at_reads, row))
        if j != body or cell != model.CRIB - 1
    }
    new_slot = tape[-2][(a * new_letter + b) % model.SIZE]
    glyph = wire[body][-1]
    assert trace[-1] != new_slot
    return all(slot != new_slot and card != glyph for slot, card in seen)


def evaluate(packet, answer, menu, frontier, collection, first_witness, began):
    inventory, seed = packet["inventory"], packet["seed"]
    n = len(model.ALPHABETS[inventory])
    plant = menu.index(tuple(answer["schedule"]))
    expected = packet["cribs"]["true"]
    encoded = codes(expected, inventory)
    wire = packet["cipher"]
    counts = {family: Counter() for family in FAMILIES}
    by_clock = {family: defaultdict(Counter) for family in FAMILIES}
    by_body = {family: defaultdict(Counter) for family in FAMILIES}
    deck_witness = [len(indices) for indices in frontier]
    for body, candidates in enumerate(frontier):
        assert plant in candidates
        found = set()
        baselines = {i: [full_track(row, menu[i]) for row in encoded] for i in candidates}
        for family, edits in menu_edits(expected, encoded, n, body):
            if time.process_time() - began >= CAP:
                raise TimeoutError("Near-edit follow-up CPU budget exhausted")
            variant = (family, tuple(sorted(edits.items())))
            assert variant not in found
            found.add(variant)
            changed_codes = [row.copy() for row in encoded]
            for i, p in edits.items():
                changed_codes[body][i] = p
            model.check_tree(changed_codes, clipped=True)
            clock = max(edits) + 1
            counter = counts[family]
            counter["distinct_cribs"] += 1
            by_clock[family][clock]["tested"] += 1
            by_body[family][model.NAMES[body]]["tested"] += 1
            survivors = []
            for index in candidates:
                schedule = menu[index]
                result = slots.scan(changed_codes, wire, schedule, model.SIZE, n)
                assert result == oracle.scan(changed_codes, wire, schedule, model.SIZE)
                baseline = baselines[index]
                traces = [t for t, _ in baseline]
                traces[body] = transport(*baseline[body], edits, schedule)
                assert result == trace_certificate(traces, wire)
                conflict, binding = result
                counter["schedule_checks"] += 1
                if family == "one_token" and clock == model.CRIB and index == plant:
                    condition = tail_condition(body, edits[model.CRIB - 1], schedule, baseline, wire)
                    assert condition == (conflict is None)
                    counter["final_cell_condition_checks"] += 1
                    counter["final_cell_condition_passes"] += condition
                if conflict is None:
                    survivors.append(index)
                    if (collection, family) not in first_witness:
                        first_witness[collection, family] = {
                            "seed": seed, "body": model.NAMES[body], "edits": edits,
                            "schedule": schedule, "binding": binding,
                            "planted_deck_disagreements": sum(answer["deck"][s] != g for s, g, _ in binding)
                            if index == plant else None,
                        }
            if survivors:
                counter["cribs_with_survivor"] += 1
                counter["cribs_with_planted_schedule"] += plant in survivors
                counter["surviving_schedule_count"] += len(survivors)
                by_clock[family][clock]["accepted"] += 1
                by_body[family][model.NAMES[body]]["accepted"] += 1
    return {
        "seed": seed, "inventory": inventory, "cohort": collection,
        "frontier_sizes": deck_witness, "counts": counts, "by_final_clock": by_clock, "by_body": by_body,
    }


def fresh_inputs(menus, began):
    plants, range_draws = [], {}
    for inventory, seeds in RANGES.items():
        verse = model.Verse(inventory)
        kept, drawn = 0, []
        for seed in seeds:
            if time.process_time() - began >= CAP:
                raise TimeoutError("Range-matched preparation exhausted the near-edit cap")
            packet, hold, answer = model.plant_packet(verse, inventory, seed, menus[inventory])
            labels = len({c for row in answer["cipher"] for c in row})
            drawn.append((seed, labels))
            if labels != model.SIZE:
                continue
            plants.append((packet, hold, answer))
            kept += 1
            if kept == 4:
                break
        assert kept == 4, f"Insufficient range-matched plants in {inventory}"
        range_draws[inventory] = drawn
    save(FRESH, plants)
    return plants, range_draws


def main():
    began, wall = time.process_time(), time.monotonic()
    packets = load(BULK / "prefix.json.gz")
    answers = load(BULK / "answers.json.gz")
    frontiers = load(attribution.FRONTIER)
    menus = {inventory: verified_menu(inventory) for inventory in model.SEEDS}
    fresh, range_draws = fresh_inputs(menus, began)
    first_witness, results, fresh_survivors = {}, [], []
    for packet, answer, saved in zip(packets, answers, frontiers):
        assert packet["seed"] == answer["seed"] == saved["seed"]
        row = evaluate(packet, answer, menus[packet["inventory"]], saved["survivors_without_body"],
                       "primary", first_witness, began)
        results.append(row)
    for packet, hold, answer in fresh:
        seed, inventory = packet["seed"], packet["inventory"]
        assert seed == hold["seed"] == answer["seed"]
        menu = menus[inventory]
        plant = menu.index(tuple(answer["schedule"]))
        enc = codes(packet["cribs"]["true"], inventory)
        profile, frontier = attribution.profile(enc, packet["cipher"], menu, plant, None, seed, "true", began)
        assert profile["plant_in_joint"]
        fresh_survivors.append({"seed": seed, "indices": profile["shared_indices"]})
        row = evaluate(packet, answer, menu, frontier, "range_matched", first_witness, began)
        results.append(row)
        print(seed, profile["shared_indices"], flush=True)
    robustness = {
        cohort: {
            family: sum(
                row["cohort"] == cohort and row["counts"][family]["cribs_with_survivor"] > 0
                for row in results
            )
            for family in FAMILIES
        }
        for cohort in ("primary", "range_matched")
    }
    save(ROOT / "results/work/W122/near_edit.json", {
        "counts": results, "range_draws": range_draws, "mismatched_packets": robustness,
        "fresh_prefix_survivors": fresh_survivors,
        "first_witnesses": {f"{cohort}/{family}": record for (cohort, family), record in first_witness.items()},
        "fresh_inputs": file_pin(FRESH), "code": file_pin(ROOT / "scripts/work/W122/near_edit.py"),
        "cpu_seconds": time.process_time() - began, "wall_seconds": time.monotonic() - wall,
    })
    print(robustness)


if __name__ == "__main__":
    main()
