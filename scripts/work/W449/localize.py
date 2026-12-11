"""W449 follow-up 2: rank only upward crossings across masks and seam offsets."""

import json
import math
import random
import time
from collections import Counter
from fractions import Fraction

import audit
from screen import (DRAWS, KEEP, RESULTS, SHELF, Reference, Score, cmp_exact, load_panels,
                    plant_pair, write, utc)

OFFSETS = (0, -1, 1, -2, 2)
MASKS = ("excluded", "admitted")
SEED = 4492026121112
PLANT_DRAWS = 399


def layouts(panels):
    output = []
    for panel in panels:
        joins = [i for i in range(1, len(panel.word)) if panel.row_ids[i] != panel.row_ids[i-1]]
        zones = {right+offset: i + 1 for i, offset in enumerate(OFFSETS) for right in joins}
        assert len(zones) == len(joins) * len(OFFSETS)
        by_mask = []
        for mask in MASKS:
            by_zone = [[] for _ in range(6)]
            for right in range(KEEP + 1, len(panel.word)):
                if mask == "excluded" and {right - 1, right} & panel.atlas:
                    continue
                by_zone[zones.get(right, 0)].append(right)
            by_mask.append(by_zone)
        output.append(by_mask)
    return output


def evaluate(packet, geometry):
    cubes = [[[[[0, 0] for _ in range(4)] for _ in range(6)]
              for _ in MASKS] for _ in range(2)]
    for p, (word, layouts_for_panel) in enumerate(zip(packet, geometry)):
        half = cubes[p >= 6]
        for mask, groups in enumerate(layouts_for_panel):
            for zone, indices in enumerate(groups):
                group = half[mask][zone]
                for i in indices:
                    src = SHELF[word[i-1]]
                    group[src][0] += 1
                    group[src][1] += SHELF[word[i]] > src
    halves = []
    for half in cubes:
        halves.append([upward(group[0], group[i+1]) for group in half for i in range(5)])
    return halves


def upward(within, joins):
    strata = tuple((*w, *n) for w, n in zip(within, joins))
    expected, variance, total, observed = 0.0, 0.0, 0, 0
    for w, y, n, c in strata:
        if w:
            p = y / w
            expected += n * p
            variance += n * p * (1 - p)
            total += y + c
            observed += c
    z = (observed - expected) / math.sqrt(variance) if variance else None
    return Score(strata, observed, expected, variance, total, z)


def selection(stats):
    train, held = stats
    winner = None
    for i, score in enumerate(train):
        if score.z is None:
            continue
        if winner is None:
            winner = i
            continue
        old = train[winner]
        if math.isclose(score.z, old.z, rel_tol=1e-12, abs_tol=1e-12):
            if cmp_exact(score, old) > 0:
                winner = i
        elif score.z > old.z:
            winner = i
    return (None, None, None) if winner is None else (winner, train[winner], held[winner])


def cutoff(a, b):
    if b is None or b.z is None:
        return True
    if a is None or a.z is None:
        return False
    if math.isclose(a.z, b.z, rel_tol=1e-12, abs_tol=1e-12):
        return cmp_exact(a, b) >= 0
    return a.z >= b.z


def sim(packet, geometry, seed, draws, deadline, independent_geometry=None):
    rng = random.Random(seed)
    reference = Reference(packet, [range(KEEP)] * len(packet))
    score_rows = evaluate(packet, geometry)
    winner, train, held = selection(score_rows)
    selected, ge = Counter(), 0
    if independent_geometry is not None:
        exact = independent_scores(packet, independent_geometry)
        assert independent_select(exact) == winner
        for fast, ref in zip(score_rows, exact):
            for (order, strata), value in zip(ref, fast):
                assert tuple(map(tuple, strata)) == value.strata
                if order is None:
                    assert value.z is None
                else:
                    z = ((order > 0) - (order < 0)) * float(abs(order))**.5
                    assert abs(z - value.z) < 1e-10
    for i in range(draws):
        if i % 16 == 0 and time.monotonic() > deadline:
            raise TimeoutError(f"{i}/{draws} localization null draws")
        draw = reference.draw(rng)
        idx, _, h = selection(evaluate(draw, geometry))
        ge += cutoff(h, held)
        selected[str(idx)] += 1
        if independent_geometry is not None:
            independent = independent_scores(draw, independent_geometry)
            independently_selected = independent_select(independent)
            assert independently_selected == idx
            null_order = independent[1][idx][0] if idx is not None else None
            observed_order = exact[1][winner][0] if winner is not None else None
            assert cutoff(h, held) == (observed_order is None or
                                       (null_order is not None and null_order >= observed_order))
    p = (1 + ge) / (draws + 1)
    called = (winner is not None and OFFSETS[winner % 5] == 0 and train.z > 0
              and held.z is not None and held.z > 0 and train.sufficient() and held.sufficient()
              and p <= .05)
    result = dict(selection=winner, null_at_least=ge, draws=draws, inclusive_p=p,
                  call=called, null_selections=selected)
    if independent_geometry is not None:
        result["eye_scores"] = [[s.report() for s in half] for half in score_rows]
    else:
        result["training_z"] = train.z if train else None
        result["held_z"] = held.z if held else None
    return result


def independent_layout(physical):
    all_zones = []
    for panel in physical:
        seams = {i for i, join in audit.eligible(panel, include_atlas=True) if join}
        # Native seams at the opening edge may contribute later fake offsets.
        seams.update(i for i in range(1, len(panel["row_ids"]))
                     if panel["row_ids"][i] != panel["row_ids"][i-1])
        by_mask = []
        for admitted in (False, True):
            rightends = {right for right, _ in audit.eligible(panel, include_atlas=admitted)}
            shifted = [rightends & {i + shift for i in seams} for shift in OFFSETS]
            rest = rightends - set().union(*shifted)
            by_mask.append((sorted(rest), sorted((right, group) for group, subset in
                                                enumerate(shifted) for right in subset)))
        all_zones.append(by_mask)
    return all_zones


def independent_scores(packet, layout):
    data = [[[Counter() for _ in range(6)] for _ in MASKS] for _ in range(2)]
    for i, (word, masks) in enumerate(zip(packet, layout)):
        for mask, (background, shifted) in enumerate(masks):
            for right in background:
                pair = audit.EVENTS[word[right-1]][word[right]]
                data[i >= 6][mask][0][pair[0], pair[1][0]] += 1
            for right, group in shifted:
                pair = audit.EVENTS[word[right-1]][word[right]]
                data[i >= 6][mask][group+1][pair[0], pair[1][0]] += 1
    halves = []
    for half in data:
        metrics = []
        for groups in half:
            w = groups[0]
            for n in groups[1:]:
                strata = []
                for shelf in range(4):
                    strata.append([w[shelf, False] + w[shelf, True], w[shelf, True],
                                   n[shelf, False] + n[shelf, True], n[shelf, True]])
                ex = sum((Fraction(j * y, m) for m, y, j, _ in strata if m), Fraction(0))
                var = sum((Fraction(j * y * (m-y), m*m) for m, y, j, _ in strata if m),
                          Fraction(0))
                delta = sum(k for m, _, _, k in strata if m) - ex
                order = ((delta > 0) - (delta < 0)) * delta**2 / var if var else None
                metrics.append((order, strata))
        halves.append(metrics)
    return halves


def independent_select(halves):
    train = halves[0]
    c = [(order, -i) for i, (order, _) in enumerate(train) if order is not None]
    return -max(c)[1] if c else None


def unit_census(physical):
    scopes = {name: Counter() for name in ("whole", "post_opening", "post_atlas")}
    join_totals = Counter()
    witnesses = []
    for panel in physical:
        for i in range(1, len(panel["word"])):
            left, right = panel["word"][i-1:i+1]
            join = panel["row_ids"][i] != panel["row_ids"][i-1]
            masks = ["whole"]
            if i >= KEEP+1:
                masks.append("post_opening")
                if {i-1, i}.isdisjoint(panel["protected"]):
                    masks.append("post_atlas")
            if join:
                join_totals.update(masks)
            if abs(left-right) == 1 and max(left, right) in (25, 50, 75):
                key = f"{max(left, right)}_{'up' if right > left else 'down'}_{'join' if join else 'within'}"
                for m in masks:
                    scopes[m][key] += 1
                witnesses.append(dict(panel=panel["name"], right_index=i, pair=[left, right], scopes=masks))
    return dict(counts=scopes, all_join_counts=join_totals, witnesses=witnesses)


def main():
    start, tick = utc(), time.monotonic()
    report = dict(start_utc=start, menu=[(mask, off) for mask in MASKS for off in OFFSETS])
    panels = load_panels()
    physical = audit.physical_geometry()
    geometry = layouts(panels)
    indep = independent_layout(physical)
    for ours, other in zip(geometry, indep):
        for groups, (background, shifted) in zip(ours, other):
            assert groups[0] == background
            assert set(shifted) == {(right, group) for group, sites in enumerate(groups[1:])
                                     for right in sites}
    report["unit_census"] = unit_census(physical)
    report["outcomes"] = []
    try:
        deadline = tick + 300
        report["eye"] = sim([p.word for p in panels], geometry, SEED, DRAWS, deadline, indep)
        master = json.loads((RESULTS / "calibrate.json").read_text(encoding="utf-8"))
        for row in master["cases"]:
            packet = plant_pair(panels, row["seed"])
            result = {arm: sim(w, geometry, row[arm]["seed"], PLANT_DRAWS, deadline)
                      for arm, w in zip(("adjusted", "random_phase"), packet)}
            report["outcomes"].append(dict(index=row["index"], **result))
        report["call_counts"] = [sum(row[arm]["call"] for row in report["outcomes"])
                                 for arm in ("adjusted", "random_phase")]
    except TimeoutError as error:
        report["cap"] = str(error)
    report.update(end_utc=utc(), wall_seconds=time.monotonic()-tick)
    write(RESULTS / "localize.json", report)
    print(f"localize: {report['wall_seconds']:.2f}s", flush=True)


if __name__ == "__main__":
    main()
