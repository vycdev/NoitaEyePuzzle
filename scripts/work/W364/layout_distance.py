"""Compare the two 56-cell grid layouts by their exact relaxed edit distance."""

import json
import random
from collections import Counter
from time import perf_counter

from placement import PROTECTED, filler, residues, shared_offsets_witness
from replay import SLOTS, physical_bodies
from screen import CAP, LENGTHS, MARKER, MODULUS, NULL_COUNT, ORDER, OUT, ROUNDS
from screen import SEED, TARGET, WIDTH, no_doubles, read_eye_bodies, suffix_shuffle
from work.W306.sampling import euler_reorder


LAYOUTS = ("round_major", "slot_major")
SLAB = ROUNDS * WIDTH


def layout_cells(layout):
    if layout == "round_major":
        return tuple(tuple(WIDTH * r + j for j in range(WIDTH)) for r in range(ROUNDS))
    return tuple(tuple(ROUNDS * j + r for j in range(WIDTH)) for r in range(ROUNDS))


CELLS = {layout: layout_cells(layout) for layout in LAYOUTS}


def distance(body, start, cells):
    e_counts = Counter((body[start + w[6]] - body[start + w[1]]) % MODULUS for w in cells)
    d_counts = Counter((body[start + w[7]] - body[start + w[2]]) % MODULUS for w in cells)
    return 2 * ROUNDS - max(e_counts.values()) - max(d_counts.values())


def panel_costs(body, layout):
    return [distance(body, start, CELLS[layout]) for start in range(1, len(body) - SLAB + 1)]


def score(packet):
    rankings = []
    for layout in LAYOUTS:
        minima = []
        for body in packet:
            costs = panel_costs(body, layout)
            best = min(costs)
            minima.append({"distance": best, "first_start": costs.index(best) + 1,
                           "tied_starts": costs.count(best)})
        sixth = sorted(row["distance"] for row in minima)[TARGET - 1]
        rankings.append({"layout": layout, "sixth_lowest": sixth, "panel_minima": minima})
    return min(row["sixth_lowest"] for row in rankings), rankings


def independent_words(slab, layout):
    if layout == "round_major":
        return [slab[i:i + 8] for i in range(0, 56, 8)]
    return list(zip(*(slab[i:i + 7] for i in range(0, 56, 7))))


def pairwise_cost(words):
    highest = []
    for early, late in ((1, 6), (2, 7)):
        same = [sum((word[late] + other[early] - word[early] - other[late]) % 83 == 0
                    for other in words) for word in words]
        highest.append(max(same))
    return sum(7 - frequency for frequency in highest)


def verify_eye(physical, csv, result):
    comparisons = 0
    for layout, receipt in zip(LAYOUTS, result):
        independent_minima = []
        for panel, body in enumerate(physical):
            costs = []
            for raw_end in range(58, len(body) + 2):
                # The raw slab is [raw_end - 56, raw_end), with raw index 0 omitted.
                body_start = raw_end - 57
                body_end = raw_end - 1
                slab = body[body_start:body_end]
                assert len(slab) == 56
                assert slab == csv[panel][body_start:body_end]
                words = independent_words(slab, layout)
                costs.append(pairwise_cost(words))
                comparisons += 1
            assert costs == panel_costs(csv[panel], layout)
            minimum = min(costs)
            row = receipt["panel_minima"][panel]
            assert row == {"distance": minimum, "first_start": costs.index(minimum) + 1,
                           "tied_starts": costs.count(minimum)}
            independent_minima.append(minimum)
        assert receipt["sixth_lowest"] == sorted(independent_minima)[5]
    return comparisons


def carrier(length, layout, dose, rng):
    cells = CELLS[layout]
    for draw in range(1, CAP + 1):
        start = rng.randrange(1, length - SLAB + 1)
        shifts = [rng.randrange(MODULUS) for _ in range(WIDTH)]
        e_step, d_step = residues(shifts)
        if e_step == d_step:
            continue
        slab = [None] * SLAB
        for word_cells in cells:
            chart = rng.sample(range(MODULUS), 6)
            for slot, i in enumerate(word_cells):
                slab[i] = (chart[SLOTS[slot]] + shifts[slot]) % MODULUS
        clean = [MARKER, *filler(start - 1, rng, MARKER), *slab,
                 *filler(length - start - SLAB, rng, slab[-1])]
        if not no_doubles(clean):
            continue
        damaged = clean.copy()
        altered = []
        for k, round_no in enumerate(rng.sample(range(ROUNDS), dose)):
            slot = 6 + (k % 2)
            at = start + cells[round_no][slot]
            forbidden = set(damaged[at - 1:at + 2])
            damaged[at] = rng.choice([rank for rank in range(MODULUS) if rank not in forbidden])
            altered.append(at)
        assert no_doubles(damaged)
        return clean, damaged, start, altered, draw
    raise RuntimeError("Layout distance carrier draw cap")


def controls():
    rng = random.Random(SEED + 300)
    records = []
    for layout in LAYOUTS:
        for dose in range(4):
            for _ in range(3):
                panels = []
                for length in LENGTHS:
                    clean, damaged, start, altered, draw = carrier(length, layout, dose, rng)
                    result = [distance(body, start, CELLS[layout]) for body in (clean, damaged)]
                    words = independent_words(clean[start:start + SLAB], layout)
                    shared_offsets_witness(words)
                    replayed = [
                        pairwise_cost(independent_words(body[start:start + SLAB], layout))
                        for body in (clean, damaged)
                    ]
                    assert result == replayed == [0, dose]
                    assert sorted(altered) == [i for i in range(length) if clean[i] != damaged[i]]
                    panels.append({"start": start, "altered": altered, "draws": draw,
                                   "clean_distance": result[0], "edited_distance": result[1]})
                records.append({"layout": layout, "dose": dose, "panels": panels})
    return records


def surrogate_scores(bodies, kind, seeds):
    records = []
    for indexed in seeds:
        seed = indexed["seed"]
        if kind == "histogram":
            packet, _ = suffix_shuffle(bodies, seed)
        else:
            rng = random.Random(seed)
            packet = [euler_reorder(body, rng, protected=PROTECTED - 1) for body in bodies]
        moved = sum(a != b for body, original in zip(packet, bodies)
                    for a, b in zip(body, original))
        assert moved == indexed["changed_cells"]
        found, rankings = score(packet)
        records.append({"seed": seed, "score": found,
                        "layout_scores": [row["sixth_lowest"] for row in rankings]})
    return records


def main():
    t0 = perf_counter()
    control_records = controls()
    controls_time = perf_counter() - t0
    csv = read_eye_bodies()
    physical = physical_bodies()
    assert physical == csv
    receipt = json.loads((OUT / "placement.json").read_text(encoding="utf-8"))
    assert all(len(rows) == NULL_COUNT for rows in receipt["nulls"].values())
    t1 = perf_counter()
    eye_score, eye = score(csv)
    replayed = verify_eye(physical, csv, eye)
    nulls = {kind: surrogate_scores(csv, kind, rows) for kind, rows in receipt["nulls"].items()}
    tails = {kind: 1 + sum(row["score"] <= eye_score for row in rows)
             for kind, rows in nulls.items()}
    if eye_score > 2:
        verdict = "NOTHING"
    else:
        verdict = "SIGNAL" if max(tails.values()) / (NULL_COUNT + 1) <= .05 else "UNCLEAR"
    result = {
        "order": ORDER, "controls": control_records, "controls_seconds": controls_time,
        "eye_by_layout": eye, "eye_score": eye_score, "slabs_replayed": replayed,
        "nulls": nulls, "tail_count_inclusive": tails,
        "eye_and_null_seconds": perf_counter() - t1, "verdict": verdict,
    }
    (OUT / "layout_distance.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print({"eye_score": eye_score, "tail_count_inclusive": tails, "verdict": verdict})


if __name__ == "__main__":
    main()
