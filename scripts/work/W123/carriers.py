"""Plant matched operators on anonymized carriers with all 18 atlas cores."""

import json
import random
import subprocess
import time
from collections import Counter, defaultdict
from itertools import combinations
from typing import NamedTuple

from operator_test import (atlas_entries, build_edges, evaluate_trials, iter_trials, layouts,
                           reversal_hit, trial_key)
from independent import addresses, physical_bodies, verify
from run import write
from catalogue import CUTS, WRAPPER, make_catalogue, selector
from screen import has_double


SEED = 12362026
CASES = 64
TRIPLE_CAP = 32
JOIN_CAP = 16
PREFIX = 25


class Site(NamedTuple):
    key: tuple
    bodies: tuple
    edited: int
    marker_cell: tuple
    successors: tuple
    core_arrows: tuple
    editable: int


def anonymize(packet, rng, marker):
    available = [value for value in range(83) if value != marker]
    prefix_labels = sorted({value for labels in packet.values() for value in labels[:PREFIX]})
    assert len(prefix_labels) <= len(available)
    prefix_names = dict(zip(prefix_labels, rng.sample(available, len(prefix_labels))))
    carrier = {}
    for body, labels in packet.items():
        names = {label: prefix_names[label] for label in labels[:PREFIX]}
        need = sorted(set(labels).difference(names))
        pool = sorted(set(available).difference(names.values()))
        assert len(need) <= len(pool)
        names.update(zip(need, rng.sample(pool, len(need))))
        assert len(names) == len(set(names.values()))
        carrier[body] = [names[label] for label in labels]
    assert all(not has_double(labels) and marker not in labels for labels in carrier.values())
    return carrier


def protection(packet, entries):
    protected = {body: set(range(PREFIX)) for body in packet}
    for _, source, target in entries:
        for body, lo, hi in (source, target):
            protected[body].update(range(lo, hi))
    return protected


def site_menu(packet, edges, protected):
    candidates = []
    reasons = Counter()
    for edge in edges:
        for edited, (body, start) in enumerate(zip(edge.bodies, edge.starts)):
            other, other_start = edge.bodies[1 - edited], edge.starts[1 - edited]
            for position in range(8):
                reasons['placements'] += 1
                marker, first, second = range(start + position, start + position + 3)
                if any(cell in protected[body] for cell in (marker, first, second)):
                    reasons['edited_cells_protected'] += 1
                    continue
                identity, _, combined, _ = layouts(edge.side, position)
                mates = [other_start + identity[combined.index(successor - start)]
                         for successor in (first, second)]
                cells = []
                options = []
                for successor, mate in zip((first, second), mates):
                    paired = ((body, successor), (other, mate)) if edited == 0 else ((other, mate), (body, successor))
                    cells.append(paired)
                    possible = [arrow for arrow in sorted(edge.chart.items())
                                if mate not in protected[other] or arrow[1 - edited] == packet[other][mate]]
                    options.append(tuple(possible))
                if not any(a != b for a in options[0] for b in options[1]):
                    reasons['two_distinct_core_arrows_unavailable'] += 1
                    continue
                candidates.append(Site((edge.id, edge.side, edited, position), edge.bodies, edited,
                                       (body, marker), tuple(cells), tuple(options),
                                       2 + sum(mate not in protected[other] for mate in mates)))
                reasons['qualified_geometry'] += 1
    return candidates, reasons


def triple_menu(sites, rng):
    training = [site for site in sites if site.key[0] <= 'P05']
    heldout = [site for site in sites if site.key[0] > 'P05']
    separated = [(a, b) for a, b in combinations(heldout, 2) if set(a.bodies).isdisjoint(b.bodies)]
    strata = defaultdict(list)
    for first in training:
        for second, third in separated:
            strata[first.editable + second.editable + third.editable].append((first, second, third))
    for freedom in sorted(strata, reverse=True):
        rng.shuffle(strata[freedom])
        yield from strata[freedom]


def update(packet, changes):
    modified = {body: seq.copy() for body, seq in packet.items()}
    for (body, position), rank in changes.items():
        modified[body][position] = rank
    return modified


def joins_ok(packet, changes):
    def value(body, position):
        return changes.get((body, position), packet[body][position])

    return all((position == 0 or value(body, position - 1) != label)
               and (position == len(packet[body]) - 1 or value(body, position + 1) != label)
               for (body, position), label in changes.items())


def plant_site(packet, site, protected, marker, rng):
    first, second = site.core_arrows
    choices = [(a, b) for a in first for b in second if a != b]
    for _ in range(JOIN_CAP):
        selected = rng.choice(choices)
        positive = {site.marker_cell: marker}
        for coordinates, arrow in zip(site.successors, selected):
            for (body, cell), label in zip(coordinates, arrow):
                if cell not in protected[body]:
                    positive[(body, cell)] = label
                else:
                    assert packet[body][cell] == label
        negative = positive.copy()
        a = site.successors[0][site.edited]
        b = site.successors[1][site.edited]
        negative[a], negative[b] = negative[b], negative[a]
        if joins_ok(packet, positive) and joins_ok(packet, negative):
            return positive, negative, selected
    return None


def replay_true_site(packet, edge, site, selected, marker, mode):
    arrays = []
    for side, lo in enumerate(edge.starts):
        walk_mode = mode if side == site.edited else 'identity'
        arrays.append(addresses(lo, lo + 12, edge.side == 'left', site.marker_cell[1], walk_mode))
    pairing = set(zip(*arrays))
    for coordinates, arrow in zip(site.successors, selected):
        pair = tuple(cell for _, cell in coordinates)
        if mode == 'delete':
            assert pair not in pairing
            other = site.successors[1] if coordinates == site.successors[0] else site.successors[0]
            switched = list(pair)
            switched[site.edited] = other[site.edited][1]
            assert tuple(switched) in pairing
            labels = list(coordinates)
            labels[site.edited] = other[site.edited]
        else:
            assert pair in pairing
            labels = coordinates
        assert tuple(packet[body][cell] for body, cell in labels) == arrow
        assert edge.chart.get(arrow[0]) == arrow[1]
    assert packet[site.marker_cell[0]][site.marker_cell[1]] == marker


def grade(packet, entries, edges, sites, marker):
    trials = list(iter_trials(packet, edges))
    known = {trial_key(trial): trial for trial in trials}
    genuine = [known[site.key] for site in sites]
    learned = evaluate_trials(trials)
    supplied = evaluate_trials(trials, supplied_rank=marker)
    checked, _ = verify(packet, entries, trials, learned)
    return {'core_matches_by_mode': [trial.scores for trial in genuine],
            'true_sites_pass': [reversal_hit(trial) for trial in genuine],
            'nominee': learned['nominee'], 'nomination_score': learned['nomination_score'],
            'supplied_statistic': supplied['statistic'], 'learned_statistic': learned['statistic'],
            'verified_trials': checked}


def carrier_case(process, source, entries, endpoints, protected, rng, case):
    marker = rng.randrange(83)
    carrier_seed = rng.getrandbits(64)
    local = random.Random(carrier_seed)
    carrier = anonymize(source, local, marker)
    cuts, discovered = selector(process, carrier)
    summary = {'case': case, 'seed': carrier_seed, 'marker': marker, 'rejections': Counter()}
    if cuts != CUTS or discovered != endpoints:
        summary['status'] = 'intact_catalogue_mismatch'
        return summary

    edges, _ = build_edges(carrier, entries)
    by_edge = {(edge.id, edge.side): edge for edge in edges}
    sites, observations = site_menu(carrier, edges, protected)
    summary['site_geometry'] = observations
    summary['triples_tried'] = 0
    for trial, triple in enumerate(triple_menu(sites, local), 1):
        if trial > TRIPLE_CAP:
            break
        summary['triples_tried'] = trial
        changes = [plant_site(carrier, site, protected, marker, local) for site in triple]
        if any(change is None for change in changes):
            summary['rejections']['no_double_cap'] += 1
            continue
        packets = []
        for i in range(2):
            combined = {cell: label for change in changes for cell, label in change[i].items()}
            assert len(combined) == sum(len(change[i]) for change in changes)
            assert all(cell not in protected[body] for body, cell in combined)
            packet = update(carrier, combined)
            assert not any(has_double(labels) for labels in packet.values())
            packets.append(packet)
        if any(selector(process, packet) != (CUTS, endpoints) for packet in packets):
            summary['rejections']['planted_catalogue_mismatch'] += 1
            continue

        for packet, mode in zip(packets, ('both', 'delete')):
            for site, change in zip(triple, changes):
                replay_true_site(packet, by_edge[site.key[:2]], site, change[2], marker, mode)
            summary[mode] = grade(packet, entries, edges, triple, marker)
        summary['sites'] = [{'candidate': site.key, 'bodies': site.bodies, 'marker_cell': site.marker_cell,
                             'paired_successors': site.successors, 'core_arrows_used': change[2]}
                            for site, change in zip(triple, changes)]
        summary['status'] = 'paired'
        return summary
    summary['status'] = 'triple_cap' if summary['triples_tried'] == TRIPLE_CAP else 'site_menu_exhausted'
    return summary


def main():
    started = time.perf_counter()
    _, source, _ = physical_bodies()
    entries = atlas_entries()
    protected = protection(source, entries)
    endpoints = make_catalogue(entries)
    rng = random.Random(SEED)
    with subprocess.Popen(['node', str(WRAPPER)], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                          text=True) as process:
        cases = [carrier_case(process, source, entries, endpoints, protected, rng, case) for case in range(CASES)]
    assert process.returncode == 0
    status = Counter(row['status'] for row in cases)
    paired = [row for row in cases if row['status'] == 'paired']
    both_true = sum(all(row['both']['true_sites_pass'][1:]) for row in paired)
    deletion_pairs = sum(row['delete']['supplied_statistic'] == 2 for row in paired)
    result = {'seed': SEED, 'cases': cases, 'status': status, 'paired': len(paired),
              'genuine_holdout_pairs': both_true,
              'positive_supplied_pairs': sum(row['both']['supplied_statistic'] == 2 for row in paired),
              'positive_learned_pairs': sum(row['both']['learned_statistic'] == 2 for row in paired),
              'correct_nominee': sum(row['both']['nominee'] == row['marker'] for row in paired),
              'deletion_supplied_pairs': deletion_pairs,
              'deletion_learned_pairs': sum(row['delete']['learned_statistic'] == 2 for row in paired),
              'verified_trials': sum(row[mode]['verified_trials'] for row in paired for mode in ('both', 'delete')),
              'qualified': both_true >= 48 and deletion_pairs <= 1,
              'seconds': round(time.perf_counter() - started, 6)}
    write('carriers.json', result)
    print(json.dumps({key: value for key, value in result.items() if key != 'cases'}))


if __name__ == '__main__':
    main()
