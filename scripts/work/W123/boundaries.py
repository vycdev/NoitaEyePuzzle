"""Certify maximal-edge geometry and exhaust the additional halo placements."""

import json
import runpy
import subprocess
import time
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import combinations

from operator_test import (ROOT, atlas_entries, build_edges, describe, evaluate_trials, iter_trials,
                           layouts, reversal_hit, trial_key)
from independent import addresses, physical_bodies, verify
from run import OUT, null_law, write
from catalogue import (BRUTE, CUTS, WRAPPER, cut_replay, make_catalogue, selector, verify_selector)
from flanks import free_runs, geometry
from screen import read_ciphertext


EXTENDED_POSITIONS = range(10)
FOLLOWUP_LAWS = (('rotation', 12332026), ('shape', 12342026))


def boundary_positions(side):
    return (9,) if side == 'left' else (0,)


def paired_values(packet, trial, mode):
    edge = trial.edge
    alignment = layouts(edge.side, trial.position)
    orders = [alignment[0], alignment[0]]
    orders[trial.edited] = alignment[mode]
    left, right = ([packet[name][base + i] for i in order]
                   for name, base, order in zip(edge.bodies, edge.starts, orders))
    return left, right


def extension_status(packet, trial):
    chart = trial.edge.chart
    statuses = []
    for mode in range(4):
        left, right = paired_values(packet, trial, mode)
        pairs = set(chart.items()) | set(zip(left, right))
        statuses.append(len(pairs) == len({x for x, _ in pairs}) == len({y for _, y in pairs}))
    return tuple(statuses)


def signature(sequence):
    first = {}
    return [first.setdefault(label, i) for i, label in enumerate(sequence)]


def independent_extension(packet, entry, side, edited, local):
    comparison = []
    for mode in ('identity', 'delete', 'both', 'swap'):
        full = []
        for i, (body, start, end) in enumerate(entry[1:]):
            sequence = packet[body]
            lo, hi = (start - 12, start) if side == 'left' else (end, end + 12)
            positions = addresses(lo, hi, side == 'left', lo + local,
                                  mode if edited == i else 'identity')
            full.append(signature(sequence[start:end] + [sequence[pos] for pos in positions]))
        comparison.append(full[0] == full[1])
    return tuple(comparison)


def strict_specific(status):
    _, deletion, combined, in_place = status
    return combined and not deletion and not in_place


def exact_scores(packet, entries, edges):
    lookup = {entry[0]: entry for entry in entries}
    trials = list(iter_trials(packet, edges, boundary_positions))
    compat = {}
    independent = {}
    for trial in trials:
        key = trial_key(trial)
        compat[key] = extension_status(packet, trial)
        independent[key] = independent_extension(packet, lookup[key[0]], *key[1:])
        assert independent[key] == compat[key]

    result = evaluate_trials(trials, is_hit=lambda trial: reversal_hit(trial)
                             and strict_specific(compat[trial_key(trial)]))
    checked, _ = verify(packet, entries, trials, result, positions=boundary_positions,
                        extra_hit=lambda key: strict_specific(independent[key]))
    return trials, result, checked, compat


def cover_scores(packet, entries, edges):
    trials = list(iter_trials(packet, edges, EXTENDED_POSITIONS))
    result = evaluate_trials(trials)
    checked, _ = verify(packet, entries, trials, result, positions=EXTENDED_POSITIONS)
    return trials, result, checked, None


def matching_size(left, right, chart):
    edges = [[j for j, y in enumerate(right) if chart.get(x) == y] for x in left]
    matched = {}

    def augment(i, visited):
        for j in edges[i]:
            if j in visited:
                continue
            visited.add(j)
            if j not in matched or augment(matched[j], visited):
                matched[j] = i
                return True
        return False

    for i in range(len(left)):
        augment(i, set())
    return len(matched)


def multiset_bounds(packet, trials):
    counters = defaultdict(Counter)
    potential = {'train': defaultdict(set), 'test': defaultdict(set)}
    rows = []
    for trial in trials:
        id_, side, edited, position = trial_key(trial)
        left, right = paired_values(packet, trial, mode=1)
        chart = trial.edge.chart
        source, target = Counter(left), Counter(right)
        maximum = sum(min(source[x], target[y]) for x, y in chart.items())
        assert maximum == matching_size(left, right, chart)
        baseline, deletion, combined, _ = trial.scores
        assert max(deletion, combined) <= maximum
        band = 'primary' if position < 8 else 'extra'
        phase = 'train' if id_ <= 'P05' else 'test'
        bucket = counters[(band, phase, side)]
        bucket['placements'] += 1
        bucket['max_below_two_gain'] += maximum < baseline + 2
        bucket['max_below_nomination_rule'] += maximum < max(baseline + 2, deletion + 1)
        if maximum >= max(baseline + 2, deletion + 1):
            potential[phase][trial.marker].add(trial.edge.bodies)
        rows.append((trial_key(trial), trial.marker, maximum, trial.scores))
    two_pairs = []
    for marker, pairs in potential['test'].items():
        if marker in potential['train'] and any(set(a).isdisjoint(b) for a, b in combinations(pairs, 2)):
            two_pairs.append(marker)
    return {'counts': {'/'.join(key): value for key, value in counters.items()},
            'ranks_with_training_opportunity': sorted(potential['train']),
            'ranks_with_training_and_two_heldout_pairs': sorted(two_pairs), 'per_placement': rows}


def maximality_geometry(packet, trials):
    layout_receipt = {}
    for side in ('left', 'right'):
        at_core = -1 if side == 'left' else 0
        mode_table = []
        for position in EXTENDED_POSITIONS:
            orders = layouts(side, position)
            replay = tuple(tuple(addresses(0, 12, side == 'left', position, mode))
                           for mode in ('identity', 'delete', 'both', 'swap'))
            assert orders == replay
            mode_table.append([order[at_core] for order in orders])
        assert tuple(i for i, row in enumerate(mode_table) if row[2] != row[0]) == boundary_positions(side)
        layout_receipt[side] = mode_table

    proof = Counter()
    for trial in trials:
        left, right = paired_values(packet, trial, mode=0)
        nearest = -1 if trial.edge.side == 'left' else 0
        x, y = left[nearest], right[nearest]
        chart = trial.edge.chart
        inverse = {b: a for a, b in chart.items()}
        assert chart.get(x, y) != y or inverse.get(y, x) != x
        status = extension_status(packet, trial)
        assert not status[0]
        proof['unmodified_conflicts'] += 1
        if trial.position not in boundary_positions(trial.edge.side):
            assert not status[2]
            proof['combined_inherits_nearest_conflict'] += 1
        if trial.edge.side == 'right' and trial.position == 9:
            # Only one pairing changes relative to identity, outside the two-gain rule.
            assert trial.scores[2] <= trial.scores[0] + 1
            proof['right_end_gain_le_1'] += 1
    return {'nearest_raw_index_by_mode': layout_receipt, 'proof_counts': proof}


def replay_w074(packet, entries):
    old = json.loads((ROOT / 'results/work/W074/catalogue.json').read_text())
    by_id = {entry[0]: entry for entry in entries}
    replayed = []
    for repair in old['repairs']:
        id_, side = repair['id'], repair['side']
        source, target = by_id[id_][1:]
        left, right = packet[source[0]], packet[target[0]]
        a, b = repair['drop_cells']
        assert tuple(repair['bodies']) == (source[0], target[0])
        assert side == 'left' and (a, b) == (source[1] - 1, target[1] - 1)
        assert [left[a], right[b]] == repair['drop_arrow']
        anchors = list(zip(left[source[1]:source[2]], right[target[1]:target[2]]))
        flank = list(zip(left[a - 7:a], right[b - 7:b]))
        kept = set(anchors + flank)
        both = kept | {(left[a], right[b])}
        assert len(kept) == len({x for x, _ in kept}) == len({y for _, y in kept})
        assert len(both) > min(len({x for x, _ in both}), len({y for _, y in both}))
        assert len(set(anchors) & set(flank)) == repair['distinct_core_arrows_reused']
        replayed.append({'id': id_, 'bodies': repair['bodies'], 'dropped_cells': (a, b),
                         'dropped_arrow': repair['drop_arrow'], 'core_arrows_reused': len(set(anchors) & set(flank)),
                         'raw_halo_index': 11})
    return replayed


def seal_summary(packet, trials, result, checked, compat):
    report = {key: result[key] for key in ('nominee', 'nomination_score', 'rivals', 'statistic')}
    report['passing'] = {phase: [describe(packet, trial) for group in result[phase].values() for trial in group]
                         for phase in ('training', 'heldout')}
    report['verified'] = checked
    if compat is not None:
        report['compatibility_counts'] = [sum(row[i] for row in compat.values()) for i in range(4)]
    return report


def reference(packet, entries, edges, scorer, statistic):
    if statistic == 0:
        return {'tails': ['1', '1'], 'zero_statistic_certain_tail': True}

    endpoints = make_catalogue(entries)
    protected, _ = geometry(packet, entries)
    runs, _ = free_runs(packet, protected)
    brute = runpy.run_path(str(BRUTE))['brute_detector']

    def score_packet(candidate):
        _, result, checked, _ = scorer(candidate, entries, edges)
        return checked, result

    with subprocess.Popen(['node', str(WRAPPER)], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                          text=True) as process:
        cuts, actual = selector(process, packet)
        assert cuts == CUTS == cut_replay(packet) and actual == endpoints
        samples = [null_law(process, brute, packet, protected, runs, endpoints, statistic, law, seed,
                            score_packet) for law, seed in FOLLOWUP_LAWS]
    assert process.returncode == 0
    return {'tails': [sample['tail'] for sample in samples], 'samples': samples}


def main():
    started = time.perf_counter()
    quality = json.loads((OUT / 'power.json').read_text())['qualified_exact']
    csv_full, _ = read_ciphertext()
    full, packet, _ = physical_bodies()
    assert csv_full == full
    entries = atlas_entries()
    edges, _ = build_edges(packet, entries)
    covers = cover_scores(packet, entries, edges)
    exact = exact_scores(packet, entries, edges)
    report = {'maximality': maximality_geometry(packet, covers[0]),
              'multiset_bounds': multiset_bounds(packet, covers[0]),
              'w074_replay': replay_w074(packet, entries), 'qualified_controls': quality}
    for name, args, scorer in (('extended_partial', covers, cover_scores),
                               ('boundary_exact', exact, exact_scores)):
        summary = seal_summary(packet, *args)
        summary['reference'] = reference(packet, entries, edges, scorer, summary['statistic'])
        tails = summary['reference']['tails']
        summary['lead'] = (quality and summary['nomination_score'] > 0 and summary['statistic'] == 2
                           and all(tail is not None and Fraction(tail) <= Fraction(1, 40) for tail in tails))
        report[name] = summary
    report['seconds'] = round(time.perf_counter() - started, 6)
    write('boundaries.json', report)
    print(json.dumps({key: value for key, value in report.items() if key != 'multiset_bounds'}))


if __name__ == '__main__':
    main()
