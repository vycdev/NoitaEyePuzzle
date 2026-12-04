"""Forecast the fixed Manala destination from another, disjoint atlas copy."""
from collections import Counter
from itertools import permutations, product
import random
from time import perf_counter

from scripts.work.W134.framing import eye_bodies, passages
from scripts.work.W318 import replay, screen, transport

SEED = 31821024
NULL_SEED = 318210399
DRAWS = 399


def disjoint_geometry(rows):
    by_name = {}
    for train, target in permutations(rows, 2):
        train_panels = tuple(panel for panel, _ in train.legs)
        target_panels = tuple(panel for panel, _ in target.legs)
        if train_panels != target_panels:
            continue
        tests = [(x + train.width <= y or y + target.width <= x)
                 for (_, x), (_, y) in zip(train.legs, target.legs)]
        assert tests == [not set(range(x, x + train.width)).intersection(range(y, y + target.width))
                         for (_, x), (_, y) in zip(train.legs, target.legs)]
        if all(tests):
            by_name[train.identifier, target.identifier] = (train, target)
    return by_name


def training_edges(rows):
    a, b = rows
    edges = set(zip(a, b))
    return dict(edges) if len(edges) == len(set(a)) == len(set(b)) else None


def grade(external, excerpt, assignment, verify=False):
    first, second = excerpt
    chart = training_edges(external)
    forecasts = tuple((j, chart[first[j]], second[j]) for j in range(8, 12)
                      if chart is not None and first[j] in chart)
    complete = tuple(seq + guide for seq, guide in zip(excerpt, external))
    status = transport.evaluate(*complete, 0, assignment, True)
    if verify:
        assert status == transport.oracle(*complete, 0, assignment, True)
        if chart is not None:
            direct = tuple((j, external[1][external[0].index(first[j])], second[j])
                           for j in range(8, 12) if first[j] in external[0])
            assert direct == forecasts
    if status[1]:
        assert status[1] == tuple((j - 8, expected, seen) for j, expected, seen in forecasts)
    return status[0], forecasts, transport.qualifies(status)


def controls():
    rng = random.Random(SEED)
    summary = []
    for trial in range(24):
        law = screen.LAWS[trial % 2]
        order = trial // 2 % 2
        for _ in range(4096):
            coordinates = dict(zip(screen.TOKENS, rng.sample(range(83), 17)))
            table = rng.sample(range(83), 83)
            target_l = tuple(coordinates[name] for name in replay.SOURCES[order])
            target_r = tuple(table[coordinates[name]] for name in replay.SOURCES[order ^ 1])
            named = [coordinates[unit] for unit in (*screen.TAIL[:4], screen.TAIL[-1])]
            train_l = tuple(named + rng.sample(sorted(set(range(83)) - set(coordinates.values())), 23))
            train_r = tuple(table[x] for x in train_l)
            bad_train = (train_r[1], train_r[0], *train_r[2:])
            unused = sorted(set(range(83)) - (set(train_r) | set(target_r)))
            bad_target = target_r[:-1] + (rng.choice(unused),)
            raw = [(tuple((glyph + start + j) % 83 if law == "minus_index" else glyph
                          for j, glyph in enumerate(coords)), start)
                   for coords, start in ((target_l, 15), (target_r, 28), (bad_target, 28),
                                         (train_l, 52), (train_r, 55), (bad_train, 55))]
            if all(all(a != b for a, b in zip(body, body[1:])) for body, _ in raw):
                break
        else:
            raise RuntimeError("Could not build a legal disjoint-chart control")
        left, right, changed, from_a, from_b, swapped = [transport.normalize(seq, law, start) for seq, start in raw]
        good = grade((from_a, from_b), (left, right), order, True)
        fault1 = grade((from_a, swapped), (left, right), order, True)
        fault2 = grade((from_a, from_b), (left, changed), order, True)
        assert good[2] and all(x == y for _, x, y in good[1])
        assert not fault1[2] and len(fault1[1]) == 4 and sum(x != y for _, x, y in fault1[1]) == 2
        assert not fault2[2] and fault2[:2] == ("tail", good[1])
        summary.append((law, order, good, fault1, fault2))
    return summary


def observed_windows(rows, bodies):
    return {(row.identifier, law): tuple(transport.normalize(bodies[panel][start:start + row.width], law, start)
                                         for panel, start in row.legs)
            for row, law in product(rows, screen.LAWS)}


def menu(geometry, catalog, remap=None, verify=False, physical=None):
    counts, records, pairs = Counter(), [], set()
    for (train_id, target_id), (train, target) in geometry.items():
        for law, shift, assignment in product(screen.LAWS, range(target.width - 15), (0, 1)):
            external = catalog[train_id, law]
            if remap is not None:
                external = external[0], tuple(remap[train_id][rank] for rank in external[1])
            excerpt = tuple(seq[shift:shift + 16] for seq in catalog[target_id, law])
            stage, forecasts, yes = grade(external, excerpt, assignment, verify)
            counts[law, "total"] += 1
            counts[law, stage] += 1
            counts[law, f"opportunity_{len(forecasts)}"] += 1
            counts[law, "qualified"] += yes
            if shift in (0, 4):
                counts[law, "registered_total"] += 1
                counts[law, "registered_qualified"] += yes
            if yes:
                pairs.add(tuple(sorted(panel for panel, _ in target.legs)))
            if verify:
                witnesses = []
                for j, expected, seen in forecasts:
                    entries = []
                    rel = external[0].index(excerpt[0][j])
                    tail_type = replay.SOURCES[0][j]
                    for leg, (panel, start) in enumerate(target.legs):
                        at = start + shift + j
                        train_at = train.legs[leg][1] + rel
                        pupil, digits, raw = physical[panel][at]
                        t_pupil, t_digits, t_raw = physical[panel][train_at]
                        first_value = (raw - at) % 83 if law == "minus_index" else raw
                        train_value = (t_raw - train_at) % 83 if law == "minus_index" else t_raw
                        assert first_value == excerpt[leg][j] and train_value == external[leg][rel]
                        assert int(digits, 5) == raw and int(t_digits, 5) == t_raw
                        entries.append(((at, pupil, digits, raw), (train_at, t_pupil, t_digits, t_raw)))
                    witnesses.append((tail_type, expected, seen, entries))
                records.append((train_id, target_id, law, shift, assignment, stage, witnesses, yes))
    score = screen.matched_pairs(pairs)
    assert score == replay.matching(pairs)
    return counts, records, score


def main():
    start, begin = screen.utc(), perf_counter()
    plants = controls()
    hashes = {}
    atlas, bodies = passages(hashes), eye_bodies(hashes)
    physical = replay.physical_bodies()
    assert bodies == {panel: tuple(cell[-1] for cell in sequence) for panel, sequence in physical.items()}
    geometry = disjoint_geometry(atlas)
    catalog = observed_windows(atlas, bodies)
    counts, records, score = menu(geometry, catalog, verify=True, physical=physical)
    rng = random.Random(NULL_SEED)
    train_ids = sorted({train for train, _ in geometry})
    exposure = {key: value for key, value in counts.items() if key[1].startswith("opportunity")}
    null = []
    for _ in range(DRAWS):
        remap = {train: rng.sample(range(83), 83) for train in train_ids}
        changes, _, size = menu(geometry, catalog, remap)
        assert exposure == {key: value for key, value in changes.items() if key[1].startswith("opportunity")}
        null.append([size, changes["raw", "qualified"], changes["minus_index", "qualified"]])
    tail = 1 + sum(value >= score for value, _, _ in null)
    screen.write_receipt("disjoint.json", {
        "start": start, "end": screen.utc(), "seconds": perf_counter() - begin, "inputs": hashes,
        "plant_seed": SEED, "plants": plants, "geometry": list(geometry),
        "eye_counts": [[*key, value] for key, value in sorted(counts.items())],
        "eye_records": records, "eye_score": score, "null_seed": NULL_SEED, "nulls": null,
        "inclusive_tail": [tail, DRAWS + 1], "lead": score >= 2 and tail / (DRAWS + 1) <= .05,
    })
    print("seconds", perf_counter() - begin, "geometry", len(geometry), "eye", counts, "tail", tail)


if __name__ == "__main__":
    main()
