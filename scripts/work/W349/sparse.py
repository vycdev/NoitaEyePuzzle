"""Calibrate W349 on sparse plants preserving each panel's equality pattern."""

import argparse
import json
import random
import statistics
import time
from collections import defaultdict
from itertools import combinations
from pathlib import Path

import replay
import screen


DOSES = ((2, 3), (4, 6), (8, 12), (16, 24))
CASES_PER_DOSE = 32
SEED = 34904000
PREFIX_END = 25  # The raw frame and 24 body positions.
PACKETS = screen.ROOT / "generated/work_W349/sparse_packets.json"
OUT = screen.ROOT / "results/work/W349/sparse.json"


def shape(bodies, splits):
    variables = {}
    for panel, values in bodies.items():
        names = {glyph: i for i, glyph in enumerate(dict.fromkeys(values))}
        variables[panel] = [(panel, names[glyph]) for glyph in values]
    all_vars = {v for row in variables.values() for v in row}
    alias = {v: {v} for v in all_vars}
    for split in splits:
        for _, (a, i), (b, j) in split:
            if bodies[a][i] == bodies[b][j]:
                x, y = variables[a][i], variables[b][j]
                joined = alias[x] | alias[y]
                for v in joined:
                    alias[v] = joined
    roots = {v: min(group) for v, group in alias.items()}
    wire = {panel: [roots[v] for v in row] for panel, row in variables.items()}
    heads = {}
    neighbors = {v: set() for v in set(roots.values())}
    for panel, row in wire.items():
        for j in range(PREFIX_END):
            v, original = row[j], bodies[panel][j]
            assert heads.setdefault(v, original) == original
        for x, y in combinations(sorted(set(row)), 2):
            neighbors[x].add(y)
            neighbors[y].add(x)
    eligible = ([], [])
    for n, split in enumerate(splits):
        for i, (_, (a, j), (b, k)) in enumerate(split):
            x, y = wire[a][j], wire[b][k]
            assert (x == y) == (bodies[a][j] == bodies[b][k])
            if x != y:
                neighbors[x].add(y)
                neighbors[y].add(x)
                if x not in heads and y not in heads:
                    eligible[n].append((i, x, y))
    return wire, heads, neighbors, eligible


def choose_edges(eligible, doses, rng):
    coupled = []
    for split, dose in zip(eligible, doses):
        used = set()
        selected = []
        for i, a, b in rng.sample(split, len(split)):
            if a in used or b in used:
                continue
            used.update((a, b))
            selected.append((i, a, b))
            if len(selected) == dose:
                break
        if len(selected) != dose:
            return None
        coupled.append(selected)
    return coupled


def paint(palette, mapping, doses, context, rng):
    wire, heads, neighbors, eligible = context
    edges = choose_edges(eligible, doses, rng)
    if edges is None:
        return None
    old_prefix = list(dict.fromkeys(heads.values()))
    prefix = dict(zip(old_prefix, rng.sample(palette, len(old_prefix))))
    colored = {var: prefix[label] for var, label in heads.items()}
    class_pairs = [(a, b) for a in palette for b in palette if a != b and mapping[a] == mapping[b]]

    def forbidden(v):
        return {colored[w] for w in neighbors[v] if w in colored}

    for split in edges:
        for _, x, y in split:
            disallowed_x, disallowed_y = forbidden(x), forbidden(y)
            choices = [(a, b) for a, b in class_pairs if a not in disallowed_x and b not in disallowed_y]
            if not choices:
                return None
            colored[x], colored[y] = rng.choice(choices)
    for v in sorted(neighbors, key=lambda x: (-len(neighbors[x]), x)):
        if v in colored:
            continue
        disallowed = forbidden(v)
        choices = [x for x in palette if x not in disallowed]
        if not choices:
            return None
        colored[v] = rng.choice(choices)
    bodies = {panel: [colored[v] for v in values] for panel, values in wire.items()}
    if sorted({x for row in bodies.values() for x in row[1:]}) != palette:
        return None
    return bodies, [[edge[0] for edge in split] for split in edges]


def generate(dose_index, index, palette, context, classes, profiles):
    rng = random.Random(SEED + 100 * dose_index + index)
    for attempt in range(1, 65):
        law = rng.randrange(64)
        mapping = dict(zip(palette, classes[law]))
        positive = paint(palette, mapping, DOSES[dose_index], context, rng)
        if positive is not None:
            break
    else:
        return None
    bodies, selected = positive
    for wrong_attempt in range(1, 257):
        shuffled = rng.sample(palette, len(palette))
        candidate = dict(zip(shuffled, classes[law]))
        if screen.partition_key([candidate[x] for x in palette]) not in profiles:
            rename = dict(zip(palette, shuffled))
            wrong = {panel: [rename[x] for x in row] for panel, row in bodies.items()}
            return law, bodies, wrong, selected, attempt, wrong_attempt
    return None


def signature(values):
    seen = {}
    return tuple(seen.setdefault(x, len(seen)) for x in values)


def verify_packet(source, splits, synthetic, plant_keys=None):
    assert tuple(synthetic) == tuple(source)
    for panel, values in source.items():
        assert signature(synthetic[panel]) == signature(values)
        assert all(a != b for a, b in zip(synthetic[panel], synthetic[panel][1:]))
    assert signature(x for values in synthetic.values() for x in values[:PREFIX_END]) == signature(
        x for values in source.values() for x in values[:PREFIX_END]
    )
    for split in splits:
        baseline = screen.labels_for(source, split)
        current = screen.labels_for(synthetic, split)
        assert [x == y for x, y in baseline] == [x == y for x, y in current]
    if plant_keys is not None:
        mapping, selected = plant_keys
        for split, indices in zip(splits, selected):
            for i in indices:
                _, (a, j), (b, k) = split[i]
                x, y = synthetic[a][j], synthetic[b][k]
                assert x != y and mapping[x] == mapping[y]


def independent_replay(packets, source, splits, menu, permutations, palette, primary):
    independent_source, _ = replay.physical()
    independent_splits = replay.coordinates()
    assert independent_source == source and independent_splits == splits
    geometry = replay.geometry(primary)
    projections = [{label: tuple(sorted(row[label])) for label in palette} for row in geometry]
    for row, directions in zip(menu, projections):
        for a, b in combinations(palette, 2):
            assert (row[palette.index(a)] == row[palette.index(b)]) == (directions[a] == directions[b])
    renamings = [{v: palette[rename[i]] for i, v in enumerate(palette)} for rename in permutations]
    count = 0
    for case in packets:
        if case["index"] not in (0, CASES_PER_DOSE - 1):
            continue
        for arm in ("positive", "wrong"):
            bodies = case["packets"][arm]
            for panel in bodies:
                a = independent_source[panel]
                b = bodies[panel]
                assert all((a[i] == a[j]) == (b[i] == b[j]) for i, j in combinations(range(len(a)), 2))
            for stage in independent_splits:
                for _, (a, j), (b, k) in stage:
                    assert (independent_source[a][j] == independent_source[b][k]) == (bodies[a][j] == bodies[b][k])
            replay.plain_scores(bodies, independent_splits, projections, renamings, case["scores"][arm], False)
            count += 1
    return count


def run(utc):
    start = time.perf_counter()
    primary = json.loads(screen.OUTPUT.read_text(encoding="utf-8"))
    source = screen.read_bodies()
    splits, _ = screen.get_cells(screen.read_windows(), source)
    palette = primary["palette"]
    table = screen.project_table()
    menu = [tuple(row[glyph] for glyph in palette) for row in table]
    profiles = {screen.partition_key(c) for c in menu}
    collisions = screen.collision_index(menu)
    permutations = screen.relabelings(palette)
    context = shape(source, splits)
    cases = []
    receipts = []
    for d, dose in enumerate(DOSES):
        seeds = []
        per_dose = []
        for i in range(CASES_PER_DOSE):
            record = generate(d, i, palette, context, menu, profiles)
            seeds.append(SEED + 100 * d + i)
            if record is None:
                continue
            law, positive, wrong, chosen, n_attempt, n_wrong_attempt = record
            scores = {}
            for arm, bodies in (("positive", positive), ("wrong", wrong)):
                plant_keys = (dict(zip(palette, menu[law])), chosen) if arm == "positive" else None
                verify_packet(source, splits, bodies, plant_keys)
                scores[arm] = screen.evaluate(bodies, splits, palette, menu, collisions, permutations)
            per_dose.append({
                "index": i, "plant_setting": law, "train_and_holdout_forced_indices": chosen,
                "positive_attempts": n_attempt, "wrong_attempts": n_wrong_attempt, "scores": scores,
            })
            cases.append({
                "dose": dose, "index": i, "packets": {"positive": positive, "wrong": wrong}, "scores": scores,
            })
        eligible = len(per_dose)
        true_calls = sum(item["scores"]["positive"]["called"] for item in per_dose)
        false_calls = sum(item["scores"]["wrong"]["called"] for item in per_dose)
        scores = [item["scores"]["positive"] for item in per_dose]
        stable = sum(screen.partition_key(menu[item["plant_setting"]]) == screen.partition_key(menu[score["setting"]])
                     for item, score in zip(per_dose, scores))
        gains = [item["holdout_gain"] for item in scores]
        receipts.append({
            "dose": dose, "seeds": seeds, "eligible": eligible, "true_calls": true_calls, "false_calls": false_calls,
            "qualified": eligible == 32 and true_calls >= 26 and false_calls <= 4,
            "correct_selection_up_to_alias": stable,
            "positive_holdout_gain_min_med_max": [min(gains), statistics.median(gains), max(gains)] if gains else [],
            "cases": per_dose,
        })
    replay_count = independent_replay(cases, source, splits, menu, permutations, palette, primary)
    PACKETS.write_text(json.dumps(cases, separators=(",", ":")) + "\n", encoding="utf-8")
    record = {
        "utc_before_run": utc,
        "source_hashes": {str(path.relative_to(screen.ROOT)): screen.sha(path) for path in (
            screen.OUTPUT, screen.ATLAS_NOTE, screen.TRIGRAMS, screen.MESSAGES, Path(__file__),
        )},
        "regenerable_sparse_packet_sha256": screen.sha(PACKETS),
        "eligible_matching_edges_by_split": list(map(len, context[-1])),
        "independent_packets_replayed": replay_count,
        "doses": receipts,
        "elapsed_seconds": time.perf_counter() - start,
    }
    OUT.write_text(json.dumps(record, separators=(",", ":")) + "\n", encoding="utf-8")
    print({k: v for k, v in record.items() if k != "doses"})
    for row in receipts:
        print({k: v for k, v in row.items() if k not in ("cases", "seeds")})


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--utc", required=True, help="UTC timestamp from date -u")
    run(parser.parse_args().utc)
