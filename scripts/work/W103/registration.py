"""Extend the direct-tie census to independently translated copy windows."""

import hashlib
import json
import random
import signal
from collections import Counter
from itertools import product
from time import perf_counter

from screen import (LABEL_COUNT, MENU, NOTE, PERIODS, ROOT, SIZE, TARGET,
                    direct_pairs, inverse_slots, inverse_values, summarize, weave)
from hidden_trifid import Closure


SEEDS = range(2026120310400, 2026120310464)
SOURCES = ("scripts/work/W018/hidden_trifid.py", "scripts/work/W018/replay_closure.py",
           "scripts/work/W033/replay.py", "scripts/work/W103/screen.py",
           "scripts/work/W103/replay.py", "scripts/work/W103/registration.py",
           "scripts/work/W103/registration_replay.py")


def windows():
    return tuple((left, right, width)
                 for left in range(12) for right in range(12) for width in range(12, 24)
                 if max(left, right) + width <= SIZE)


def aligned(window, shift):
    a, b, width = window
    return ((a + k, b + (k + shift) % width) for k in range(width))


def ties(slots, window, row, shift):
    return tuple((a, b) for i, j in aligned(window, shift)
                 for a, b in zip(slots[0][i], slots[row][j]))


def transfer(source, pair):
    for row, (left, right, width) in enumerate(pair, 1):
        source[row][right:right + width] = source[0][left:left + width]
    return tuple(map(tuple, source))


def true_aliases(pair):
    unique = [[tuple(range(3 * p, 3 * p + 3)) for p in range(row * SIZE, (row + 1) * SIZE)]
              for row in range(3)]
    source = transfer(unique, pair)
    representatives = {}
    return tuple(representatives.setdefault(cell, len(representatives))
                 for row, period in zip(source, PERIODS) for cell in weave(row, period))


def base_masks(menu):
    position_rows = [tuple(range(row * SIZE, (row + 1) * SIZE)) for row in range(3)]
    wires = [tuple(inverse_slots(row, period) for row, period in zip(position_rows, periods))
             for periods, _ in MENU]
    masks = []
    for row in (1, 2):
        current = {}
        for window in menu:
            edges = tuple(ties(slots, window, row, shift)
                          for slots, (_, shift) in zip(wires, MENU))
            mask = sum(1 << i for i, edge in enumerate(edges) if not direct_pairs(edge))
            current[window] = (mask, edges)
        masks.append(current)
    return masks


def mask_indexes(mask):
    return [i for i in range(len(MENU)) if mask & (1 << i)]


def evaluate_geometry(geometry, masks):
    w1, w2 = geometry
    first_mask, first_edges = masks[0][w1]
    second_mask, second_edges = masks[1][w2]
    index_clean = mask_indexes(first_mask & second_mask)
    aliases = true_aliases(geometry)
    symbolic_clean = [i for i in index_clean
                      if not direct_pairs(first_edges[i] + second_edges[i], aliases)]
    length = w1[2] + w2[2]
    overlap = max(0, min(w1[0] + w1[2], w2[0] + w2[2]) - max(w1[0], w2[0]))
    rank = (-len(symbolic_clean), -len(index_clean), length, -(length - overlap), *w1, *w2)
    return {"windows": geometry, "index_clean": index_clean, "symbolic_clean": symbolic_clean,
            "rank": rank}


def geometry_census():
    menu = windows()
    masks = base_masks(menu)
    histogram = Counter()
    exact_masks = Counter()
    qualifying_digest = hashlib.sha256()
    winner = None
    qualified = 0
    popcounts = [bin(mask).count("1") for mask in range(1 << len(MENU))]
    for a, b in product(menu, repeat=2):
        intersection = masks[0][a][0] & masks[1][b][0]
        exact_masks[intersection] += 1
        count = popcounts[intersection]
        histogram[count] += 1
        if count < 2:
            continue
        qualified += 1
        record = evaluate_geometry((a, b), masks)
        qualifying_digest.update((json.dumps(record, separators=(",", ":"), sort_keys=True)
                                   + "\n").encode())
        if winner is None or record["rank"] < winner["rank"]:
            winner = record
    clean_per_rival = [sum(count for mask, count in exact_masks.items() if mask & (1 << i))
                       for i in range(len(MENU))]
    return {"per_window": len(menu), "geometry_pairs": len(menu) ** 2,
            "rival_checks": len(menu) ** 2 * len(MENU),
            "position_clean_histogram": sorted(histogram.items()),
            "position_clean_pairs_per_rival": clean_per_rival,
            "qualifying_geometries": qualified, "qualifying_sha256": qualifying_digest.hexdigest(),
            "selected": winner}


def make_plant(seed, pair):
    rng = random.Random(seed)
    cube = list(product(range(5), repeat=3))
    bank = rng.sample(cube, 27)
    source = transfer([[rng.choice(bank) for _ in range(SIZE)] for _ in PERIODS], pair)
    woven = tuple(weave(row, period) for row, period in zip(source, PERIODS))
    used = {cell for row in woven for cell in row}
    chart = sorted(used) + rng.sample([cell for cell in cube if cell not in used],
                                      LABEL_COUNT - len(used))
    rng.shuffle(chart)
    labels = {cell: label for label, cell in enumerate(chart)}
    return source, chart, tuple(tuple(labels[cell] for cell in row) for row in woven)


def diagnostics(ciphertext, chart, periods, pair, shift):
    slots = [inverse_slots(row, period) for row, period in zip(ciphertext, periods)]
    values = tuple(inverse_values(row, period, chart) for row, period in zip(ciphertext, periods))
    edges = [ties(slots, window, row, shift) for row, window in enumerate(pair, 1)]
    mismatches = [sum(values[0][i] != values[row][j] for i, j in aligned(window, shift))
                  for row, window in enumerate(pair, 1)]
    return {"known_chart_mismatches": mismatches,
            "all_direct_pairs": direct_pairs(edges[0] + edges[1])}, values


def select_packet(seed, winner):
    pair = winner["windows"]
    source, chart, ciphertext = make_plant(seed, pair)
    true, decoded = diagnostics(ciphertext, chart, PERIODS, pair, 0)
    true["known_chart_matches_source"] = decoded == source
    rivals = []
    eligible = []
    for i, (periods, shift) in enumerate(MENU):
        if i not in winner["index_clean"]:
            rivals.append({"ineligible_reasons": ["position_direct"]})
            continue
        report, _ = diagnostics(ciphertext, chart, periods, pair, shift)
        reasons = [f"known_chart_window_{n}_fits"
                   for n, count in enumerate(report["known_chart_mismatches"], 1) if not count]
        if report["all_direct_pairs"]:
            reasons.append("label_direct")
        if not reasons:
            eligible.append(i)
        rivals.append({**report, "ineligible_reasons": reasons})
    return {"seed": seed, "ciphertext": ciphertext, "true": true, "rivals": rivals,
            "eligible": eligible, "selected": eligible[:2] if len(eligible) >= 2 else [],
            "occupied_labels": len({label for row in ciphertext for label in row})}


def stages(ciphertext, periods, pair, shift):
    slots = [inverse_slots(row, period) for row, period in zip(ciphertext, periods)]
    closure = Closure(LABEL_COUNT)
    summaries = {}
    for row, (name, (left, right, width)) in enumerate(zip(("training", "combined"), pair), 1):
        closure.add_copy(slots[0][left:left + width], slots[row][right:right + width],
                         (0, width), shift)
        summaries[name] = closure.summarize()
    return summaries


def run_cohort(winner):
    if not winner:
        return []
    packets = []
    retained = 0
    for seed in SEEDS:
        packet = select_packet(seed, winner)
        packets.append(packet)
        retained += bool(packet["selected"])
        if retained == TARGET:
            break
    for packet in packets:
        row = packet["ciphertext"]
        pair = winner["windows"]
        packet["true"]["stages"] = stages(row, PERIODS, pair, 0)
        for i in packet["selected"]:
            periods, shift = MENU[i]
            packet["rivals"][i]["stages"] = stages(row, periods, pair, shift)
    return packets


def main():
    signal.alarm(300)
    started = perf_counter()
    protocol = NOTE.read_text().split("### Follow-up 1 — Independent receiving-row starts\n", 1)[1]
    protocol = protocol.split("\n## Results", 1)[0].split("\n### Follow-up", 1)[0]
    geometry = geometry_census()
    after_geometry = perf_counter()
    packets = run_cohort(geometry["selected"])
    result = {"protocol_sha256": hashlib.sha256(protocol.encode()).hexdigest(),
              "source_sha256": {p: hashlib.sha256((ROOT / p).read_bytes()).hexdigest()
                                for p in SOURCES},
              "seeds": [SEEDS.start, SEEDS.stop - 1], "menu": MENU, "geometry": geometry,
              "summary": summarize(packets, TARGET), "packets": packets,
              "geometry_seconds": after_geometry - started,
              "wall_seconds": perf_counter() - started}
    print(json.dumps(result, separators=(",", ":"), allow_nan=False))


if __name__ == "__main__":
    main()
