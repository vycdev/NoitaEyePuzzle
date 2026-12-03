"""Census replicated two-slot tables with all panels and nearby geometries."""

from collections import Counter, defaultdict
from itertools import combinations
import random
import time

from replay import physical_bodies
from screen import MENU, flank_indices, matched, plants, read, save, utc


CASES = 12


def geometry(maximum, condition):
    spans = [(a, b - a) for a, b in combinations(range(2, 33), 2) if 1 <= b - a <= maximum]
    return tuple((a, w, c, v) for (a, w), (c, v) in combinations(spans, 2)
                 if c >= a + w + 3 and condition(w, v))


FAMILIES = {
    "original": (MENU, ((0, 1, 2, 3),)),
    "narrow": (geometry(5, lambda w, v: min(w, v) == 1), ((0, 1, 2, 3),)),
    "wide": (geometry(8, lambda w, v: min(w, v) >= 2 and max(w, v) >= 6), ((0, 1, 2, 3),)),
    "three_flank": (MENU, tuple(combinations(range(4), 3))),
}


def census(packet, menu, masks):
    result = {}
    for layout in menu:
        a, w, c, v = layout
        indices = flank_indices(layout)
        described = [(tuple(row[pos] for pos in indices), row[a:a + w], row[c:c + v])
                     for row in packet]
        for mask in masks:
            groups = defaultdict(list)
            for panel, (flanks, lword, rword) in enumerate(described):
                key = tuple(flanks[i] for i in mask)
                groups[key].append((panel, lword, rword))
            for key, group in groups.items():
                if len(group) < 3:
                    continue
                by_corner = defaultdict(list)
                for panel, left, right in group:
                    by_corner[left, right].append(panel)
                if len(by_corner) < 3:
                    continue
                for lx in combinations(sorted({a for a, _ in by_corner}), 2):
                    for rx in combinations(sorted({b for _, b in by_corner}), 2):
                        panels = tuple(tuple(by_corner.get((l, r), ())) for l in lx for r in rx)
                        if sum(map(bool, panels)) >= 3:
                            result[layout, mask, key, lx, rx] = panels
    return result


def replay_tables(packet, menu, masks):
    triples = []
    for triple in combinations(packet, 3):
        equal = sum(1 << p for p in range(1, 33) if triple[0][p] == triple[1][p] == triple[2][p])
        triples.append((equal, triple))
    result = {}
    for layout in menu:
        a, w, c, v = layout
        boundaries = (a - 1, a + w, c - 1, c + v)
        for mask in masks:
            points = [boundaries[i] for i in mask]
            flanks = sum(1 << p for p in points)
            keys = set()
            for equal, rows in triples:
                if equal & flanks != flanks:
                    continue
                corners = {(row[a:a + w], row[c:c + v]) for row in rows}
                if len(corners) != 3:
                    continue
                lx = tuple(sorted({left for left, _ in corners}))
                rx = tuple(sorted({right for _, right in corners}))
                if len(lx) == len(rx) == 2:
                    keys.add((tuple(rows[0][p] for p in points), lx, rx))
            for key, lx, rx in keys:
                panels = [[] for _ in range(4)]
                for panel, row in enumerate(packet):
                    left = row[a:a + w]
                    right = row[c:c + v]
                    if left in lx and right in rx and all(row[p] == k for p, k in zip(points, key)):
                        panels[2 * lx.index(left) + rx.index(right)].append(panel)
                result[layout, mask, key, lx, rx] = tuple(map(tuple, panels))
    return result


def complete_splits(panels):
    corners = {p: corner for corner, members in enumerate(panels) for p in members}
    passing = []
    for held in combinations(range(9), 3):
        train_corners = {c for p, c in corners.items() if p not in held}
        held_corners = {c for p, c in corners.items() if p in held}
        if len(train_corners) >= 3 and len(held_corners) >= 2 and train_corners & held_corners:
            passing.append(held)
    return passing


def summarize(tables):
    occupancy = Counter(sum(bool(group) for group in panels) for panels in tables.values())
    full_replicated = []
    for key, panels in sorted(tables.items()):
        if not all(panels) or max(map(len, panels)) < 2:
            continue
        layout, mask, delim, left, right = key
        splits = complete_splits(panels)
        assert splits
        full_replicated.append({"layout": layout, "flank_mask": mask, "flanks": delim,
                                "left_values": left, "right_values": right, "panels": panels,
                                "six_three_splits": len(splits)})
    return {"occupied_counts": dict(occupancy), "complete_replicated": len(full_replicated),
            "first_certificates": full_replicated[:8]}


def change_flank(packet, position, case):
    rng = random.Random(f"W194|oracle-flank|{case}")
    used = set()
    result = []
    for row in packet:
        forbidden = used | {row[position - 1], row[position], row[position + 1]}
        new = rng.choice([glyph for glyph in range(83) if glyph not in forbidden])
        result.append(row[:position] + (new,) + row[position + 1:])
        used.add(new)
    return tuple(result)


def main():
    started = utc()
    t = time.perf_counter()
    cpu = time.process_time()
    packet = physical_bodies()
    eye = {}
    controls = []
    for family, (menu, masks) in FAMILIES.items():
        tables = census(packet, menu, masks)
        assert replay_tables(packet, menu, masks) == tables
        eye[family] = {"geometries": len(menu), "flank_masks": len(masks),
                       "explicit_menu_count": len(menu) * len(masks), **summarize(tables)}
        for case in range(CASES):
            layout, arms = plants(case, menu, f"oracle-{family}")
            ignored = case % 4
            for arm in ("two_slot", "locked"):
                synthetic = arms[arm]
                if family == "three_flank":
                    synthetic = change_flank(synthetic, flank_indices(layout)[ignored], case)
                scored = census(synthetic, menu, masks)
                assert replay_tables(synthetic, menu, masks) == scored
                grade = summarize(scored)
                correct = any(row["layout"] == layout for row in grade["first_certificates"])
                if not correct:
                    correct = any(key[0] == layout and all(panels) and max(map(len, panels)) >= 2
                                  for key, panels in scored.items())
                controls.append({"family": family, "case": case, "arm": arm, "planted_layout": layout,
                                 "true_layout_complete": correct, **grade})
    conditional = None
    if any(row["complete_replicated"] for row in eye.values()):
        main_receipt = read("primary")
        count = complete = 0
        for row in main_receipt["controls"]:
            simulated, tries = matched(packet, row["number"], main_receipt["fixed_through"])
            assert tries == row["tries"]
            if simulated is None:
                continue
            count += 1
            hit = False
            for menu, masks in FAMILIES.values():
                tables = census(simulated, menu, masks)
                assert replay_tables(simulated, menu, masks) == tables
                hit |= bool(summarize(tables)["complete_replicated"])
            complete += hit
        conditional = {"controls_scored": count, "passes": complete,
                       "inclusive_tail": (1 + complete) / (1 + count)}
    result = {"eye": eye, "plants": controls, "matched_if_needed": conditional,
              "run": {"start": started, "end": utc(), "seconds": time.perf_counter() - t,
                      "cpu_seconds": time.process_time() - cpu}}
    save("oracle", result)
    print({"eye": eye, "matched_if_needed": conditional, "run": result["run"]})


if __name__ == "__main__":
    main()
