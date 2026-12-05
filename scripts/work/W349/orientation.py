"""Frozen W349 follow-up for the reference frame of inverted triangles."""

import argparse
import csv
import itertools
import json
import random
import time
from collections import Counter, defaultdict
from pathlib import Path

import replay
import screen


MODES = ((False, False), (False, True), (True, False), (True, True))
SETTINGS = tuple(itertools.product(MODES, screen.SETTINGS))
OUTPUT = screen.ROOT / "results/work/W349/orientation.json"


def shapes():
    inferred = {p: [] for p in screen.PANELS}
    ids = dict(zip(screen.NAMES, screen.PANELS))
    with screen.TRIGRAMS.open(encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle):
            target = inferred[ids[row["message"]]]
            assert len(target) == int(row["index"])
            target.append(int(row["type"] == "down"))
    tables = json.loads(screen.MESSAGES.read_text(encoding="utf-8"))["messages"]
    from_coordinates = {
        panel: [t["coordinates"][0][0] % 2 for t in tables[name]["trigrams"]] for name, panel in ids.items()
    }
    assert inferred == from_coordinates
    return inferred


def extended_menu():
    base = screen.project_table()
    transforms = []
    for exchange, half_turn in MODES:
        shifted = []
        for a, b, c in itertools.product(range(5), repeat=3):
            if exchange:
                a, b = b, a
            if half_turn:
                a, b, c = ((d + 1) % 4 + 1 if d else 0 for d in (a, b, c))
            shifted.append(a * 25 + b * 5 + c)
        transforms.append(shifted)
    return [(line, [line[i] for i in transform]) for transform in transforms for line in base]


def placement_domain(bodies, kind):
    alphabet = sorted({(shape, v) for p in bodies for shape, v in zip(kind[p], bodies[p])})
    indices = {q: i for i, q in enumerate(alphabet)}
    seen_in = defaultdict(list)
    for shape, v in alphabet:
        seen_in[v].append(shape)
    strata = defaultdict(list)
    for v in sorted(seen_in):
        strata[tuple(seen_in[v])].append(v)
    return alphabet, indices, dict(sorted(strata.items()))


def renamed(strata, rng):
    result = {}
    for group in strata.values():
        result.update(zip(group, rng.sample(group, len(group))))
    return result


def typed_permutation(symbols, indices, rename):
    return [indices[shape, rename[v]] for shape, v in symbols]


def typed_pairs(bodies, kind, edges, indices):
    return [
        (indices[kind[a][i], bodies[a][i]], indices[kind[b][j], bodies[b][j]])
        for _, (a, i), (b, j) in edges
    ]


def evaluate(bodies, kind, splits, symbols, indices, menu, collisions, bijections, full=False):
    early, late = (typed_pairs(bodies, kind, stage, indices) for stage in splits)
    raw_early, raw_late = [sum(symbols[a][1] == symbols[b][1] for a, b in stage) for stage in (early, late)]
    typed_equals = sum(a == b for a, b in early)
    counts = Counter(tuple(sorted((a, b))) for a, b in early if a != b)
    final_counts = Counter(late)

    def train_chart(mapping):
        training = [typed_equals - raw_early] * len(menu)
        for (a, b), w in counts.items():
            for k in collisions[mapping[a]][mapping[b]]:
                training[k] += w
        i = max(range(len(menu)), key=training.__getitem__)
        return i, training[i], training

    def confirm(k, mapping):
        chart = menu[k]
        return sum(w for (a, b), w in final_counts.items() if chart[mapping[a]] == chart[mapping[b]]) - raw_late

    identity = range(len(symbols))
    found, best, train_scores = train_chart(identity)
    score = confirm(found, identity)
    gain_by_pair = Counter()
    for (a, b), (_, left, right) in zip(late, splits[1]):
        gain_by_pair[left[0], right[0]] += (menu[found][a] == menu[found][b]) - (symbols[a][1] == symbols[b][1])
    support = screen.panel_disjoint([pair for pair, gain in gain_by_pair.items() if gain > 0])
    result_null = []
    for bijection in bijections:
        i, best_null, _ = train_chart(bijection)
        result_null.append([i, best_null, confirm(i, bijection)])
    upper = 1 + sum(row[2] >= score for row in result_null)
    result = {
        "selected": found, "mode": found // 64, "turns": screen.SETTINGS[found % 64],
        "training_gain": best, "holdout_gain": score,
        "training_raw_equal": raw_early, "holdout_raw_equal": raw_late,
        "gain_by_holdout_panel_pair": {"/".join(pair): gain for pair, gain in gain_by_pair.items()},
        "disjoint_support": support, "tail_numerator": upper, "called": upper <= 20 and support,
    }
    if full:
        result["train_gains"] = train_scores
        result["holdout_gains"] = [confirm(k, identity) for k in range(len(menu))]
        result["null_selected"] = result_null
    return result


def class_preimages(selected, symbols):
    groups = (defaultdict(list), defaultdict(list))
    for (shape, v), key in zip(symbols, selected):
        groups[shape][key].append(v)
    return groups


def paint(bodies, kind, components, groups, rng):
    result = {p: [values[0]] + [None] * (len(values) - 1) for p, values in bodies.items()}
    for _, nodes in sorted(components.items()):
        viable_class = []
        for p, i in nodes:
            prohibited = {result[p][j] for j in (i - 1, i + 1) if j in range(len(result[p]))}
            choices = {}
            for cls, labels in groups[kind[p][i]].items():
                available = [v for v in labels if v not in prohibited]
                if available:
                    choices[cls] = available
            viable_class.append(choices)
        intersection = sorted(set.intersection(*(set(slot) for slot in viable_class)))
        if not intersection:
            return None
        copied = rng.choice(intersection)
        for (p, i), options in zip(nodes, viable_class):
            result[p][i] = rng.choice(options[copied])
    return result


def make_plant(i, bodies, kind, components, menu, symbols, indices, strata, all_partitions):
    rng = random.Random(34906000 + i)
    planted = (i % 4) * 64 + (64 * i + 32) // 24
    groups = class_preimages(menu[planted], symbols)
    for attempt in range(1, 65):
        positive = paint(bodies, kind, components, groups, rng)
        if positive is not None:
            break
    else:
        return planted, None, None, None
    for draws in range(1, 257):
        rename = renamed(strata, rng)
        inverse = {v: k for k, v in rename.items()}
        perm = typed_permutation(symbols, indices, inverse)
        wrong_classes = screen.partition_key([menu[planted][old] for old in perm])
        if wrong_classes not in all_partitions:
            twin = {p: [rename[x] for x in values] for p, values in positive.items()}
            return planted, positive, twin, [attempt, draws]
    return planted, positive, None, None


def independent_geometry(full_menu):
    vertical = [(0, 0, 1), (0, -1, 0), (0, 0, 1)]
    horizontal = [(1, 0, 0), (1, 0, 0), (0, 1, 0)]
    points = [(0, 0, 0), (1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)]
    turns180 = (0, 3, 4, 1, 2)
    for i, ((exchange, turn), settings) in enumerate(SETTINGS):
        for shape in (0, 1):
            row = []
            for rank in range(125):
                a, tail = divmod(rank, 25)
                b, c = divmod(tail, 5)
                slots = (b, a, c) if shape and exchange else (a, b, c)
                settings_rows = zip(vertical, horizontal, slots, settings)
                dot_set = frozenset(
                    replay.fold(v, h, turns180[d] if shape and turn else d, t)
                    for v, h, d, t in settings_rows
                )
                primary_mask = full_menu[i][shape][rank]
                assert dot_set == frozenset(dot for k, dot in enumerate(points) if primary_mask & (1 << k))
                row.append(dot_set)
            yield i, shape, row


def scalar(bodies, shapes_by_panel, stage, oracle, mappings, expected, full=False):
    edges = [[((shapes_by_panel[a][j], bodies[a][j]), (shapes_by_panel[b][k], bodies[b][k]))
              for _, (a, j), (b, k) in split] for split in stage]
    baselines = [sum(x[1] == y[1] for x, y in split) for split in edges]
    samples = []
    for rename in ({}, *mappings):
        if rename:
            scored = [[((a, rename[x]), (b, rename[y])) for (a, x), (b, y) in split] for split in edges]
        else:
            scored = edges
        train = [sum(chart[x] == chart[y] for x, y in scored[0]) - baselines[0] for chart in oracle]
        best = max(train)
        k = train.index(best)
        late = sum(oracle[k][a] == oracle[k][b] for a, b in scored[1]) - baselines[1]
        if not rename:
            expected_signature = [expected["selected"], expected["training_gain"], expected["holdout_gain"]]
            assert [k, best, late] == expected_signature
            evidence = Counter()
            for (_, (a, _), (b, _)), (x, y) in zip(stage[1], edges[1]):
                evidence[a, b] += (oracle[k][x] == oracle[k][y]) - (x[1] == y[1])
            assert {"/".join(pair): gain for pair, gain in evidence.items()} == expected["gain_by_holdout_panel_pair"]
            candidates = [{x, y} for (x, y), gain in evidence.items() if gain > 0]
            assert any(a.isdisjoint(b) for a, b in itertools.combinations(candidates, 2)) == expected["disjoint_support"]
            if full:
                assert train == expected["train_gains"]
                assert [sum(chart[x] == chart[y] for x, y in scored[1]) - baselines[1] for chart in oracle
                        ] == expected["holdout_gains"]
        else:
            samples.append([k, best, late])
    if full:
        assert samples == expected["null_selected"]
    assert 1 + sum(r[2] >= expected["holdout_gain"] for r in samples) == expected["tail_numerator"]
    assert (expected["tail_numerator"] <= 20 and expected["disjoint_support"]) == expected["called"]


def run(utc):
    start = time.perf_counter()
    bodies = screen.read_bodies()
    kind = shapes()
    stages, _ = screen.get_cells(screen.read_windows(), bodies)
    assert replay.coordinates() == stages and replay.physical()[0] == bodies
    symbols, indices, strata = placement_domain(bodies, kind)
    menu_full = extended_menu()
    menu = [[views[shape][v] for shape, v in symbols] for views in menu_full]
    partitions = {screen.partition_key(row) for row in menu}
    collisions = screen.collision_index(menu)
    rng = random.Random(34905001)
    rename_nulls = [renamed(strata, rng) for _ in range(399)]
    mappings = [typed_permutation(symbols, indices, m) for m in rename_nulls]
    components, _, forced = screen.atlas_components(stages, bodies)
    assert forced == 0
    oracle = [{} for _ in range(len(menu))]
    for setting, shape, row in independent_geometry(menu_full):
        oracle[setting].update({(shape, v): tuple(sorted(row[v])) for s, v in symbols if s == shape})
    controls = []
    replayed = 0
    for i in range(24):
        planted, positive, twin, attempts = make_plant(i, bodies, kind, components, menu, symbols, indices, strata, partitions)
        result = {"index": i, "plant_setting": planted, "generator_attempts": attempts}
        if attempts is not None:
            for side, packet in (("positive", positive), ("wrong", twin)):
                assert all(a != b for row in packet.values() for a, b in zip(row, row[1:]))
                assert all((s, v) in indices for p in packet for s, v in zip(kind[p], packet[p]))
                result[side] = evaluate(packet, kind, stages, symbols, indices, menu, collisions, mappings)
                if i < 4:
                    scalar(packet, kind, stages, oracle, rename_nulls, result[side])
                    replayed += 1
            assert all(menu[planted][a] == menu[planted][b]
                       for stage in stages for a, b in typed_pairs(positive, kind, stage, indices))
        controls.append(result)
    eye = evaluate(bodies, kind, stages, symbols, indices, menu, collisions, mappings, full=True)
    scalar(bodies, kind, stages, oracle, rename_nulls, eye, full=True)
    primary = json.loads(screen.OUTPUT.read_text(encoding="utf-8"))["eye"]
    assert eye["train_gains"][:64] == primary["train_gains"] and eye["holdout_gains"][:64] == primary["holdout_gains"]
    boot = {
        "utc_before_run": utc,
        "nominal_settings": len(menu), "distinct_partitions": len(partitions),
        "shape_support_strata": {str(k): len(v) for k, v in strata.items()},
        "different_shape_cells": [sum(kind[a][j] != kind[b][k] for _, (a, j), (b, k) in stage) for stage in stages],
        "eligible_controls": sum("wrong" in c for c in controls),
        "positive_calls": sum(c.get("positive", {}).get("called", False) for c in controls),
        "wrong_calls": sum(c.get("wrong", {}).get("called", False) for c in controls),
        "independent_geometry_cells": len(menu) * 125 * 2,
        "independent_replayed_control_packets": replayed,
        "eye": eye, "controls": controls,
        "source_hashes": {str(file.relative_to(screen.ROOT)): screen.sha(file)
                          for file in (Path(__file__), screen.OUTPUT, screen.ATLAS_NOTE, screen.TRIGRAMS, screen.MESSAGES)},
        "elapsed_seconds": time.perf_counter() - start,
    }
    OUTPUT.write_text(json.dumps(boot, separators=(",", ":")) + "\n", encoding="utf-8")
    print({k: v for k, v in boot.items() if k not in ("eye", "controls", "source_hashes")})
    print({k: v for k, v in eye.items() if k not in ("train_gains", "holdout_gains", "null_selected")})


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--utc", required=True, help="UTC timestamp from date -u")
    run(parser.parse_args().utc)
