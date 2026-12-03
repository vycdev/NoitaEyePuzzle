"""Certify exact protected-rotation nomination support and necessary transfer ranks."""

import json
import time
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import combinations, product
from math import prod

from operator_test import atlas_entries, build_edges, iter_trials, reversal_hit, trial_key
from independent import physical_bodies, walking_rows
from run import write
from flanks import free_runs, geometry
from robust_flanks import mutable_positions, partition


LIMIT = 100_000


def edge_key(edge):
    return edge.id, edge.side


def draw_rotation(packet, runs, indices, rotations):
    packet = {body: labels.copy() for body, labels in packet.items()}
    for i, (_, values) in zip(indices, rotations):
        run = runs[i]
        packet[run['name']][run['lo']:run['hi']] = values
    return packet


def exact_component(packet, runs, indices, edges, entries):
    options = [runs[i]['rotations'] for i in indices]
    size = prod(map(len, options))
    by_edge = Counter()
    counts = Counter()
    result = {'runs': [(runs[i]['name'], runs[i]['lo'], runs[i]['hi'], len(runs[i]['rotations']))
                       for i in indices], 'edges': [edge_key(edge) for edge in edges], 'assignments': size}
    if size > LIMIT:
        return {**result, 'status': 'CAP'}
    expected_edges = set(result['edges'])
    used_entries = [entry for entry in entries if any(entry[0] == edge.id for edge in edges)]
    for rotation in product(*options):
        rotated = draw_rotation(packet, runs, indices, rotation)
        trials = list(iter_trials(rotated, edges))
        independent = {key: (marker, scores) for key, marker, scores, _, _, _ in walking_rows(rotated, used_entries)
                       if key[:2] in expected_edges}
        actual = {trial_key(trial): (trial.marker, trial.scores) for trial in trials}
        assert independent == actual
        hits = [trial for trial in trials if reversal_hit(trial)]
        by_edge.update({edge_key(trial.edge) for trial in hits})
        counts[len(hits)] += 1
    assert sum(counts.values()) == size
    return {**result, 'status': 'EXACT', 'hit_count_histogram': counts,
            'edge_hits': [{'edge': key, 'draws_with_hit': by_edge[key]} for key in result['edges']],
            'independent_score_checks': size * len(edges) * 16}


def exact_edge(packet, runs, indices, edge, entry):
    indices = sorted(indices)
    options = [runs[i]['rotations'] for i in indices]
    size = prod(map(len, options))
    if size > LIMIT:
        return None
    passing = 0
    for rotation in product(*options):
        rotated = draw_rotation(packet, runs, indices, rotation)
        passing += any(both - old >= 2 and both > drop
                       for key, _, (old, drop, both, _), _, _, _ in walking_rows(rotated, [entry])
                       if key[1] == edge.side)
    return Fraction(passing, size)


def exact_rotation(packet, entries, edges):
    protected, _ = geometry(packet, entries)
    runs, _ = free_runs(packet, protected)
    per_run = [mutable_positions(run) for run in runs]
    scopes = [{index for index, (run, mutable) in enumerate(zip(runs, per_run))
               if any(name == run['name'] and not mutable.isdisjoint(range(lo, lo + 12))
                      for name, lo in zip(edge.bodies, edge.starts))}
              for edge in edges]
    components = partition(scopes)
    if any(not scope for scope in scopes):
        components.append(())
    receipts = []
    lookup = {id_: (id_, src, dst) for id_, src, dst in entries}
    edge_oracles = {edge_key(edge): exact_edge(packet, runs, scope, edge, lookup[edge.id])
                    for edge, scope in zip(edges, scopes)}
    for indices in components:
        scope_set = set(indices)
        included = [edge for edge, scope in zip(edges, scopes)
                    if scope <= scope_set and bool(scope) == bool(scope_set)]
        component = exact_component(packet, runs, indices, included, entries)
        if component['status'] == 'EXACT':
            for record in component['edge_hits']:
                assert edge_oracles[record['edge']] == Fraction(record['draws_with_hit'], component['assignments'])
        receipts.append(component)
    assert len(edges) == sum(len(component['edges']) for component in receipts)
    if all(component['status'] == 'EXACT' for component in receipts):
        probability = 1 - prod(Fraction(record['hit_count_histogram'][0], record['assignments'])
                               for record in receipts)
    else:
        probability = None
    return {'components': receipts,
            'edge_probabilities': [{'edge': key, 'probability': None if value is None else str(value)}
                                   for key, value in edge_oracles.items()],
            'nomination_probability_before_catalogue_acceptance': None if probability is None else str(probability),
            'positive_nomination_impossible_after_catalogue_acceptance': probability == 0}


def local_lift(packet, trial):
    edge = trial.edge
    edited, other = trial.edited, 1 - trial.edited
    body, at = edge.bodies[edited], edge.starts[edited] + trial.position
    mate_body, mate_at = edge.bodies[other], edge.starts[other] + trial.position
    if edge.side == 'left':
        mate_at += 1
    a, b = packet[body][at + 1:at + 3]
    x, y = packet[mate_body][mate_at:mate_at + 2]
    chart = edge.chart if edited == 0 else {q: p for p, q in edge.chart.items()}
    correct = int(chart.get(b) == x) + int(chart.get(a) == y)
    untreated = int(chart.get(a) == x) + int(chart.get(b) == y)
    return correct - untreated


def transfer_support(packet, entries, edges):
    trials = list(iter_trials(packet, edges, range(10)))
    independently = {key: both - drop for key, _, (_, drop, both, _), _, _, _
                     in walking_rows(packet, entries, range(10))}
    groups = {'training': defaultdict(set), 'heldout': defaultdict(set)}
    counts = Counter()
    witnesses = []
    for trial in trials:
        difference = local_lift(packet, trial)
        key = trial_key(trial)
        assert independently.pop(key) == difference == trial.scores[2] - trial.scores[1]
        for band in ('full', 'primary') if trial.position < 8 else ('full',):
            phase = 'training' if trial.edge.id <= 'P05' else 'heldout'
            counts[(band, phase)] += 1
            if difference > 0:
                groups[phase][(band, trial.marker)].add(trial.edge.bodies)
        if difference > 0:
            witnesses.append((key, trial.marker, difference))
    assert not independently
    report = {}
    for band in ('primary', 'full'):
        training = {marker for (variant, marker) in groups['training'] if band == variant}
        heldout = {marker for (variant, marker) in groups['heldout'] if band == variant}
        common = {}
        for marker in sorted(training & heldout):
            pairs = groups['heldout'][(band, marker)]
            common[marker] = 2 if any(set(a).isdisjoint(b) for a, b in combinations(pairs, 2)) else 1
        report[band] = {'training_ranks': sorted(training), 'heldout_ranks': sorted(heldout),
                        'common_ranks_and_disjoint_heldout_pairs': common,
                        'placements': {phase: counts[(band, phase)] for phase in ('training', 'heldout')}}
    return {'rank_support': report, 'positive_local_lift_witnesses': witnesses}


def main():
    started = time.perf_counter()
    _, packet, _ = physical_bodies()
    entries = atlas_entries()
    edges, _ = build_edges(packet, entries)
    rotation = exact_rotation(packet, entries, [edge for edge in edges if edge.id <= 'P05'])
    transfer = transfer_support(packet, entries, edges)
    report = {'rotation': rotation, 'transfer': transfer, 'seconds': round(time.perf_counter() - started, 6)}
    write('support.json', report)
    print(json.dumps(report))


if __name__ == '__main__':
    main()
