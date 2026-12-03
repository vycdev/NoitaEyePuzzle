"""Certify an observable change at each slot of the four-cell pulse."""

from collections import Counter
import random
from time import perf_counter

import replay
import screen
import unit_models


SEEDS = range(826001, 826129)
RUNGS = (48, 64, 96)
LAWS = {"one": 1, "two": 2, "three": 3, "four": 4, "persistent": 40, "silent_fourth": 4, "either": 4}


def shorter_alias(maps, duration):
    extended = maps.copy()
    for offset in range(duration, 4):
        extended[2 + offset] = maps[offset % 2]
    return extended


def finite_alias_check(maps):
    checks = Counter()
    for duration in (1, 2, 3):
        extended = shorter_alias(maps, duration)
        for boundary in screen.BOUNDARIES:
            for interior in range(1, boundary, 2):
                for pos in range(40):
                    short = unit_models.chart_slot(pos, boundary, duration, (2, 4))
                    longer = unit_models.sliced_slots(boundary, 4, (2, 4))[pos]
                    assert maps[short] == extended[longer]
                    checks["alias_letter_coordinate_checks"] += 26
                assert interior < boundary and interior % 2 == 1
                checks["alias_marker_layouts"] += 1
    return checks


def encode(text, recipe, maps, law):
    boundary, interior = (recipe[k] for k in ("boundary", "interior"))
    duration = LAWS[law]
    if law == "silent_fourth":
        maps = shorter_alias(maps, 3)
    direct = []
    for pos, letter in enumerate(text):
        if law == "either" and interior < pos < min(boundary, interior + 5):
            which = pos - interior + 1
        else:
            which = unit_models.chart_slot(pos, boundary, duration, (2, 4))
        direct.append(maps[which][letter])
    direct[interior] = screen.MARKER
    direct.insert(boundary, screen.MARKER)

    slots = unit_models.sliced_slots(boundary, duration, (2, 4))
    if law == "either":
        stop = min(boundary, interior + 5)
        slots[interior + 1:stop] = list(range(2, 2 + stop - interior - 1))
    independent = [maps[slot][letter] for slot, letter in zip(slots, text)]
    independent[interior] = screen.MARKER
    assert direct == independent[:boundary] + [screen.MARKER] + independent[boundary:]
    return direct


def observations(records, count, work):
    maps = [{} for _ in range(6)]
    independent = [set() for _ in range(6)]
    for record in records[:count]:
        aligned, boundary, interior = screen.parse(record)
        plain, printed = record["plain"], record["printed"]
        _, r_boundary = replay.geometry(record)
        for pos in range(interior):
            maps[pos % 2][plain[pos]] = aligned[pos]
        for offset in range(4):
            maps[2 + offset][plain[boundary + offset]] = aligned[boundary + offset]
        before_first_marker = printed.index(screen.MARKER)
        for phase in (0, 1):
            independent[phase].update(zip(plain[phase:before_first_marker:2], printed[phase:before_first_marker:2]))
        for physical in range(r_boundary + 1, r_boundary + 5):
            independent[physical - r_boundary + 1].add((plain[physical - 1], printed[physical]))
        work["replayed_anchor_positions"] += interior + 4
    for chart, pairs in zip(maps, independent):
        assert len(pairs) == len({x for x, _ in pairs}) == len({y for _, y in pairs})
        assert chart == dict(pairs)
    return maps


def evaluate(records, ciphertexts, learned, totals, work):
    seen_change = set()
    central_complete = joint_complete = covered_wrong = interior_seen = 0
    for record, printed in zip(records, ciphertexts):
        _, boundary, interior = screen.parse(record)
        text = record["plain"]
        after = [learned[2 + offset].get(text[boundary + offset]) for offset in range(4)]
        after.append(learned[0].get(text[boundary + 4]))
        interior_end = min(boundary, interior + 5)
        before = [learned[pos % 2].get(text[pos]) for pos in range(interior + 1, interior_end)]
        actual_after = printed[boundary + 1:boundary + 6]
        actual_before = printed[interior + 1:interior_end]
        central_complete += after == actual_after
        joint_complete += after == actual_after and before == actual_before
        covered_wrong += sum(pred is not None and pred != actual for pred, actual in zip(after + before, actual_after + actual_before))
        interior_seen += sum(pred == actual for pred, actual in zip(before, actual_before))
        slot_change = {
            offset for offset in range(4) if (
                after[offset] == actual_after[offset]
                and text[boundary + offset] in learned[offset % 2]
                and learned[offset % 2][text[boundary + offset]] != after[offset]
            )
        }
        seen_change.update(slot_change)

        r_in, r_b = replay.geometry(record)
        assert (r_in, r_b) == (interior, boundary)
        slots = unit_models.sliced_slots(r_b, 4, (2, 4))
        independent = [learned[slot].get(letter) for slot, letter in zip(slots, text)]
        assert independent[r_b:r_b + 5] == after
        assert independent[r_in + 1:min(r_b, r_in + 5)] == before
        comparisons = set()
        for p in range(r_b + 1, r_b + 5):
            pcn = p - 1
            old = learned[pcn & 1].get(text[pcn])
            if old is not None and independent[pcn] == printed[p] and old != printed[p]:
                comparisons.add(pcn - r_b)
        assert slot_change == comparisons
        work["replayed_prediction_positions"] += len(independent)
        work["replayed_slot_contrasts"] += 4
    qualified = joint_complete >= 4 and covered_wrong == 0 and interior_seen > 0 and len(seen_change) == 4
    totals.update({
        "qualifying": qualified, "plain_five_cell_qualifying": central_complete >= 4,
        "joint_coverage_qualifying": joint_complete >= 4, "zero_known_contradictions": covered_wrong == 0,
        "all_slots_witnessed": len(seen_change) == 4, "any_interior_cell_witnessed": interior_seen > 0,
        "central_complete_windows": central_complete, "joint_complete_windows": joint_complete,
        **{f"slot_{slot + 1}_witnessed": slot in seen_change for slot in range(4)},
    })


def run():
    started = perf_counter()
    source = screen.verse()
    table = {count: {law: Counter() for law in LAWS} for count in RUNGS}
    work = Counter()
    for index, seed in enumerate(SEEDS):
        base, recipes = screen.draw(source, seed, 102)
        rng = random.Random(seed ^ 0x24B04)
        others = [dict(zip(screen.LETTERS, rng.sample(range(screen.MARKER), 26))) for _ in range(4)]
        maps = [base[0], others[0], base[1], *others[1:]]
        if index == 0:
            work.update(finite_alias_check(maps))
        texts = [source[r["start"]:r["start"] + 40] for r in recipes]
        for law, duration in LAWS.items():
            ciphertexts = [encode(text, recipe, maps, law) for text, recipe in zip(texts, recipes)]
            if duration < 4:
                alias = shorter_alias(maps, duration)
                assert ciphertexts == [
                    unit_models.encode(text, alias, recipe, 4, (2, 4)) for text, recipe in zip(texts, recipes)
                ]
                work["physical_shorter_alias_examples"] += len(ciphertexts)
            records = [
                screen.expose(text, recipe, printed, train=order >= 6)
                for order, (text, recipe, printed) in enumerate(zip(texts, recipes, ciphertexts))
            ]
            for order, record in enumerate(records):
                assert replay.geometry(record) == (recipes[order]["interior"], recipes[order]["boundary"])
            work["physical_glyphs"] += 41 * len(records)
            for count in RUNGS:
                learned = observations(records[6:], count, work)
                evaluate(records[:6], ciphertexts[:6], learned, table[count][law], work)
    outcomes = {count: {law: row["qualifying"] for law, row in m.items()} for count, m in table.items()}
    passed = [count for count, m in outcomes.items() if m["four"] >= 96 and all(m[law] <= 16 for law in LAWS if law != "four")]
    screen.write(screen.RESULTS / "slot_witness.json", {
        "four_fit_qualifying": outcomes, "target_rungs": passed, "matrix": table, "work_replayed": work,
        "seeds": [SEEDS.start, SEEDS.stop - 1], "training_rungs": RUNGS,
        "runtime_seconds": round(perf_counter() - started, 6), "recipe": "python3 -B scripts/work/W082/slot_witness.py",
    })
    print({"four_fit_qualifying": outcomes, "target_rungs": passed, "audited": dict(work)})


if __name__ == "__main__":
    run()
