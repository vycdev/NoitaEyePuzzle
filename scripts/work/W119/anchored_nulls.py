#!/usr/bin/env python3
"""Synthetic nulls conditioning on the same core, old repair and outer locks."""

import random
import time
from collections import Counter

from boundary import (
    EXTENT, HALO, GENERATED, RESULTS, digest, entries_from_rows, find_original,
    open_brute, open_detector, protected_cells, read_bodies, save, score_packet, selector, sites_from_entries,
)
from flanks import free_runs
from literal import check_histograms, independent_catalogue, verify_packet
from plants import make_packet, no_double, story, verify_truth


TYPES = ('substitution', 'insertion', 'deletion')
GEOMETRIES = [('P11-like', ('E4', 'E5'), (56, 57), 3), ('P18-like', ('W4', 'E5'), (33, 32), 6)]
LAWS = ('outer_only', 'residual_pool')
ANCHOR_CAP = 64
PROPOSAL_CAP = 8192
PER_ARM = 133


def select_anchor(arm_index, hist, detector, brute):
    kind = TYPES[arm_index // 2]
    geometry, names, starts, excess = GEOMETRIES[arm_index % 2]
    for attempt in range(ANCHOR_CAP):
        seed = 119431226 + 1000 * arm_index + attempt
        layout = {'names': names, 'starts': starts, 'repeat_excess': excess, 'block': attempt % 2}
        packet, expected_site, _, _ = make_packet(kind, layout, hist, random.Random(seed), 0)
        cuts, rows = selector(detector, packet)
        independent_catalogue(brute, packet, cuts, rows)
        entries = entries_from_rows(rows)
        sites = sites_from_entries(entries)
        marked = protected_cells(packet, sites)
        runs, moves = free_runs(packet, marked)
        states, old = find_original(packet, sites, moves)
        tested = [site for site in old if site.side == 'left' and (site.source, site.target) == tuple(expected_site)]
        if not tested:
            continue
        (intended,) = tested
        answer = {'arm': kind, 'site': expected_site, 'layout': layout, 'actual_event': story(kind, attempt)}
        verify_truth(packet, answer)
        scored = score_packet(packet, entries, (runs, moves), (states, old))
        verify_packet(packet, entries, scored, moves)
        overlaps = intended.coords(EXTENT)
        outer = {name: set(seq[HALO:]) for name, seq in zip(intended.names, overlaps)}
        # Copy the protections because the W074 selection still uses the original mask.
        locked = {name: positions.copy() for name, positions in marked.items()}
        for hit in old:
            for name, pos in hit.wholly_labeled_cells(HALO):
                locked[name].add(pos)
        if geometry == 'P11-like':
            locked[names[1]].update(outer[names[1]])
        [intact] = [row for row in scored['selected'] if (row['id'], row['side']) == intended.key]
        return {'body_packet': packet, 'geometry': geometry, 'cuts': cuts, 'rows': rows, 'entries': entries,
                'sites': sites, 'old': old, 'moves': moves, 'runs': runs, 'locked': locked, 'outer': outer,
                'site': intended, 'answer': answer, 'seed': seed, 'attempts': attempt + 1,
                'baseline_types': intact['supported_types']}
    return None


def shuffled_body(original, locations, rng):
    values = [original[i] for i in locations]
    out = original.copy()
    for tries in range(1, 1001):
        rng.shuffle(values)
        for pos, value in zip(locations, values):
            out[pos] = value
        if no_double(out):
            return out, tries
    return None, 1000


def candidate(anchor, rng, pools):
    packet = anchor['body_packet'].copy()
    draws = []
    for name in anchor['site'].names:
        body, tries = shuffled_body(packet[name], pools[name], rng)
        if body is None:
            return None, draws + [tries]
        packet[name] = body
        draws.append(tries)
    return packet, draws


def physical_changes(body, template, positions):
    return sum(body[pos] != template[pos] for pos in positions)


def sample_anchor(anchor, arm, law, detector, brute, hist):
    started = time.perf_counter()
    seed = 119531226 + 1000 * LAWS.index(law) + arm
    rng = random.Random(seed)
    outer, fixed = anchor['outer'], anchor['locked']
    base = anchor['body_packet']
    names = anchor['site'].names
    allowed = outer if law == 'outer_only' else {name: set(range(len(base[name]))) for name in names}
    pools = {name: sorted(allowed[name] - fixed[name]) for name in names}
    movable_sizes = {name: len(outer[name] - fixed[name]) for name in names}
    rows = []
    rejections = Counter()
    false = changed = false_changed = checks = 0
    original_members = [hit.key for hit in anchor['old']]
    for proposal in range(1, PROPOSAL_CAP + 1):
        packet, shuffles = candidate(anchor, rng, pools)
        if packet is None:
            rejections['shuffle_cap'] += 1
            continue
        cuts, selected = selector(detector, packet)
        if cuts != anchor['cuts'] or selected != anchor['rows']:
            rejections['catalogue_or_cut'] += 1
            continue
        baseline = find_original(packet, anchor['sites'], anchor['moves'])
        if [hit.key for hit in baseline[1]] != original_members:
            rejections['original_selection'] += 1
            continue
        if len(rows) < 2:
            independent_catalogue(brute, packet, cuts, selected)
        for name, positions in fixed.items():
            assert all(packet[name][i] == base[name][i] for i in positions)
        check_histograms(packet, hist)
        scored = score_packet(packet, anchor['entries'], (anchor['runs'], anchor['moves']), baseline)
        checks += verify_packet(packet, anchor['entries'], scored, anchor['moves'])
        [aim] = [row for row in scored['selected'] if (row['id'], row['side']) == anchor['site'].key]
        passed = aim['status'] == 'unique_type'
        changed_cells = sum(physical_changes(packet[name], base[name], outer[name]) for name in names)
        if changed_cells:
            changed += 1
            false_changed += passed
        false += passed
        rows.append([proposal, changed_cells, aim['supported_types'], digest(packet), shuffles])
        if len(rows) == PER_ARM:
            break
    return {'law': law, 'seed': seed, 'proposals': proposal, 'accepted_count': len(rows), 'changed_count': changed,
            'false_count': false, 'false_given_change': false_changed, 'outer_free_cells': movable_sizes,
            'pool_sizes': {name: len(pool) for name, pool in pools.items()}, 'rejected': rejections,
            'literal_candidate_checks': checks, 'rows': rows, 'wall_seconds': round(time.perf_counter() - started, 6)}


def main():
    start = time.perf_counter()
    hist = {name: Counter(seq) for name, seq in read_bodies().items()}
    result = []
    inputs = {}
    brute = open_brute()
    with open_detector() as detector:
        for arm in range(6):
            anchor = select_anchor(arm, hist, detector, brute)
            if anchor is None:
                result.append({'arm_index': arm, 'status': 'anchor_cap'})
                continue
            inputs[str(arm)] = anchor['body_packet']
            row = {key: anchor[key] for key in ('geometry', 'answer', 'seed', 'attempts', 'baseline_types', 'cuts', 'rows')}
            row.update(arm_index=arm, status='built', laws={})
            for law in LAWS:
                row['laws'][law] = sample_anchor(anchor, arm, law, detector, brute, hist)
                print(arm, row['geometry'], {k: v for k, v in row['laws'][law].items() if k != 'rows'}, flush=True)
            result.append(row)
    assert detector.returncode == 0
    totals = []
    for geometry, *_ in GEOMETRIES:
        for law in LAWS:
            drawn = [row['laws'][law] for row in result if row['status'] == 'built' and row['geometry'] == geometry]
            totals.append({'geometry': geometry, 'law': law,
                           **{key: sum(row[key] for row in drawn) for key in (
                               'accepted_count', 'changed_count', 'false_count', 'false_given_change', 'proposals',
                               'literal_candidate_checks')}})
    for total in totals:
        accepted, changed, false = (total[key] for key in ('accepted_count', 'changed_count', 'false_given_change'))
        total['informative'] = accepted == 399 and 10 * changed >= 9 * accepted and 20 * false <= changed
    receipt = {'inputs': save(GENERATED / 'anchored_inputs.json', inputs, compact=True), 'anchors': result,
               'totals': totals, 'wall_seconds': round(time.perf_counter() - start, 6)}
    save(RESULTS / 'anchored_nulls.json', receipt)
    print(totals, flush=True)


if __name__ == '__main__':
    main()
