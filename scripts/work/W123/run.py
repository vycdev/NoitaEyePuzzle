"""Run the frozen W123 screen and its W074-conditioned reference laws."""

import argparse
import json
import random
import runpy
import subprocess
import time
from collections import Counter
from fractions import Fraction

from operator_test import (ROOT, atlas_entries, build_edges, describe, evaluate_trials, iter_trials,
                           trial_key)
from independent import physical_bodies, verify
from plants import controls

from catalogue import (ATTEMPT_CAP, BRUTE, CUTS, REPLICATES, WRAPPER, cut_replay,
                       make_catalogue, selector, shape_packet, verify_selector)
from flanks import draw, free_runs, geometry
from replay import digest
from robust_flanks import multiplicity_groups
from screen import read_ciphertext


OUT = ROOT / 'results/work/W123'
LAWS = (('rotation', 12312026), ('shape', 12322026))


def write(name, value):
    OUT.mkdir(exist_ok=True, parents=True)
    path = OUT / name
    temp = path.with_suffix('.tmp')
    temp.write_text(json.dumps(value, indent=2, sort_keys=True) + '\n')
    temp.replace(path)


def evaluate(packet, entries, edges):
    trials = list(iter_trials(packet, edges))
    summary = evaluate_trials(trials)
    return trials, summary


def physical_hits(packet, result, independent_matches, coordinates):
    hit_rows = {}
    for phase in ('training', 'heldout'):
        hit_rows[phase] = []
        for hits in result[phase].values():
            for hit in hits:
                row = describe(packet, hit)
                assert row['core_matches'] == independent_matches[trial_key(hit)]
                row['marker_triangle'] = coordinates[row['edited_body']][row['marker_position']]
                row['successor_triangles'] = coordinates[row['edited_body']][
                    row['marker_position'] + 1:row['marker_position'] + 3]
                hit_rows[phase].append(row)
    return hit_rows


def null_law(process, brute, packet, protected, runs, endpoints, observed, law, seed, score_packet):
    rng = random.Random(seed)
    groups = [multiplicity_groups(run['values']) for run in runs]
    rows = []
    reasons = Counter()
    started = time.perf_counter()
    replays = 0
    for attempt in range(1, ATTEMPT_CAP + 1):
        if law == 'rotation':
            draw_packet, _ = draw(packet, protected, runs, law, rng)
        else:
            draw_packet = shape_packet(packet, protected, runs, groups, rng)
        cuts, observed_endpoints = selector(process, draw_packet)
        if attempt <= 2:
            assert cuts == cut_replay(draw_packet)
            assert verify_selector(brute, draw_packet, observed_endpoints)
        if cuts != CUTS:
            reasons['cuts_changed'] += 1
        elif observed_endpoints != endpoints:
            reasons['endpoints_changed'] += 1
        else:
            checked, scores = score_packet(draw_packet)
            replays += checked
            rows.append({'attempt': attempt, 'nominee': scores['nominee'],
                         'nomination_score': scores['nomination_score'], 'statistic': scores['statistic'],
                         'raw_hits': [scores['rivals'][phase]['reversal_specific']
                                      for phase in ('training', 'heldout')],
                         'digest': digest(draw_packet)})
            if len(rows) == REPLICATES:
                break

    exceed = sum(row['statistic'] >= observed for row in rows)
    return {'law': law, 'seed': seed, 'proposals': attempt, 'rejections': reasons,
            'accepted': len(rows), 'verified_operator_trials': replays, 'exceedances': exceed,
            'statistic_histogram': Counter(row['statistic'] for row in rows),
            'positive_nominations': sum(row['nomination_score'] > 0 for row in rows),
            'tail': str(Fraction(exceed + 1, REPLICATES + 1)) if len(rows) == REPLICATES else None,
            'seconds': round(time.perf_counter() - started, 6), 'retained': rows}


def main_primary():
    started = time.perf_counter()
    quality = json.loads((OUT / 'controls.json').read_text())['qualified']
    csv_full, csv_bodies = read_ciphertext()
    full, packet, coordinates = physical_bodies()
    assert full == csv_full
    assert {name: tuple(labels) for name, labels in packet.items()} == csv_bodies
    entries = atlas_entries()
    edges, excluded = build_edges(packet, entries)
    trials, result = evaluate(packet, entries, edges)
    replays, matches = verify(packet, entries, trials, result, witnesses=True)
    hit_rows = physical_hits(packet, result, matches, coordinates)
    endpoints = make_catalogue(entries)
    protected, _ = geometry(packet, entries)
    runs, movable = free_runs(packet, protected)

    brute = runpy.run_path(str(BRUTE))['brute_detector']
    nulls = []

    def score_packet(candidate):
        candidate_trials, candidate_result = evaluate(candidate, entries, edges)
        checked, _ = verify(candidate, entries, candidate_trials, candidate_result)
        return checked, candidate_result

    with subprocess.Popen(['node', str(WRAPPER)], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                          text=True) as process:
        cuts, observed_endpoints = selector(process, packet)
        assert cuts == CUTS == cut_replay(packet)
        assert observed_endpoints == endpoints and verify_selector(brute, packet, endpoints)
        for law, seed in LAWS:
            nulls.append(null_law(process, brute, packet, protected, runs, endpoints,
                                  result['statistic'], law, seed, score_packet))
            print(json.dumps({key: value for key, value in nulls[-1].items() if key != 'retained'}),
                  flush=True)
    assert process.returncode == 0
    complete = all(null['tail'] is not None for null in nulls)
    empty_menu = not any(hit_rows.values())
    signal = (quality and complete and result['nomination_score'] > 0 and result['statistic'] == 2
              and all(Fraction(null['tail']) <= Fraction(1, 20) for null in nulls))
    verdict = 'SIGNAL' if signal else 'NOTHING' if quality and complete and empty_menu else 'UNCLEAR'
    report = {key: result[key] for key in ('nominee', 'nomination_score', 'training_scores',
                                           'rivals', 'statistic')}
    report.update({
        'qualified_controls': quality, 'verdict': verdict, 'observed_hits': hit_rows,
        'selected_groups': [[trial_key(hit) for hit in group] for group in result['heldout_groups']],
        'witnesses': [trial_key(hit) for hit in result['witnesses']], 'replayed_eye_trials': replays,
        'excluded_edges': excluded, 'eligible_edges': len(edges), 'protected_cells': sum(map(len, protected.values())),
        'free_runs': len(runs), 'rotation_mutable_cells': sum(map(len, movable.values())),
        'cuts': cuts, 'catalogue_endpoints': endpoints, 'csv_dimensions': {k: len(v) for k, v in full.items()},
        'nulls': nulls, 'seconds': round(time.perf_counter() - started, 6),
    })
    write('primary.json', report)
    print(json.dumps({key: value for key, value in report.items()
                      if key not in ('training_scores', 'observed_hits', 'nulls', 'catalogue_endpoints')}))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage', choices=('controls', 'primary'))
    args = parser.parse_args()
    if args.stage == 'controls':
        started = time.perf_counter()
        result = controls(verify)
        result['seconds'] = round(time.perf_counter() - started, 6)
        write('controls.json', result)
        print(json.dumps({key: value for key, value in result.items() if key != 'packets'}))
    else:
        main_primary()


if __name__ == '__main__':
    main()
