"""Select Trifid copy windows by direct ties, then score fresh packets."""

import hashlib
import json
import random
import signal
import sys
from collections import Counter
from itertools import permutations, product
from pathlib import Path
from time import perf_counter

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "W018"))
from hidden_trifid import (LABEL_COUNT, PERIODS, aligned_positions, inverse_slots,
                           inverse_values, screen, weave)


ROOT = Path(__file__).resolve().parents[3]
NOTE = ROOT / "notes/work/WORK_W103.md"
SOURCE_PATHS = ("scripts/work/W018/hidden_trifid.py", "scripts/work/W018/replay_closure.py",
                "scripts/work/W033/screen.py", "scripts/work/W033/replay.py",
                "scripts/work/W103/screen.py", "scripts/work/W103/replay.py")
SIZE = 26
SEEDS = range(2026120310300, 2026120310364)
TARGET = 12
MENU = tuple((periods, 0) for periods in permutations(PERIODS) if periods != PERIODS)
MENU += tuple((PERIODS, shift) for shift in range(1, 12))


def geometry_menu():
    return tuple((start, start + width) for start in range(12)
                 for width in range(12, 24) if start + width <= SIZE)


def copy_windows(source, spans):
    for right, (start, stop) in enumerate(spans, 1):
        source[right][start:stop] = source[0][start:stop]
    return tuple(map(tuple, source))


def window_edges(slots, span, right, shift):
    return tuple((a, b) for i, j in aligned_positions(span, shift)
                 for a, b in zip(slots[0][i], slots[right][j]))


def direct_pairs(edges, aliases=None):
    by_axis = [set(), set(), set()]
    for a, b in edges:
        p, axis = divmod(a, 3)
        q, other_axis = divmod(b, 3)
        if axis != other_axis:
            continue
        if aliases is not None:
            p, q = aliases[p], aliases[q]
        if p != q:
            by_axis[axis].add((min(p, q), max(p, q)))
    return sorted(set.intersection(*by_axis))


def symbolic_aliases(spans):
    source = [[tuple(range(3 * p, 3 * p + 3)) for p in range(r * SIZE, (r + 1) * SIZE)]
              for r in range(3)]
    source = copy_windows(source, spans)
    representatives = {}
    return tuple(representatives.setdefault(cell, len(representatives))
                 for row, period in zip(source, PERIODS) for cell in weave(row, period))


def geometry_rank(spans, index_clean, symbolic_clean):
    (a, b), (c, d) = spans
    widths = (b - a, d - c)
    unique = sum(widths) - max(0, min(b, d) - max(a, c))
    return (-len(symbolic_clean), -len(index_clean), sum(widths), -unique,
            a, widths[0], c, widths[1])


def geometry_rows():
    windows = geometry_menu()
    position_rows = [tuple(range(r * SIZE, (r + 1) * SIZE)) for r in range(3)]
    wires = [tuple(inverse_slots(row, period) for row, period in zip(position_rows, periods))
             for periods, _ in MENU]
    edges = {(right, span): tuple(window_edges(slots, span, right, shift)
                                 for slots, (_, shift) in zip(wires, MENU))
             for right in (1, 2) for span in windows}
    for spans in product(windows, repeat=2):
        first, second = edges[1, spans[0]], edges[2, spans[1]]
        aliases = symbolic_aliases(spans)
        index_clean = []
        symbolic_clean = []
        for i, (a, b) in enumerate(zip(first, second)):
            ties = a + b
            if not direct_pairs(ties):
                index_clean.append(i)
                if not direct_pairs(ties, aliases):
                    symbolic_clean.append(i)
        yield spans, index_clean, symbolic_clean


def census(rows):
    histogram = Counter()
    digest = hashlib.sha256()
    winner = None
    for spans, index_clean, symbolic_clean in rows:
        histogram[len(index_clean), len(symbolic_clean)] += 1
        digest.update((json.dumps([spans, index_clean, symbolic_clean], separators=(",", ":"))
                       + "\n").encode())
        rank = geometry_rank(spans, index_clean, symbolic_clean)
        if len(index_clean) >= 2 and (winner is None or rank < winner["rank"]):
            winner = {"spans": spans, "rank": rank, "index_clean": index_clean,
                      "symbolic_clean": symbolic_clean}
    geometries = sum(histogram.values())
    return {"geometries": geometries, "rival_checks": geometries * len(MENU),
            "clean_count_histogram": [[a, b, count] for (a, b), count in sorted(histogram.items())],
            "geometry_menu_sha256": digest.hexdigest(), "selected": winner}


def make_plant(seed, spans):
    rng = random.Random(seed)
    cube = list(product(range(5), repeat=3))
    bank = rng.sample(cube, 27)
    source = copy_windows([[rng.choice(bank) for _ in range(SIZE)] for _ in PERIODS], spans)
    woven = tuple(weave(row, period) for row, period in zip(source, PERIODS))
    used = {cell for row in woven for cell in row}
    chart = sorted(used) + rng.sample([cell for cell in cube if cell not in used],
                                      LABEL_COUNT - len(used))
    rng.shuffle(chart)
    label_of = {cell: label for label, cell in enumerate(chart)}
    return source, chart, tuple(tuple(label_of[cell] for cell in row) for row in woven)


def diagnostics(ciphertext, chart, periods, spans, shift):
    slots = [inverse_slots(row, period) for row, period in zip(ciphertext, periods)]
    values = [inverse_values(row, period, chart) for row, period in zip(ciphertext, periods)]
    pairs = direct_pairs(window_edges(slots, spans[0], 1, shift)
                         + window_edges(slots, spans[1], 2, shift))
    mismatches = [sum(values[0][i] != values[right][j]
                      for i, j in aligned_positions(span, shift))
                  for right, span in enumerate(spans, 1)]
    return {"known_chart_mismatches": mismatches, "all_direct_pairs": pairs}, tuple(values)


def select_packet(seed, spans, index_clean):
    source, chart, ciphertext = make_plant(seed, spans)
    true, decoded = diagnostics(ciphertext, chart, PERIODS, spans, 0)
    true["known_chart_matches_source"] = decoded == source
    rivals = []
    eligible = []
    for i, (periods, shift) in enumerate(MENU):
        if i not in index_clean:
            rivals.append({"ineligible_reasons": ["position_direct"]})
            continue
        outcome, _ = diagnostics(ciphertext, chart, periods, spans, shift)
        reasons = []
        for window, mismatches in enumerate(outcome["known_chart_mismatches"], 1):
            if mismatches == 0:
                reasons.append(f"known_chart_window_{window}_fits")
        if outcome["all_direct_pairs"]:
            reasons.append("label_direct")
        if not reasons:
            eligible.append(i)
        rivals.append({**outcome, "ineligible_reasons": reasons})
    return {"seed": seed, "ciphertext": ciphertext, "true": true, "rivals": rivals,
            "eligible": eligible, "selected": eligible[:2] if len(eligible) >= 2 else [],
            "occupied_labels": len({label for row in ciphertext for label in row})}


def grade_packet(packet, spans):
    rows = packet["ciphertext"]
    packet["true"]["stages"] = screen(rows, LABEL_COUNT, PERIODS, spans)
    for i in packet["selected"]:
        periods, shift = MENU[i]
        packet["rivals"][i]["stages"] = screen(rows, LABEL_COUNT, periods, spans, shift)


def run_cohort(seeds, winner, target):
    packets = []
    retained = 0
    for seed in seeds:
        packet = select_packet(seed, winner["spans"], set(winner["index_clean"]))
        packets.append(packet)
        retained += bool(packet["selected"])
        if retained == target:
            break
    for packet in packets:
        grade_packet(packet, winner["spans"])
    return packets


def summarize(packets, target):
    reason_counts = Counter()
    eligible_counts = Counter()
    gained = 0
    retained = 0
    training = 0
    combined = 0
    truth = 0
    for packet in packets:
        truth += (packet["true"]["known_chart_matches_source"]
                  and packet["true"]["known_chart_mismatches"] == [0, 0]
                  and not packet["true"]["all_direct_pairs"]
                  and not any(stage["rejected"] for stage in packet["true"]["stages"].values()))
        eligible_counts[len(packet["eligible"])] += 1
        for rival in packet["rivals"]:
            reason_counts.update(rival["ineligible_reasons"])
        retained += bool(packet["selected"])
        added = False
        for i in packet["selected"]:
            results = packet["rivals"][i]["stages"]
            rejected_first = results["training"]["rejected"]
            rejected_union = results["combined"]["rejected"]
            training += rejected_first
            combined += rejected_union
            added |= rejected_union and not rejected_first
        gained += added
    outcome = "UNCLEAR"
    if retained == target and truth == len(packets):
        if gained >= 6:
            outcome = "TOOL"
        elif gained == 0:
            outcome = "NOTHING"
    return {"outcome_pending_replay": outcome, "drawn": len(packets), "true_survived": truth,
            "retained": retained, "added_rejection_packets": gained, "selected_rivals": 2 * retained,
            "training_rejections": training, "union_rejections": combined,
            "eligible_count_histogram": sorted(eligible_counts.items()),
            "ineligible_reason_counts": dict(sorted(reason_counts.items()))}


def main():
    signal.alarm(300)
    started = perf_counter()
    protocol = NOTE.read_text().split("## Test as fixed before running\n", 1)[1]
    protocol = protocol.split("\n## What was run", 1)[0]
    geometry = census(geometry_rows())
    after_geometry = perf_counter()
    winner = geometry["selected"]
    packets = run_cohort(SEEDS, winner, TARGET) if winner else []
    receipt = {"protocol_sha256": hashlib.sha256(protocol.encode()).hexdigest(),
               "source_sha256": {p: hashlib.sha256((ROOT / p).read_bytes()).hexdigest()
                                 for p in SOURCE_PATHS},
               "seeds": [SEEDS.start, SEEDS.stop - 1], "menu": MENU, "geometry": geometry,
               "summary": summarize(packets, TARGET), "packets": packets,
               "geometry_seconds": after_geometry - started,
               "wall_seconds": perf_counter() - started}
    print(json.dumps(receipt, separators=(",", ":"), allow_nan=False))


if __name__ == "__main__":
    main()
