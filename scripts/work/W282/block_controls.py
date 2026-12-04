"""Compare a common order with block- and turn-inventory matched controls."""

import json
import operator
import random
from collections import Counter
from functools import reduce
from itertools import product
from time import perf_counter

from alphabet_bound import CLOCKS, PALETTES, block_shifts, stepped_shifts
from chart_capacity import PLANT_LENGTHS
from quadrant_bound import ORDERS, visits_by_occupancy, visits_by_rotation
import replay
import trial


SEED = 20261203287
PLANT_SEED = 20261203288
EYE_DRAWS = 399
PLANT_DRAWS = 39
TIME_CAP = 900
ARMS = ("block", "turn")
PALETTE = PALETTES[-1]
MENU = tuple(product(CLOCKS, ORDERS))
STAMPS = tuple(sorted({sign * value % 83 for sign, value in product((1, -1), trial.KEY_RANKS)}))
STAMP_COLUMN = {stamp: index for index, stamp in enumerate(STAMPS)}
FORBIDDEN = tuple(tuple(rank for rank in range(83) if (rank - stamp) % 83 not in PALETTE) for stamp in STAMPS)
PERMITTED = tuple(tuple(sorted({(rank + stamp) % 83 for rank in PALETTE})) for stamp in STAMPS)


def popcount(value):
    return bin(value).count("1")


def stamp_positions(size, clock, order, reverse=False):
    sign, phase, restart = clock
    primary = [0] * len(STAMPS)
    stepped = tuple(stepped_shifts(size, sign, phase, restart)) if reverse else None
    for start in range(0, size, 16):
        length = min(16, size - start)
        if reverse:
            blocks = visits_by_rotation(length, order)
            shifts = stepped[start:start + length]
        else:
            blocks = visits_by_occupancy(length, order)
            shifts = block_shifts(start, length, sign, phase, restart)
        for i, plain_site in enumerate(blocks, start):
            bit_index = size - 1 - i if reverse else i
            primary[STAMP_COLUMN[shifts[plain_site]]] |= 1 << bit_index
    assert sum(map(popcount, primary)) == size
    return tuple((index, mask) for index, mask in enumerate(primary) if mask)


def projected_patterns(lengths, reverse=False):
    return tuple(tuple(stamp_positions(size, clock, order, reverse) for clock, order in MENU) for size in lengths)


def rank_positions(body, reverse=False):
    positions = [0] * 83
    for index, rank in enumerate(reversed(body) if reverse else body):
        positions[rank] |= 1 << index
    return positions


def palette_positions(body, rank_sets, reverse=False):
    positions = rank_positions(body, reverse)
    return tuple(reduce(operator.or_, (positions[rank] for rank in ranks), 0) for ranks in rank_sets)


def both_best_pair_scores(body, forbidden_patterns, permitted_patterns):
    forbidden_matrix, permitted_matrix = [], []
    for symbols, bad_pattern, good_pattern in zip(body, forbidden_patterns, permitted_patterns):
        bad_sites = palette_positions(symbols, FORBIDDEN)
        good_sites = palette_positions(symbols, PERMITTED, reverse=True)
        forbidden_matrix.append(tuple(sum(popcount(bad_sites[column] & sites) for column, sites in pattern)
                                      for pattern in bad_pattern))
        permitted_matrix.append(tuple(len(symbols) - sum(popcount(good_sites[column] & sites) for column, sites in pattern)
                                      for pattern in good_pattern))
    assert permitted_matrix == forbidden_matrix
    least = None
    best_index = None
    for index, setting_counts in enumerate(zip(*forbidden_matrix)):
        one, two = sorted(setting_counts)[:2]
        pair = one + two
        if least is None or pair < least:
            least, best_index = pair, index
    return least, best_index


def mutable_positions(size, arm):
    groups = []
    for start in range(0, size, 16):
        stop = min(start + 16, size)
        if arm == "turn" and stop - start < 16:
            continue
        stride = 16 if arm == "block" else 4
        for lo in range(start, stop, stride):
            adjustable = tuple(cell for cell in range(lo, min(lo + stride, stop))
                               if cell >= trial.PREFIX and start < cell < stop - 1)
            if len(adjustable) > 1:
                groups.append(adjustable)
    return tuple(groups)


def no_doubles(body):
    return all(a != b for a, b in zip(body, body[1:]))


def draw_body(body, groups, rng, check_time):
    for attempts in range(1, 10001):
        check_time()
        output = list(body)
        for group in groups:
            ordered = [body[index] for index in group]
            rng.shuffle(ordered)
            for index, rank in zip(group, ordered):
                output[index] = rank
        if no_doubles(output):
            return tuple(output), attempts
    raise RuntimeError("10,000 rejected body shuffles")


def verify_packet(original, shuffled, arm):
    trial.verify_null(original, shuffled)
    for body, other in zip(original, shuffled):
        for start in range(0, len(body), 16):
            a, b = body[start:start + 16], other[start:start + 16]
            assert a[0] == b[0] and a[-1] == b[-1] and Counter(a) == Counter(b)
            if arm == "turn":
                if len(a) < 16:
                    assert a == b
                else:
                    for j in range(0, 16, 4):
                        assert Counter(a[j:j + 4]) == Counter(b[j:j + 4])


def sample_controls(bodies, arm, n, rng, score, check_time):
    mutable_per_body = [mutable_positions(len(body), arm) for body in bodies]
    accepted = set()
    findings = []
    for _ in range(n):
        rejected_seeds = []
        for _ in range(100):
            check_time()
            seed = rng.getrandbits(64)
            child = random.Random(seed)
            attempts = [draw_body(body, groups, child, check_time) for body, groups in zip(bodies, mutable_per_body)]
            packet = tuple(body for body, _ in attempts)
            verify_packet(bodies, packet, arm)
            if packet == bodies or packet in accepted:
                rejected_seeds.append(seed)
                continue
            accepted.add(packet)
            minimum, _ = score(packet)
            findings.append({"seed": seed, "rejected_seeds": rejected_seeds,
                             "body_rejections": sum(attempt - 1 for _, attempt in attempts),
                             "changed_cells": trial.changed_cells(bodies, packet), "score": minimum})
            break
        else:
            raise RuntimeError("100 rejected complete packet shuffles")
    return findings


def planted_packet(index, rng):
    order_id = (7 * index) % 24
    order = ORDERS[order_id]
    sign = 1 if index % 2 == 0 else -1
    clock = sign, index, bool((index // 2) % 2)
    packet = []
    exact_counts = []
    for size in PLANT_LENGTHS:
        outside = frozenset(rng.sample(range(size), size * (index % 3) // 10))
        plaintext = [-1] * size
        ciphertext = []
        previous = None
        for start in range(0, size, 16):
            length = min(16, size - start)
            shifts = block_shifts(start, length, *clock)
            for cell in visits_by_occupancy(length, order):
                permitted = sorted(set(range(83)) - PALETTE if start + cell in outside else PALETTE)
                plaintext[start + cell] = rng.choice([rank for rank in permitted if (rank + shifts[cell]) % 83 != previous])
                previous = (plaintext[start + cell] + shifts[cell]) % 83
                ciphertext.append(previous)
        replayed = []
        clock_replay = tuple(stepped_shifts(size, *clock))
        for start in range(0, size, 16):
            length = min(16, size - start)
            for cell in visits_by_rotation(length, order):
                index_in_body = start + cell
                replayed.append((plaintext[index_in_body] + clock_replay[index_in_body]) % 83)
        assert replayed == ciphertext and no_doubles(replayed)
        assert {index for index, rank in enumerate(plaintext) if rank not in PALETTE} == outside
        exact_counts.append(len(outside))
        packet.append(tuple(ciphertext))
    return tuple(packet), (clock, order), exact_counts


def grade(findings, score):
    count = sum(row["score"] <= score for row in findings)
    values = [row["score"] for row in findings]
    return {"scores_inclusive_lower": count, "tail_numerator": 1 + count, "tail_denominator": 1 + len(findings),
            "tail": (1 + count) / (1 + len(findings)), "minimum": min(values), "maximum": max(values)}


def main():
    start_utc, start = trial.now(), perf_counter()

    def check_time():
        if perf_counter() - start > TIME_CAP:
            raise RuntimeError("15-minute compute cap reached")

    patterns = projected_patterns(PLANT_LENGTHS)
    reverse_patterns = projected_patterns(PLANT_LENGTHS, reverse=True)

    def score(packet):
        check_time()
        return both_best_pair_scores(packet, patterns, reverse_patterns)

    rng = random.Random(PLANT_SEED)
    plants = [planted_packet(index, rng) for index in range(12)]
    plant_receipts = []
    for index, (packet, supplied_setting, injected_counts) in enumerate(plants):
        observed, _ = score(packet)
        assert observed <= sum(sorted(injected_counts)[:2])
        arm_rows = {}
        for arm in ARMS:
            findings = sample_controls(packet, arm, PLANT_DRAWS, rng, score, check_time)
            arm_rows[arm] = {"summary": grade(findings, observed), "controls": findings}
        plant_receipts.append({"index": index, "supplied_setting": supplied_setting, "outside_counts": injected_counts,
                               "score": observed, "arms": arm_rows})

    panels = trial.load_panels()
    glyphs = tuple(panel[1] for panel in panels)
    assert tuple(map(len, glyphs)) == PLANT_LENGTHS
    chart = sorted({glyph for body in glyphs for glyph in body})
    eye = tuple(tuple(chart.index(glyph) for glyph in body) for body in glyphs)
    physical = tuple(
        tuple(chart.index(int(digits, 5)) for _, _, digits in replay.read_physical(rows, layout)[1:])
        for _, _, rows, layout, _ in panels
    )
    assert eye == physical
    observed, best_index = score(eye)
    original = json.loads((trial.RESULT / "quadrant_bound.json").read_text(encoding="utf-8"))
    assert observed == original["summary"]["source"]["common_order_full"]
    rng = random.Random(SEED)
    arms = {}
    for arm in ARMS:
        findings = sample_controls(eye, arm, EYE_DRAWS, rng, score, check_time)
        arms[arm] = {"summary": grade(findings, observed), "controls": findings}
    qualification = all(
        values["summary"]["tail"] <= 0.025
        for plant in plant_receipts if plant["index"] % 3 == 0 for values in plant["arms"].values()
    )
    lead = qualification and all(values["summary"]["tail"] <= 0.025 for values in arms.values())
    note = trial.NOTE.read_text(encoding="utf-8")
    protocol = note.split("### Follow-up 7 — Match the block and turn histograms to test the order statistic\n", 1)[1]
    protocol = protocol.split("\n### ", 1)[0].split("\n#### ", 1)[0].split("\n## ", 1)[0]
    receipt = {"start_utc": start_utc, "end_utc": trial.now(), "seconds": round(perf_counter() - start, 6),
               "protocol_sha256": trial.digest(protocol.encode("utf-8")),
               "code": [trial.pin(trial.HERE / name) for name in
                        ("block_controls.py", "quadrant_bound.py", "alphabet_bound.py", "chart_capacity.py",
                         "trial.py", "replay.py")],
               "inputs": [trial.pin(trial.SOURCE), trial.pin(trial.CSV), trial.pin(trial.RESULT / "quadrant_bound.json")],
               "seed": SEED, "plant_seed": PLANT_SEED, "settings": len(MENU), "eligible_pairs_per_setting": 36,
               "eye_score": observed, "eye_winning_setting": MENU[best_index], "qualified": qualification,
               "statistical_lead": lead, "plants": plant_receipts, "eye_arms": arms}
    trial.dump(trial.RESULT / "block_controls.json", receipt)
    print(json.dumps({"seconds": receipt["seconds"], "eye_score": observed, "qualified": qualification,
                      "lead": lead, "eye_arms": {arm: data["summary"] for arm, data in arms.items()}}))


if __name__ == "__main__":
    main()
