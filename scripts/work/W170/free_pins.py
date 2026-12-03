"""Audit the atlas diagnostic with copy-preserving nulls and free chart selection."""

import random
import time
from collections import Counter, defaultdict

import replay
import trial

RELABEL_SEED = 20261303170
PLANT_SEED = 20261403170
NULLS = 199


def physical_edges(rows):
    edges = {}
    for id_, ((a, lo_a), (b, lo_b), count, _, _) in rows.items():
        for k in range(count):
            edge = ((a, lo_a + k), (b, lo_b + k))
            group = 0 if int(id_[1:]) <= 5 else 1
            assert edges.setdefault(edge, group) == group
    return edges


def components(edges):
    adjacency = defaultdict(set)
    for a, b in edges:
        adjacency[a].add(b)
        adjacency[b].add(a)
    seen, groups = set(), []
    for root in sorted(adjacency):
        if root in seen:
            continue
        component, todo = {root}, [root]
        while todo:
            for neighbor in sorted(adjacency[todo.pop()] - component):
                component.add(neighbor)
                todo.append(neighbor)
        groups.append(tuple(sorted(component)))
        seen.update(component)
    return groups


def independently_join_edges(edges):
    joined = []
    for a, b in edges:
        old = [component for component in joined if a in component or b in component]
        joined = [component for component in joined if component not in old]
        joined.append({a, b}.union(*old))
    return {frozenset(component) for component in joined}


def free_pin_bounds(packet, edges, groups, charts, step):
    used = set().union(*groups)
    tables = trial.inverse(charts)
    options = {
        (name, t): {(table[packet[name][t]] - step * t) % 83 for table in tables}
        for name, t in used
    }
    # Independently map emitted glyphs to admissible cleartext ranks for each clock.
    # This route starts with forward emission and never uses an inverse chart.
    times = {t for _, t in used}
    forward = {}
    for t in times:
        by_glyph = defaultdict(set)
        for rank in range(83):
            for chart in charts:
                by_glyph[chart[(rank + step * t) % 83]].add(rank)
        forward[t] = by_glyph
    options_check = {(name, t): forward[t][packet[name][t]] for name, t in used}
    assert options == options_check

    possible, repair = [0, 0], [0, 0]
    group_of = {endpoint: group for edge, group in edges.items() for endpoint in edge}
    first_conflict = [None, None]
    for (a, b), group in edges.items():
        intersects = bool(options[a] & options[b])
        assert intersects == any(p in options_check[b] for p in options_check[a])
        possible[group] += intersects
        if not intersects and first_conflict[group] is None:
            first_conflict[group] = [
                {'cell': endpoint, 'glyph': packet[endpoint[0]][endpoint[1]],
                 'ranks': sorted(options[endpoint])}
                for endpoint in (a, b)
            ]
    for component in groups:
        group_ids = {group_of[cell] for cell in component}
        assert len(group_ids) == 1
        counts = Counter(rank for cell in component for rank in options[cell])
        most = max(counts.values())
        assert most == max(sum(p in options_check[cell] for cell in component) for p in range(83))
        repair[group_ids.pop()] += len(component) - most
    return {'potential_edges_by_group': possible, 'repair_cells_by_group': repair,
            'first_disjoint_edges_by_group': first_conflict}


def literal_counts(packet, frames, edges, glyphs):
    charts = trial.chart_pair(glyphs)
    tables = trial.inverse(charts)
    counts = []
    for setting in trial.MENU:
        texts = {name: trial.decode(row, frames[name], setting, tables) for name, row in packet.items()}
        count = 0
        for (a, ta), (b, tb) in edges:
            equal = texts[a][ta] == texts[b][tb]
            _, _, predicted = replay.predicted_arrow(packet[a][ta], ta, tb, frames[a], frames[b], setting, glyphs)
            assert equal == (predicted == packet[b][tb])
            count += equal
        counts.append(count)
    return counts


def plant_controls(lengths, edges, groups, charts):
    rng = random.Random(PLANT_SEED)
    first_a, first_b = next(iter(edges))
    results = []
    for step in (1, -1):
        for _ in range(8):
            ranks = {name: [rng.randrange(83) for _ in range(length)] for name, length in lengths.items()}
            for component in groups:
                rank = rng.randrange(83)
                for name, t in component:
                    ranks[name][t] = rank
            packet = {name: [charts[rng.randrange(2)][(rank + step * t) % 83]
                             for t, rank in enumerate(row)] for name, row in ranks.items()}
            positive = free_pin_bounds(packet, edges, groups, charts, step)
            assert sum(positive['potential_edges_by_group']) == len(edges)
            assert positive['repair_cells_by_group'] == [0, 0]

            name_a, ta = first_a
            name_b, tb = first_b
            glyph_b = packet[name_b][tb]
            opposite = {(chart.index(glyph_b) - step * tb) % 83 for chart in charts}
            glyph_a = next(g for g in sorted(charts[0])
                           if all((chart.index(g) - step * ta) % 83 not in opposite for chart in charts))
            assert glyph_a != packet[name_a][ta]
            packet[name_a][ta] = glyph_a
            negative = free_pin_bounds(packet, edges, groups, charts, step)
            assert sum(negative['potential_edges_by_group']) < len(edges)
            assert sum(negative['repair_cells_by_group']) == 1
            results.append({'step': step, 'injected_glyph': glyph_a, 'negative': negative})
    return results


def main():
    started = time.perf_counter()
    rows = trial.read_atlas()
    edges = physical_edges(rows)
    groups = components(edges)
    assert {frozenset(group) for group in groups} == independently_join_edges(edges)
    assert sum(length for _, _, length, _, _ in rows.values()) == 515
    assert len(edges) == 365 and len(groups) == 111 and sum(map(len, groups)) == 363
    raw = replay.physical_streams(trial.JSON, trial.NAMES, trial.triangles)
    frames = {name: body[0] for name, body in raw.items()}
    lengths = {name: len(row) - 1 for name, row in raw.items()}
    glyphs = tuple(range(83))
    charts = trial.chart_pair(glyphs)
    validated_plants = plant_controls(lengths, edges, groups, charts)

    eyes = {name: body[1:] for name, body in raw.items()}
    assert eyes == {name: body[1:] for name, body in trial.read_csv().items()}
    assert tuple(sorted({g for body in eyes.values() for g in body})) == glyphs
    eye_counts = literal_counts(eyes, frames, edges, glyphs)
    eye_bounds = [free_pin_bounds(eyes, edges, groups, charts, step) for step in (1, -1)]
    fixed = {glyph for body in eyes.values() for glyph in body[:trial.PREFIX]}
    free = sorted(set(glyphs) - fixed)
    rng = random.Random(RELABEL_SEED)
    nulls = []
    for _ in range(NULLS):
        shuffled = free.copy()
        rng.shuffle(shuffled)
        mapping = dict(zip(free, shuffled))
        mapping.update({glyph: glyph for glyph in fixed})
        inverse = {v: k for k, v in mapping.items()}
        assert len(inverse) == 83
        packet = {name: [mapping[glyph] for glyph in body] for name, body in eyes.items()}
        assert all(candidate[:trial.PREFIX] == eyes[name][:trial.PREFIX]
                   and [inverse[glyph] for glyph in candidate] == eyes[name]
                   for name, candidate in packet.items())
        maxima = literal_counts(packet, frames, edges, glyphs)
        bounds = [free_pin_bounds(packet, edges, groups, charts, step) for step in (1, -1)]
        nulls.append({'literal_counts': maxima, 'free_pins': [
            {key: value for key, value in bound.items() if key != 'first_disjoint_edges_by_group'}
            for bound in bounds
        ]})
    observed = max(eye_counts)
    receipt = {
        'command': 'python3 -B scripts/work/W170/free_pins.py',
        'edge_counts_by_group': [sum(g == i for g in edges.values()) for i in range(2)],
        'endpoint_counts_by_group': [len({cell for pair, g in edges.items() if g == i for cell in pair})
                                     for i in range(2)],
        'components_by_size': sorted(Counter(map(len, groups)).items()),
        'eye_literal_counts': eye_counts, 'eye_free_pins': eye_bounds,
        'plants': validated_plants, 'plant_seed': PLANT_SEED, 'relabel_seed': RELABEL_SEED,
        'fixed_glyphs': sorted(fixed), 'free_glyphs': free, 'nulls': nulls,
        'inclusive_menu_tail': [1 + sum(max(row['literal_counts']) >= observed for row in nulls), 1 + NULLS],
        'elapsed_seconds': time.perf_counter() - started,
    }
    trial.write(trial.RESULT / 'free_pins.json', receipt)
    print({key: receipt[key] for key in ('edge_counts_by_group', 'endpoint_counts_by_group', 'eye_literal_counts',
                                        'eye_free_pins', 'inclusive_menu_tail', 'elapsed_seconds')})


if __name__ == '__main__':
    main()
