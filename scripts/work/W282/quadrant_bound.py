"""Count alphabet contradictions for every order of whole quadrant turns."""

import json
import random
from itertools import combinations, permutations, product
from time import perf_counter

from alphabet_bound import CLOCKS, PALETTES, block_shifts, stepped_shifts
import replay
import trial


SEED = 20261203285
ORDERS = tuple(permutations(range(4)))
PLACEMENTS = ("source", "emission")
PALETTE = PALETTES[-1]
OUTSIDE = tuple(bytes((rank - shift) % 83 not in PALETTE for rank in range(83)) for shift in range(83))


def visits_by_occupancy(size, order):
    quadrant = ((0, 1), (3, 2))
    occupied = [[] for _ in range(4)]
    for cell in range(size):
        row, col = divmod(cell, 4)
        occupied[quadrant[row // 2][col // 2]].append(cell)
    return tuple(cell for corner in order for cell in occupied[corner])


def visits_by_rotation(size, order):
    holes = ((0, 0), (0, 1), (1, 0), (1, 1))
    rotations = []
    for _ in range(4):
        rotations.append(sorted(4 * row + col for row, col in holes if 4 * row + col < size))
        holes = tuple((col, 3 - row) for row, col in holes)
    return tuple(cell for turn in order for cell in rotations[turn])


def lookup_deficit(block, shifts, visits, placement):
    stamps = shifts if placement == "emission" else tuple(shifts[cell] for cell in visits)
    return sum(OUTSIDE[stamp][rank] for stamp, rank in zip(stamps, block))


def direct_deficit(block, shifts, visits, placement):
    # Scatter the ciphertext ranks to their original source sites. When the
    # keyword runs on emissions, scatter its stamps by the same rotation.
    masked = [0] * len(block)
    source_shifts = list(shifts)
    for emission, cell in enumerate(visits):
        masked[cell] = block[emission]
        if placement == "emission":
            source_shifts[cell] = shifts[emission]
    return sum((rank - stamp) % 83 not in PALETTE for rank, stamp in zip(masked, source_shifts))


def calibrate():
    rng = random.Random(SEED)
    route_checks = 0
    for size, order in product(range(1, 17), ORDERS):
        visited = visits_by_occupancy(size, order)
        assert sorted(visited) == list(range(size))
        assert visited == visits_by_rotation(size, order)
        route_checks += 1
    control_count = 0
    for i, (clock, placement) in enumerate(product(CLOCKS, PLACEMENTS)):
        order = ORDERS[i % len(ORDERS)]
        sign, phase, restart = clock
        clock_stamps = tuple(stepped_shifts(63, sign, phase, restart))
        plain = rng.choices(sorted(PALETTE), k=63)
        bad_rank = min(set(range(83)) - PALETTE)
        good_counts, mutated_counts = [], []
        for start in range(0, len(plain), 16):
            source = plain[start:start + 16]
            shifted = clock_stamps[start:start + 16]
            visits = visits_by_rotation(len(source), order)
            stamps = shifted if placement == "emission" else tuple(shifted[cell] for cell in visits)
            body = tuple((source[cell] + stamp) % 83 for cell, stamp in zip(visits, stamps))
            formula_shifts = block_shifts(start, len(body), sign, phase, restart)
            lookup_visit = visits_by_occupancy(len(body), order)
            found = lookup_deficit(body, formula_shifts, lookup_visit, placement)
            assert found == direct_deficit(body, shifted, visits, placement) == 0
            damaged = body[:-1] + ((bad_rank + stamps[-1]) % 83,) if len(source) < 16 else body
            disturbed = lookup_deficit(damaged, formula_shifts, lookup_visit, placement)
            assert disturbed == direct_deficit(damaged, shifted, visits, placement)
            good_counts.append(found)
            mutated_counts.append(disturbed)
        assert sum(good_counts) == 0 and sum(mutated_counts) == 1
        control_count += 1
    return {"orders_by_ragged_length": route_checks, "positive_bodies": control_count,
            "one_cell_mutations": control_count}


def pair_minimum(body_counts):
    pair = sorted(range(len(body_counts)), key=body_counts.__getitem__)[:2]
    result = sum(body_counts[index] for index in pair)
    assert result == min(left + right for left, right in combinations(body_counts, 2))
    return result, pair


def inspect_case(clock, placement, bodies, physical):
    sign, phase, restart = clock
    common_full, common_complete = [], []
    local_full, local_complete = [], []
    strongest = {"deficit": -1}
    checks = 0
    for name, body, independent in zip(trial.NAMES, bodies, physical):
        stepped = tuple(stepped_shifts(len(independent), sign, phase, restart))
        full, complete, local = [], [], []
        for start in range(0, len(body), 16):
            block = body[start:start + 16]
            independent_block = independent[start:start + 16]
            shifts = block_shifts(start, len(block), sign, phase, restart)
            stepped_block = stepped[start:start + 16]
            counts = tuple(
                lookup_deficit(block, shifts, visits_by_occupancy(len(block), order), placement)
                for order in ORDERS
            )
            independent_counts = tuple(
                direct_deficit(independent_block, stepped_block,
                               visits_by_rotation(len(independent_block), order), placement)
                for order in ORDERS
            )
            checks += len(ORDERS)
            assert independent_counts == counts
            if placement == "emission":
                assert len(set(counts)) == 1
            full.append(counts)
            if len(block) == 16:
                complete.append(counts)
            lowest = min(counts)
            local.append(lowest)
            if lowest > strongest["deficit"]:
                strongest = {"body": name, "body_start": start, "deficit": lowest,
                             "rank_stream": block, "stamps": shifts, "order_counts": counts}
        common_full.append(tuple(map(sum, zip(*full))))
        common_complete.append(tuple(map(sum, zip(*complete))))
        local_full.append(sum(local))
        local_complete.append(sum(local[:len(complete)]))
    order_counts = [
        [*pair_minimum(all_body), *pair_minimum(complete_body)]
        for all_body, complete_body in zip(zip(*common_full), zip(*common_complete))
    ]
    return {"sign": sign, "phase": phase, "restart_per_block": restart, "placement": placement,
            "common_order": order_counts, "local_order_full": pair_minimum(local_full),
            "local_order_complete": pair_minimum(local_complete), "strongest_local_witness": strongest,
            "replayed_counts": checks}


def main():
    start_utc, start = trial.now(), perf_counter()
    controls = calibrate()
    panels = trial.load_panels()
    glyphs = tuple(panel[1] for panel in panels)
    chart = tuple(sorted({glyph for body in glyphs for glyph in body}))
    main_map = {glyph: rank for rank, glyph in enumerate(chart)}
    bodies = tuple(tuple(main_map[glyph] for glyph in body) for body in glyphs)
    physical = tuple(
        tuple(chart.index(int(digits, 5)) for _, _, digits in replay.read_physical(rows, layout)[1:])
        for _, _, rows, layout, _ in panels
    )
    cases = [inspect_case(clock, placement, bodies, physical) for clock, placement in product(CLOCKS, PLACEMENTS)]
    summary = {}
    for placement in PLACEMENTS:
        selected = [case for case in cases if case["placement"] == placement]
        summary[placement] = {
            "common_order_full": min(entry[0] for case in selected for entry in case["common_order"]),
            "common_order_complete": min(entry[2] for case in selected for entry in case["common_order"]),
            "local_order_full": min(case["local_order_full"][0] for case in selected),
            "local_order_complete": min(case["local_order_complete"][0] for case in selected),
        }
    note = trial.NOTE.read_text(encoding="utf-8")
    protocol = note.split("### Follow-up 3 — Test the expanded alphabet under whole quadrant turns\n", 1)[1]
    protocol = protocol.split("\n### ", 1)[0].split("\n#### ", 1)[0].split("\n## ", 1)[0]
    receipt = {"start_utc": start_utc, "end_utc": trial.now(), "seconds": round(perf_counter() - start, 6),
               "protocol_sha256": trial.digest(protocol.encode("utf-8")),
               "code": [trial.pin(trial.HERE / name) for name in
                        ("quadrant_bound.py", "alphabet_bound.py", "trial.py", "replay.py")],
               "inputs": [trial.pin(trial.SOURCE), trial.pin(trial.CSV)],
               "seed": SEED, "controls": controls, "profile_size": len(PALETTE), "settings": len(cases) * len(ORDERS),
               "orders": ORDERS, "bodies": trial.NAMES,
               "common_order_fields": ["full_minimum", "full_pair_indices", "complete_minimum", "complete_pair_indices"],
               "independently_replayed_counts": sum(case["replayed_counts"] for case in cases),
               "summary": summary, "cases": cases}
    trial.dump(trial.RESULT / "quadrant_bound.json", receipt)
    print(json.dumps({key: receipt[key] for key in ("start_utc", "end_utc", "seconds", "controls", "summary")}))


if __name__ == "__main__":
    main()
