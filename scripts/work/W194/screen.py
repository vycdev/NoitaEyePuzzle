"""Frozen W194 literal two-slot screen and paired controls."""

import argparse
from collections import Counter, defaultdict
from itertools import combinations
import json
from pathlib import Path
import random
import subprocess
import time


ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "results/work/W194"
NAMES = ("E1", "W1", "E2", "W2", "E3", "W3", "E4", "W4", "E5")
LENGTHS = (98, 102, 117, 101, 136, 123, 118, 119, 113)
MENU = tuple(
    (left, left_width, right, right_width)
    for left_width in range(2, 6)
    for right_width in range(2, 6)
    for left in range(2, 33 - left_width)
    for right in range(left + left_width + 3, 33 - right_width)
)
ARMS = ("two_slot", "one_slot_alias", "locked")


def utc():
    return subprocess.check_output(
        ["date", "-u", "+%Y-%m-%dT%H:%M:%SZ"], text=True
    ).strip()


def save(name, value):
    (OUT / f"{name}.json").write_text(json.dumps(value, indent=2) + "\n")


def read(name):
    return json.loads((OUT / f"{name}.json").read_text())


def eyes(indices):
    source = json.loads((ROOT / "data/derived/messages.json").read_text())["messages"]
    bodies = []
    for i in indices:
        name = NAMES[i]
        key = ("east" if name[0] == "E" else "west") + name[1:]
        frame, *body = source[key]["values"]
        assert body[0] == 66 and len(body) == LENGTHS[i] and no_doubles([frame, *body])
        bodies.append(tuple(body))
    return tuple(bodies)


def no_doubles(row):
    return all(a != b for a, b in zip(row, row[1:]))


def flank_indices(layout):
    left, lw, right, rw = layout
    return left - 1, left + lw, right - 1, right + rw


def signatures(row, layout, indices):
    left, lw, right, rw = layout
    a, b, c, d = indices
    return (row[a], row[b], row[c], row[d]), (row[left:left + lw], row[right:right + rw])


def table_cells(left_values, right_values):
    return tuple((left, right) for left in left_values for right in right_values)


def select(train, menu=MENU):
    best = None
    best_rank = None
    layout_count = table_count = 0
    max_support = 0
    for layout in menu:
        indices = flank_indices(layout)
        groups = defaultdict(list)
        for panel, row in enumerate(train):
            flanks, values = signatures(row, layout, indices)
            groups[flanks].append((panel, values))
        layout_eligible = False
        for flanks, members in groups.items():
            if len(members) < 3:
                continue
            panellists = defaultdict(list)
            for panel, cell in members:
                panellists[cell].append(panel)
            if len(panellists) < 3:
                continue
            for left_values in combinations(sorted({a for a, _ in panellists}), 2):
                for right_values in combinations(sorted({b for _, b in panellists}), 2):
                    panels = tuple(tuple(panellists.get(cell, ()))
                                   for cell in table_cells(left_values, right_values))
                    occupied = sum(bool(group) for group in panels)
                    if occupied < 3:
                        continue
                    layout_eligible = True
                    table_count += 1
                    support = sum(len(group) for group in panels) - occupied
                    max_support = max(max_support, support)
                    left, lw, right, rw = layout
                    rank = (-support, lw + rw, left, right, left_values, right_values, flanks)
                    if best_rank is None or rank < best_rank:
                        best_rank = rank
                        best = {
                            "layout": layout, "flanks": flanks, "left_values": left_values,
                            "right_values": right_values, "train_panels": panels, "support": support,
                        }
        layout_count += layout_eligible
    return {"selected": best, "layout_count": layout_count, "table_count": table_count,
            "max_support": max_support}


def grade(training, holdout):
    selected = training["selected"]
    if selected is None:
        return {"pass": False, "holdout_panels": None, "combined_counts": None,
                "holdout_distinct": 0, "replicated_train_cells": 0}
    layout = selected["layout"]
    flanks = tuple(selected["flanks"])
    cells = table_cells(tuple(map(tuple, selected["left_values"])),
                        tuple(map(tuple, selected["right_values"])))
    held = [[] for _ in cells]
    for panel, row in enumerate(holdout, start=6):
        bounds, values = signatures(row, layout, flank_indices(layout))
        if bounds == flanks and values in cells:
            held[cells.index(values)].append(panel)
    trained = selected["train_panels"]
    combined_counts = [len(a) + len(b) for a, b in zip(trained, held)]
    distinct = sum(bool(group) for group in held)
    replicas = sum(bool(a) and bool(b) for a, b in zip(trained, held))
    return {"pass": distinct >= 2 and all(combined_counts) and replicas >= 1,
            "holdout_panels": held, "combined_counts": combined_counts,
            "holdout_distinct": distinct, "replicated_train_cells": replicas}


def run_menu(packet, menu=MENU):
    training = select(packet[:6], menu)
    return {**training, **grade(training, packet[6:])}


def slot_bank(width, before, after, rng):
    accepted = []
    while len(accepted) < 2:
        word = tuple(rng.randrange(83) for _ in range(width))
        if no_doubles((before, *word, after)) and all(
            old != new for other in accepted for old, new in zip(other, word)
        ):
            accepted.append(word)
    return accepted


def plants(case, menu=MENU, seed_arm="plant"):
    rng = random.Random(f"W194|{seed_arm}|{case}")
    layout = rng.choice(menu)
    left, lw, right, rw = layout
    indices = flank_indices(layout)
    flanks = [rng.randrange(83) for _ in indices]
    if indices[0] == 1:
        second = flanks[0]
        head = rng.choice([glyph for glyph in range(83) if glyph != second])
    else:
        head = rng.randrange(83)
        second = rng.choice([glyph for glyph in range(83) if glyph != head])
    left_bank = slot_bank(lw, flanks[0], flanks[1], rng)
    right_bank = slot_bank(rw, flanks[2], flanks[3], rng)
    background = []
    reserved = set(range(left, left + lw)) | set(range(right, right + rw))
    fixed = {0: head, 1: second, **dict(zip(indices, flanks))}
    for length in LENGTHS:
        while True:
            row = tuple(fixed[i] if i in fixed else None if i in reserved else rng.randrange(83)
                        for i in range(length))
            if all(a != b or a is None for a, b in zip(row, row[1:])):
                background.append(row)
                break
    train_sizes = ((2, 2, 2), (3, 2, 1), (4, 1, 1))[case % 3]
    holdout = list(((3, 0, 1), (3, 3, 2), (3, 1, 1))[(case // 3) % 3])
    train = [corner for corner, count in enumerate(train_sizes) for _ in range(count)]
    rng.shuffle(train)
    rng.shuffle(holdout)
    role_left, role_right = rng.randrange(2), rng.randrange(2)
    packets = {}
    for arm in ARMS:
        rows = []
        for base, corner in zip(background, train + holdout):
            if arm == "one_slot_alias" and corner == 3:
                corner = 0
            a, b = divmod(corner, 2)
            if arm == "locked":
                b = a
            row = (*base[:left], *left_bank[a ^ role_left], *base[left + lw:right],
                   *right_bank[b ^ role_right], *base[right + rw:])
            assert no_doubles(row)
            rows.append(row)
        packets[arm] = tuple(rows)
    return layout, packets


def mismatch_depths(packet):
    return tuple(next(i for i, (a, b) in enumerate(zip(first, second)) if a != b)
                 for first, second in combinations(packet, 2))


def matched(packet, number, fixed_through, arm="matched"):
    rng = random.Random(f"W194|{arm}|{number}")
    rows = []
    tries = []
    for body in packet:
        prefix, suffix = body[:fixed_through + 1], body[fixed_through + 1:]
        shuffled = list(suffix)
        for attempt in range(1, 4097):
            rng.shuffle(shuffled)
            if no_doubles((prefix[-1], *shuffled)):
                rows.append(prefix + tuple(shuffled))
                tries.append(attempt)
                break
        else:
            return None, [*tries, 4096]
    return tuple(rows), tries


def plant_stage():
    rows = []
    for case in range(24):
        planted_layout, packets = plants(case)
        rows.append({"case": case, "planted_layout": planted_layout,
                     **{arm: run_menu(packet) for arm, packet in packets.items()}})
    return {"menu_count": len(MENU), "rows": rows,
            "passes": {arm: sum(row[arm]["pass"] for row in rows) for arm in ARMS}}


def changed_scored_cells(packet, control):
    return sum(a != b for row, matched_row in zip(packet, control)
               for a, b in zip(row[1:33], matched_row[1:33]))


def eye_stage():
    training = read("training")
    packet = eyes(range(9))
    depths = mismatch_depths(packet)
    fixed_through = max(24, max(depths))
    eye = {**{k: v for k, v in training.items() if k != "run"}, **grade(training, packet[6:])}
    controls = []
    for number in range(1, 400):
        control, tries = matched(packet, number, fixed_through)
        if control is None:
            controls.append({"number": number, "tries": tries, "capped": True})
            continue
        assert mismatch_depths(control) == depths
        assert all(row[:fixed_through + 1] == original[:fixed_through + 1]
                   and Counter(row[fixed_through + 1:]) == Counter(original[fixed_through + 1:])
                   and no_doubles(row) for row, original in zip(control, packet))
        controls.append({"number": number, "tries": tries, **run_menu(control),
                         "changed_scored_cells": changed_scored_cells(packet, control)})
    completed = [control for control in controls if not control.get("capped")]
    tail = (1 + sum(row["pass"] >= eye["pass"] for row in completed)) / 400
    return {"eye": eye, "controls": controls, "menu_count": len(MENU),
            "depth_histogram": dict(Counter(depths)), "fixed_through": fixed_through,
            "inclusive_tail": tail if len(completed) == 399 else None}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("plants", "training", "primary"))
    stage = parser.parse_args().stage
    started = utc()
    wall = time.perf_counter()
    cpu = time.process_time()
    if stage == "plants":
        receipt = plant_stage()
    elif stage == "training":
        receipt = select(eyes(range(6)))
    else:
        receipt = eye_stage()
    receipt["run"] = {"start": started, "end": utc(), "seconds": time.perf_counter() - wall,
                      "cpu_seconds": time.process_time() - cpu}
    save(stage, receipt)
    print(stage, {key: value for key, value in receipt.items() if key not in ("rows", "controls")})


if __name__ == "__main__":
    main()
