"""Frozen two-chart W259 selector and supplied-track qualification."""

import argparse
import csv
import itertools
import json
import random
import re
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path


ROOT = Path(__file__).resolve().parents[3]
ATLAS = ROOT / "notes/EYE_PASSAGE_CONTEXT_ATLAS_20261029.md"
RESULTS = ROOT / "results/work/W259"
BODIES = ("E1", "W1", "E2", "W2", "E3", "W3", "E4", "W4", "E5")
TRACK_SIZE = (42, 41)
LABELS = tuple(range(83))

sys.path.insert(0, str(ROOT / "scripts/work/W011"))
from recount import base5, canonical_to_master


def chart_orders():
    def down_tip_key(label):
        digits = (label // 25, label // 5 % 5, label % 5)
        return base5(canonical_to_master(digits, "down-tip"))

    return LABELS, tuple(sorted(LABELS, key=down_tip_key))


def rank_tables(orders):
    inverse = [{label: rank for rank, label in enumerate(order)} for order in orders]
    rng = random.Random(25901)
    yield tuple(tuple(inverse_chart[label] for label in LABELS) for inverse_chart in inverse)
    for _ in range(399):
        names = list(LABELS)
        rng.shuffle(names)
        yield tuple(tuple(inverse_chart[label] for label in names) for inverse_chart in inverse)


def load_rows():
    pattern = (r"^\| P(\d{2}) \| ([EW]\d) \[(\d+),(\d+)\) / ([EW]\d) "
               r"\[(\d+),(\d+)\) \| (-?\d+) \| (\d+) \|")
    rows = {}
    for line in ATLAS.read_text().splitlines():
        match = re.match(pattern, line)
        if match is None:
            continue
        index, left, a, end_a, right, b, end_b, offset, length = match.groups()
        index, a, end_a, b, end_b, offset, length = map(int, (index, a, end_a, b, end_b, offset, length))
        assert length == end_a - a == end_b - b and offset == b - a
        assert index not in rows
        if min(a, b) < 24:
            rows[index] = []
            continue
        pairs = []
        for step in range(length):
            pairs.append(tuple(sorted(((left, a + step), (right, b + step)), key=coordinate_key)))
        rows[index] = pairs
    assert tuple(rows) == tuple(range(1, 19))
    return rows


def coordinate_key(coordinate):
    body, index = coordinate
    return BODIES.index(body), index


def make_panel(rows):
    pairs = tuple(dict.fromkeys(pair for row in rows.values() for pair in row if pair is not None))
    positions = {pair: index for index, pair in enumerate(pairs)}
    steps = dict.fromkeys((positions[first], positions[second])
                          for row in rows.values() for first, second in zip(row, row[1:])
                          if first is not None and second is not None)
    adjacency = defaultdict(set)
    for a, b in pairs:
        adjacency[a].add(b)
        adjacency[b].add(a)
    triples = []
    for a in adjacency:
        later = sorted((b for b in adjacency[a] if coordinate_key(b) > coordinate_key(a)), key=coordinate_key)
        for b, c in itertools.combinations(later, 2):
            if c in adjacency[b]:
                triples.append((positions[a, b], positions[a, c], positions[b, c]))
    return {"pairs": pairs, "steps": tuple(steps), "triples": tuple(triples)}


def split(rows):
    train = {index: pairs for index, pairs in rows.items() if index <= 9}
    training_cells = {cell for pairs in train.values() for pair in pairs for cell in pair}
    later = {index: [pair if training_cells.isdisjoint(pair) else None for pair in pairs]
             for index, pairs in rows.items() if index > 9}
    # Keep masked entries as gaps when finding original-row adjacencies.
    return make_panel(train), make_panel(later), later


def bind(panel, values):
    return [(values[body_a][index_a], values[body_b][index_b])
            for (body_a, index_a), (body_b, index_b) in panel["pairs"]]


def offsets(labels, ranks):
    tracks, phases = [], []
    for source, target in labels:
        left, right = ranks[source], ranks[target]
        track = left % 2
        same_track = track == right % 2
        tracks.append(track if same_track else -1)
        phases.append((right // 2 - left // 2) % TRACK_SIZE[track] if same_track else None)
    return tracks, phases


def distance(first, second, modulus):
    difference = abs(first - second)
    return min(difference, modulus - difference)


def score(panel, labels, ranks):
    tracks, phases = offsets(labels, ranks)
    breaks = tracks.count(-1)
    steps = [distance(phases[i], phases[j], TRACK_SIZE[tracks[i]])
             for i, j in panel["steps"] if tracks[i] >= 0 and tracks[i] == tracks[j]]
    triples = sum(tracks[i] >= 0 and tracks[i] == tracks[j] == tracks[k] for i, j, k in panel["triples"])
    return {"pairs": len(tracks), "matched_pairs": len(tracks) - breaks, "breaks": breaks,
            "transitions": len(steps), "jumps": sum(step > 1 for step in steps), "covered_triples": triples}


def select(training):
    def merit(index):
        row = training[index]
        return row["matched_pairs"] + row["covered_triples"], -row["breaks"] - row["jumps"], -index

    return max(range(len(training)), key=merit)


def evidence(row):
    exposed = row["pairs"] >= 24 and row["transitions"] >= 8
    return (exposed, -row["breaks"] - row["jumps"], row["matched_pairs"], row["transitions"])


def experiment(panels, values, permutations, save_draws=False):
    train, held = panels
    train_values, held_values = bind(train, values), bind(held, values)
    training = [score(train, train_values, ranks) for ranks in permutations[0]]
    picked = select(training)
    evaluation = [score(held, held_values, ranks) for ranks in permutations[0]]
    observed = evidence(evaluation[picked])
    at_least = 0
    draws = []
    selected_counts = Counter()
    exposed_counts = 0
    for charts in permutations[1:]:
        chosen = select([score(train, train_values, ranks) for ranks in charts])
        rank = evidence(score(held, held_values, charts[chosen]))
        at_least += rank >= observed
        exposed_counts += rank[0]
        selected_counts[chosen] += 1
        if save_draws:
            draws.append([chosen, *rank])
    p = (1 + at_least) / len(permutations)
    result = {"training": training, "held_out": evaluation, "selected": picked,
              "rank": observed, "at_least": at_least, "p": p,
              "null_exposed": exposed_counts, "null_selected_counts": [selected_counts[i] for i in range(2)],
              "accepted": observed[0] and observed[1] == 0 and p <= .05}
    if save_draws:
        result["null_draws"] = draws
    return result


def plant(rows, graph, order, rng, case):
    starts = {body: rng.randrange(83) for body in BODIES}
    slopes = {body: rng.choice((5, 6)) for body in BODIES}
    slopes["E5"] = 11 - slopes["W4"]
    forced_track = {cell for pair in rows[18] for cell in pair}
    assigned = {}
    for component in graph:
        _, index = min(component, key=coordinate_key)
        track = (case // 2) % 2 if not forced_track.isdisjoint(component) else ((index // 6) + rng.randrange(2)) % 2
        assigned.update(dict.fromkeys(component, track))
    values = {}
    for body in BODIES:
        stream = []
        for index in range(112):
            track = assigned.get((body, index), (index // 6 + case) % 2)
            phase = (starts[body] + index * slopes[body]) % TRACK_SIZE[track]
            stream.append(order[2 * phase + track])
        values[body] = stream
    assert all(all(a != b for a, b in zip(stream, stream[1:])) for stream in values.values())
    return values, slopes


def copy_components(rows):
    neighbors = defaultdict(set)
    for a, b in itertools.chain.from_iterable(rows.values()):
        neighbors[a].add(b)
        neighbors[b].add(a)
    unvisited = set(neighbors)
    components = []
    for origin in sorted(neighbors, key=coordinate_key):
        if origin not in unvisited:
            continue
        component = {origin}
        frontier = [origin]
        while frontier:
            related = neighbors[frontier.pop()] - component
            component.update(related)
            frontier.extend(related)
        components.append(component)
        unvisited.difference_update(component)
    assert not unvisited
    return components


def mutate(values, order, other_track):
    values = {body: stream[:] for body, stream in values.items()}
    stream = values["E5"]
    phase, track = divmod(order.index(stream[32]), 2)
    if other_track:
        track = 1 - track
        while order[2 * (phase % TRACK_SIZE[track]) + track] in (stream[31], stream[33]):
            phase += 1
    else:
        phase += 4
    stream[32] = order[2 * (phase % TRACK_SIZE[track]) + track]
    assert stream[32] not in (stream[31], stream[33])
    return values


def cycle_control(rows, rng, slopes):
    offsets_83 = {body: rng.randrange(83) for body in BODIES}
    values = {body: [(offsets_83[body] + index * slopes[body]) % 83 for index in range(112)] for body in BODIES}
    wraps = 0
    for row in rows.values():
        phases = [(values[b][j] - values[a][i]) % 83 for (a, i), (b, j) in row]
        for first, second in zip(phases, phases[1:]):
            assert distance(first, second, 83) <= 1
            wraps += abs(first - second) == 82
    return values, wraps


def qualify(rows, panels, orders, tables):
    components = copy_components(rows)
    results = []
    for case in range(24):
        chart = case % 2
        rng = random.Random(25902 + case)
        values, slopes = plant(rows, components, orders[chart], rng, case)
        results_for_case = {"seed": 25902 + case, "chart": chart}
        for name, packet in [("plant", values), ("one_swap", mutate(values, orders[chart], True)),
                             ("one_jump", mutate(values, orders[chart], False))]:
            results_for_case[name] = experiment(panels, packet, tables)
        cycle, wraps = cycle_control(rows, rng, slopes)
        results_for_case["one_cycle"] = experiment(panels, cycle, tables)
        results_for_case["one_cycle_wrap_steps"] = wraps
        held = panels[1]
        tracks, phases = offsets(bind(held, values), tables[0][chart])
        results_for_case["plant_nonzero_steps"] = sum(
            tracks[i] >= 0 and tracks[i] == tracks[j] and phases[i] != phases[j] for i, j in held["steps"])
        results_for_case["plant_wrap_steps"] = sum(
            tracks[i] >= 0 and tracks[i] == tracks[j] and abs(phases[i] - phases[j]) == TRACK_SIZE[tracks[i]] - 1
            for i, j in held["steps"])
        results.append(results_for_case)
    for result in results:
        assert result["plant"]["selected"] == result["chart"] and result["plant"]["accepted"], result
        swapped = result["one_swap"]["held_out"][result["chart"]]
        jumped = result["one_jump"]["held_out"][result["chart"]]
        assert (swapped["breaks"], swapped["jumps"]) == (1, 0), result
        assert (jumped["breaks"], jumped["jumps"]) == (0, 1), result
        assert not any(result[k]["accepted"] for k in ("one_swap", "one_jump", "one_cycle")), result
    assert sum(r["plant_wrap_steps"] for r in results) > 0
    assert sum(r["one_cycle_wrap_steps"] for r in results) > 0
    return results


def read_csv():
    names = {("east" if body[0] == "E" else "west") + body[1:]: body for body in BODIES}
    values = {body: [] for body in BODIES}
    with (ROOT / "data/derived/trigrams.csv").open(newline="") as handle:
        for row in csv.DictReader(handle):
            body = names[row["message"]]
            assert len(values[body]) == int(row["index"])
            label = int(row["value"])
            assert int(row["digits_base5"], 5) == label
            values[body].append(label)
    assert len(set(itertools.chain.from_iterable(values.values()))) == len(LABELS)
    assert sum(map(len, values.values())) == 1036 and all(v[1] == 66 for v in values.values())
    return {body: labels[1:] for body, labels in values.items()}


def receipt(panel, values, charts):
    labels = bind(panel, values)
    by_chart = [offsets(labels, chart) for chart in charts]
    return {"pairs": [[pair, labels[i], [[chart[label] for label in labels[i]] for chart in charts],
                       [[tracks[i], phases[i]] for tracks, phases in by_chart]]
                      for i, pair in enumerate(panel["pairs"])],
            "steps": [[i, j, [distance(phases[i], phases[j], TRACK_SIZE[tracks[i]])
                              if tracks[i] >= 0 and tracks[i] == tracks[j] else None
                              for tracks, phases in by_chart]] for i, j in panel["steps"]],
            "triples": panel["triples"]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("controls", "eye"))
    opts = parser.parse_args()
    start = time.perf_counter()
    rows = load_rows()
    train, held, held_rows = split(rows)
    orders = chart_orders()
    tables = tuple(rank_tables(orders))
    if opts.stage == "controls":
        result = {"plants": qualify(rows, (train, held), orders, tables), "qualified": True}
    else:
        assert json.loads((RESULTS / "controls.json").read_text())["qualified"]
        values = read_csv()
        result = experiment((train, held), values, tables, save_draws=True)
        result.update({"chart_orders": orders,
                       "row_pair_counts": {index: [len(row), sum(pair is not None for pair in held_rows[index])]
                                           if index > 9 else [len(row), len(row)] for index, row in rows.items()},
                       "coordinates": {"train": receipt(train, values, tables[0]),
                                       "held": receipt(held, values, tables[0])}})
    elapsed = time.perf_counter() - start
    (RESULTS / f"{opts.stage}.json").write_text(json.dumps(result, separators=(",", ":")) + "\n")
    summary = {k: v for k, v in result.items() if k not in ("coordinates", "null_draws", "plants", "chart_orders")}
    print(json.dumps({**summary, "elapsed_seconds": elapsed}))


if __name__ == "__main__":
    main()
