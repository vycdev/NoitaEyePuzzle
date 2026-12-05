"""Test separate native-orientation clocks on the W388 charter placements."""

import argparse
from collections import Counter, defaultdict
from itertools import combinations, product
import json
from random import Random
from time import perf_counter

from advances import LAYOUTS, menu, rotations, verify_menu
from replay import load_physical, pattern, reconstitute
from run import revalue
from screen import GLYPHS, RESULTS, bind, branch_labels, freeze_digest, load_csv


SEED = 2026120538811
SIZE = len(GLYPHS)
LANES = ("up", "down")


def clocks(panel):
    counters = dict.fromkeys(LANES, 0)
    local = []
    for cell in panel[1:]:
        assert cell.direction in counters
        local.append(counters[cell.direction])
        counters[cell.direction] += 1
    return tuple(local)


def observations(trial, panel):
    count = clocks(panel)
    grouped = {kind: [] for kind in LANES}
    for field in (trial.title, trial.maxim):
        for t, letter in enumerate(field.text, field.start):
            cell = panel[t+1]
            grouped[cell.direction].append((t, count[t], cell.glyph, letter, field == trial.maxim))
    return grouped


def physical_check(rows, physical):
    for lane, points in rows.items():
        for t, clock, glyph, _, _ in points:
            assert physical[t+1].direction == lane
            assert physical[t+1].glyph == glyph
            assert sum(cell.direction == lane for cell in physical[1:t+1]) == clock


def fits(points, table):
    names = tuple(point[3] for point in points)
    glyphs = tuple(point[2] for point in points)
    clock = tuple(point[1] for point in points)
    first, locked = {}, None
    for i, letter in enumerate(names):
        prior = first.setdefault(letter, i)
        if prior != i and (clock[i] - clock[prior]) % SIZE:
            locked = (glyphs[i] - glyphs[prior]) * pow((clock[i] - clock[prior]) % SIZE, -1, SIZE) % SIZE
            break
    output = {}
    alternatives = (locked,) if locked is not None else GLYPHS
    for step in alternatives:
        corrected = tuple((g - step*t) % SIZE for g, t in zip(glyphs, clock))
        chart, _ = bind(names, corrected)
        if chart is not None:
            output[step] = chart
            assert tuple((chart[c] + step*t) % SIZE for c, t in zip(names, clock)) == glyphs
    required = pattern(names)
    replayed = {
        step for step, view in enumerate(table)
        if pattern(tuple(view[t][glyph] for t, glyph in zip(clock, glyphs))) == required
    }
    assert set(output) == replayed
    return output


def transfer(train, held, held_points, steps):
    forecasts = 0
    complete = True
    for lane, step in zip(LANES, steps):
        left = train[lane][step]
        right = held[lane][step]
        reverse = {value: name for name, value in left.items()}
        for name, value in right.items():
            complete &= left.get(name, value) == value and reverse.get(value, name) == name
        predicted = [name in left for _, _, _, name, maxim in held_points[lane] if maxim]
        forecasts += sum(predicted)
        direct = list(left)
        glyphs = list(left.values())
        for _, count, value, name, _ in held_points[lane]:
            direct.append(name)
            glyphs.append((value - step*count) % SIZE)
        assert (pattern(tuple(direct)) == pattern(tuple(glyphs))) == all(
            left.get(name, value) == value and reverse.get(value, name) == name
            for name, value in right.items()
        )
    return complete, forecasts


def qualification(panels, coordinates, shapes, trials, table):
    rng = Random(SEED)
    controls = []
    for i, layout in enumerate(LAYOUTS):
        group = [trial for trial in trials if trial.layout == layout]
        for k in range(5):
            a = group[(17*k + i) % len(group)]
            opposite = [
                trial for trial in group if trial.panel != a.panel
                and panels[trial.panel][trial.maxim.start+1].direction
                != panels[a.panel][a.maxim.start+1].direction
            ]
            if k % 2 and opposite:
                b = opposite[-1]
            else:
                b = next(trial for trial in reversed(group) if trial.panel != a.panel)
            steps = tuple(rng.sample(GLYPHS[1:], 2)) if k else (0, 7)
            alphabet = sorted(set(a.title.text + a.maxim.text))
            charts = {lane: dict(zip(alphabet, rng.sample(GLYPHS, len(alphabet)))) for lane in LANES}
            stored = []
            for side, trial in enumerate((a, b)):
                panel = panels[trial.panel]
                local = observations(trial, panel)
                mutable = [panel[0].glyph, 66] + rng.choices(GLYPHS, k=len(panel)-2)
                for lane, step in zip(LANES, steps):
                    for t, clock, _, c, _ in local[lane]:
                        mutable[t+1] = (charts[lane][c] + step*clock) % SIZE
                packet = tuple(revalue(cell, glyph) for cell, glyph in zip(panel, mutable))
                restored = reconstitute(packet, coordinates[trial.panel], shapes[trial.panel])
                local = observations(trial, restored)
                checked = {lane: fits(points, table) for lane, points in local.items()}
                physical_check(local, restored)
                for lane, step in zip(LANES, steps):
                    assert checked[lane][step] == {c: charts[lane][c] for _, _, _, c, _ in local[lane]}
                stored.append((restored, local, checked))

            branches = branch_labels(tuple(case[0] for case in stored))[1]
            assert branches[0] != branches[1]
            qualified, count = transfer(stored[0][2], stored[1][2], stored[1][1], steps)
            assert qualified
            genuine = 0
            presence = {lane: {c for _, _, _, c, _ in stored[0][1][lane]} for lane in LANES}
            for lane, points in stored[1][1].items():
                genuine += sum(maxim and name in presence[lane] for _, _, _, name, maxim in points)
            assert count == genuine and count >= 10

            held, points, _ = stored[1]
            lane = LANES[k % 2]
            step = steps[k % 2]
            ax, bx = next((ix, jx) for ix, jx in combinations(range(len(points[lane])), 2)
                          if points[lane][ix][3] == points[lane][jx][3])
            t, clock, raw, _, _ = points[lane][bx]
            free = next(g for g in GLYPHS if g not in charts[lane].values())
            new = (free + step*clock) % SIZE
            assert raw != new and points[lane][ax][0] != t
            changed = list(held)
            changed[t+1] = revalue(changed[t+1], new)
            rebuilt = reconstitute(tuple(changed), coordinates[b.panel], shapes[b.panel])
            assert step not in fits(observations(b, rebuilt)[lane], table)
            controls.append({"layout": layout, "step_up_down": steps, "placements": (a.key, b.key),
                             "checked_predictions": count, "maxim_starts_reversed": b in opposite,
                             "corrupted_lane": lane, "changed_body_cell": t})
    return controls


def run(started_utc):
    before = perf_counter()
    indexed = load_csv()
    physical, coordinates, shapes = load_physical()
    assert indexed == physical
    trials = menu(indexed)
    verify_menu(physical, trials)
    tables = rotations(max(map(len, indexed)) - 1)
    controls = qualification(physical, coordinates, shapes, trials, tables)
    cohorts = defaultdict(Counter)
    _, branches = branch_labels(indexed)
    exact = defaultdict(list)
    for trial in trials:
        lane_rows = observations(trial, indexed[trial.panel])
        physical_check(lane_rows, physical[trial.panel])
        checked = {lane: fits(points, tables) for lane, points in lane_rows.items()}
        counts = cohorts[trial.layout]
        counts["placements"] += 1
        counts["local_up"] += bool(checked["up"])
        counts["local_down"] += bool(checked["down"])
        if all(checked.values()):
            counts["both_local"] += 1
            exact[trial.layout].append((trial, lane_rows, checked))

    survivors = []
    for layout, group in exact.items():
        for (train, train_rows, first), (held, held_rows, second) in product(group, repeat=2):
            if branches[train.panel] == branches[held.panel]:
                continue
            overlap = [sorted(first[lane].keys() & second[lane].keys()) for lane in LANES]
            for steps in product(*overlap):
                compatible, n = transfer(first, second, held_rows, steps)
                survivors.append({"training": train.key, "held": held.key, "steps": steps,
                                  "compatible": compatible, "maxim_predictions": n})
    receipt = {"started_utc": started_utc, "seconds": perf_counter() - before,
               "freeze_sha256": freeze_digest("lanes_freeze.md"), "control_seed": SEED,
               "controls": controls, "local_counts": cohorts, "transfers": survivors}
    (RESULTS / "lanes.json").write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
    print("seconds", receipt["seconds"], "controls", len(controls),
          "opposite orientation", sum(c["maxim_starts_reversed"] for c in controls))
    for layout, counts in cohorts.items():
        print(layout, dict(counts))
    print("transfer attempts after local checks", len(survivors))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--started-utc", required=True, help="UTC from date -u")
    run(parser.parse_args().started_utc)
