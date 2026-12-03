"""Rebuild physical values and independently find tables from panel triples."""

import csv
from itertools import combinations
import json
import random
import time

from screen import ARMS, ROOT, NAMES, plants, read, save, utc


def physical_bodies():
    source = json.loads((ROOT / "data/derived/messages.json").read_text())["messages"]
    with (ROOT / "data/derived/trigrams.csv").open(newline="") as handle:
        rows = list(csv.DictReader(handle))
    packet = []
    for name in NAMES:
        tag = ("east" if name.startswith("E") else "west") + name[-1]
        panels = source[tag]["rows"]
        record = [row for row in rows if row["message"] == tag]
        rebuilt = []
        for pair in range(0, len(panels), 2):
            high, low = panels[pair:pair + 2]
            consumed = set()
            for col in range(0, max(len(high), len(low)), 3):
                shapes = (
                    ("up", ((0, col), (0, col + 1), (1, col))),
                    ("down", ((1, col + 2), (1, col + 1), (0, col + 2))),
                )
                for direction, shape in shapes:
                    if any(c >= len((high, low)[r]) for r, c in shape):
                        continue
                    assert not consumed.intersection(shape)
                    consumed.update(shape)
                    digits = "".join(str((high, low)[r][c]) for r, c in shape)
                    datum = record[len(rebuilt)]
                    value = int(digits, 5)
                    assert (int(datum["index"]), int(datum["row_pair"]), datum["type"],
                            datum["digits_base5"], int(datum["value"])) == (
                                len(rebuilt), pair // 2, direction, digits, value)
                    rebuilt.append(value)
            assert len(consumed) == len(high) + len(low)
        assert rebuilt == source[tag]["values"] and len(record) == len(rebuilt)
        assert rebuilt[1] == 66
        packet.append(tuple(rebuilt[1:]))
    return tuple(packet)


def independent_menu():
    windows = [(start, stop) for start, stop in combinations(range(2, 33), 2)
               if 2 <= stop - start <= 5]
    return [(a, b, c, d) for (a, b), (c, d) in combinations(windows, 2) if c - b >= 3]


def replay(packet, menu):
    triplets = []
    for triple in combinations(packet[:6], 3):
        equal_mask = sum(1 << position for position, (g, h, k) in enumerate(zip(*triple))
                         if position <= 32 and g == h == k)
        triplets.append((equal_mask, triple))
    count = layout_count = max_support = 0
    best = None
    for lstart, lend, rstart, rend in menu:
        indices = lstart - 1, lend, rstart - 1, rend
        required = sum(1 << item for item in indices)
        candidates = set()
        for mask, triple in triplets:
            if mask & required != required:
                continue
            pairs = {(row[lstart:lend], row[rstart:rend]) for row in triple}
            if len(pairs) != 3:
                continue
            lv = tuple(sorted({left for left, _ in pairs}))
            rv = tuple(sorted({right for _, right in pairs}))
            if len(lv) == len(rv) == 2:
                candidates.add((lv, rv, tuple(triple[0][i] for i in indices)))
        layout_count += bool(candidates)
        count += len(candidates)
        for lv, rv, flanks in candidates:
            groups = [[] for _ in range(4)]
            for panel, row in enumerate(packet):
                if any(row[i] != value for i, value in zip(indices, flanks)):
                    continue
                left, right = row[lstart:lend], row[rstart:rend]
                if left in lv and right in rv:
                    groups[2 * lv.index(left) + rv.index(right)].append(panel)
            train = [[i for i in group if i < 6] for group in groups]
            held = [[i for i in group if i >= 6] for group in groups]
            occupied = sum(bool(group) for group in train)
            repeats = sum(map(len, train)) - occupied
            max_support = max(max_support, repeats)
            lw, rw = lend - lstart, rend - rstart
            rank = (-repeats, lw + rw, lstart, rstart, lv, rv, flanks)
            if best is None or rank < best[0]:
                best = (rank, {
                    "layout": (lstart, lw, rstart, rw), "flanks": flanks, "left_values": lv,
                    "right_values": rv, "train_panels": train, "support": repeats,
                }, held, list(map(len, groups)))
    output = {"layout_count": layout_count, "table_count": count, "max_support": max_support}
    if best is None:
        return {**output, "selected": None, "pass": False, "holdout_panels": None,
                "combined_counts": None, "holdout_distinct": 0, "replicated_train_cells": 0}
    _, selected, held, totals = best
    distinct = len([group for group in held if group])
    replicated = len([p for p in range(4) if selected["train_panels"][p] and held[p]])
    return {**output, "selected": selected, "pass": distinct >= 2 and min(totals) > 0 and replicated > 0,
            "holdout_panels": held, "combined_counts": totals, "holdout_distinct": distinct,
            "replicated_train_cells": replicated}


def control_packet(packet, seed, fixed_through):
    rng = random.Random(seed)
    rows = []
    counts = []
    for body in packet:
        suffix = list(body[fixed_through + 1:])
        for attempt in range(1, 4097):
            for i in range(len(suffix) - 1, 0, -1):
                j = rng.randrange(i + 1)
                suffix[i], suffix[j] = suffix[j], suffix[i]
            new = body[:fixed_through + 1] + tuple(suffix)
            if all(new[i] != new[i - 1] for i in range(1, len(new))):
                rows.append(new)
                counts.append(attempt)
                break
        else:
            return None, [*counts, 4096]
    return tuple(rows), counts


def same(actual, expected):
    subset = {k: expected[k] for k in actual}
    assert json.loads(json.dumps(actual)) == json.loads(json.dumps(subset)), (actual, expected)


def pair_constraints(packet, control, fixed_through):
    for first, second in combinations(range(len(packet)), 2):
        before = tuple(a == b for a, b in zip(packet[first], packet[second]))
        after = tuple(a == b for a, b in zip(control[first], control[second]))
        assert before.index(False) == after.index(False) and before[:25] == after[:25]
    for a, b in zip(packet, control):
        assert sorted(a[fixed_through + 1:]) == sorted(b[fixed_through + 1:])
        assert not any(b[i] == b[i + 1] for i in range(len(b) - 1))


def main():
    started = utc()
    t = time.perf_counter()
    cpu = time.process_time()
    menu = independent_menu()
    packet = physical_bodies()
    result = read("primary")
    assert len(menu) == result["menu_count"]
    same(replay(packet, menu), result["eye"])
    sizes = read("plants")
    for row in sizes["rows"]:
        planted_layout, packets = plants(row["case"])
        same({"planted_layout": planted_layout}, row)
        for arm in ARMS:
            same(replay(packets[arm], menu), row[arm])
    completed = 0
    grades = set()
    for row in result["controls"]:
        fixed_through = result["fixed_through"]
        control, tries = control_packet(packet, f"W194|matched|{row['number']}", fixed_through)
        assert tries == row["tries"]
        if control is None:
            assert row["capped"]
            continue
        completed += 1
        pair_constraints(packet, control, fixed_through)
        same(replay(control, menu), row)
        moves = sum(
            sum(a[i] != b[i] for i in range(1, 33)) for a, b in zip(packet, control)
        )
        assert moves == row["changed_scored_cells"]
        grades.add(row["pass"])
    receipt = {"menu_count": len(menu), "physical_values_including_frames": sum(map(len, packet)) + len(packet),
               "eye_scores_replayed": 1, "plant_scores_replayed": len(sizes["rows"]) * len(ARMS),
               "controls_replayed": completed, "control_pass_states": sorted(grades),
               "run": {"start": started, "end": utc(), "seconds": time.perf_counter() - t,
                       "cpu_seconds": time.process_time() - cpu}}
    save("replay", receipt)
    print(receipt)


if __name__ == "__main__":
    main()
