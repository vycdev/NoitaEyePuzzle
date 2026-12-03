"""Measure transfer power for planted markers on atlas-maximal edges."""

import json
import random
import subprocess
import time
from collections import Counter

from operator_test import build_edges, evaluate_trials, iter_trials, reversal_hit, trial_key
from independent import verify
from boundaries import exact_scores, strict_specific
from plants import (ALL_BODIES, ATTEMPT_CAP, CORE_SPECS, CORE_START, LENGTH,
                    random_no_double, substitute, verify_plant)
from run import write
from catalogue import WRAPPER, make_catalogue, selector
from screen import has_double


SEED = 12352026
REPLICATES = 64
DOSES = (1, 2, 4, 8)
SEMANTIC = list(range(82))


def boundary_pair_conflicts(first, second, n_charted):
    return first != second and min(first, second) < n_charted


def maximal_site(rng, marker, width, repeats, side, edited, at, mode, dose):
    alphabet = [rank for rank in range(83) if rank != marker]
    distinct = width - repeats
    charts = [rng.sample(alphabet, len(alphabet)) + [marker] for _ in range(2)]
    near, nearest_raw = (10, 11) if side == 'left' else (0, 0)
    if mode == 'partial':
        present = set(rng.sample(range(11), dose))
    else:
        present = {near, *rng.sample([i for i in range(11) if i != near], dose - 1)}

    for tries in range(1, ATTEMPT_CAP + 1):
        core = list(range(distinct)) + rng.sample(range(distinct), repeats)
        rng.shuffle(core)
        clean = [rng.randrange(distinct) if j in present else rng.randrange(distinct, 82) for j in range(11)]
        operated = clean.copy()
        if mode in ('exact', 'partial'):
            operated[at], operated[at + 1] = operated[at + 1], operated[at]
        operated.insert(at, 82)
        comparison = clean.copy()
        if mode == 'in_place':
            comparison.insert(at, 82)
            operated[at + 1], operated[at + 2] = operated[at + 2], operated[at + 1]
        else:
            comparison.insert(0 if side == 'left' else 11, rng.randrange(distinct, 82))
        comparison_before_edit = comparison.copy()
        if mode == 'partial':
            forbidden = {operated[nearest_raw], comparison[nearest_raw]}
            comparison[nearest_raw] = rng.choice([j for j in range(distinct) if j not in forbidden])

        annotated = []
        for i in range(2):
            flank = operated if i == edited else comparison
            independent_flank = random_no_double(rng, SEMANTIC, 12)
            if side == 'left':
                independent_flank[0] = i
                left, right = flank, independent_flank
            else:
                independent_flank[-1] = i
                left, right = independent_flank, flank
            annotated.append(random_no_double(rng, SEMANTIC, CORE_START - 12) + left + core + right
                             + random_no_double(rng, SEMANTIC, LENGTH - CORE_START - width - 12))
        if any(map(has_double, annotated)):
            continue

        end = CORE_START + width
        assert boundary_pair_conflicts(annotated[0][CORE_START - 1], annotated[1][CORE_START - 1], distinct)
        assert boundary_pair_conflicts(annotated[0][end], annotated[1][end], distinct)
        pair = [substitute(seq, chart) for seq, chart in zip(annotated, charts)]
        if mode == 'partial':
            # Replay the true insertion/swap before the one separately recorded substitution.
            start = CORE_START - 12 if side == 'left' else end
            restored_pair = [seq.copy() for seq in pair]
            other = 1 - edited
            restored_pair[other][start + nearest_raw] = charts[other][comparison_before_edit[nearest_raw]]
            verify_plant(restored_pair, clean, charts, start, side, edited, at, 'insert_swap')
        else:
            start = CORE_START - 12 if side == 'left' else end
            verify_plant(pair, clean, charts, start, side, edited, at,
                         'insert_swap' if mode == 'exact' else mode)
        return pair, sorted(present), tries
    raise RuntimeError(f'maximal-site adjacent-double cap at {mode}, {dose}, {side}, {edited}, {at}')


def maximal_packet(rng, case, marker, mode, dose):
    packet = {}
    entries = []
    placed = []
    for i, (id_, src, dst, width, repeats) in enumerate(CORE_SPECS):
        side = 'left' if (case + i) % 2 == 0 or mode == 'in_place' else 'right'
        edited = (case // 2 + i) % 2
        if mode == 'partial':
            at = (case + 3 * i) % 8
        elif side == 'right':
            at = 0
        else:
            at = 11 if mode == 'deletion' else 9
        pair, present, attempts = maximal_site(rng, marker, width, repeats, side, edited, at, mode, dose)
        packet[src], packet[dst] = pair
        entries.append((id_, (src, CORE_START, CORE_START + width),
                        (dst, CORE_START, CORE_START + width)))
        placed.append({'key': (id_, side, edited, at), 'charted_positions': present, 'attempts': attempts})
    alphabet = [rank for rank in range(83) if rank != marker]
    for body in ALL_BODIES:
        if body not in packet:
            packet[body] = random_no_double(rng, alphabet, LENGTH)
    return packet, entries, placed


def candidate_report(process, rng, case, mode, dose):
    marker = rng.randrange(83)
    generation_seed = rng.getrandbits(64)
    packet, entries, placed = maximal_packet(random.Random(generation_seed), case, marker, mode, dose)
    cuts, discovered = selector(process, packet)
    expected = make_catalogue(entries)
    expected_count = len(set(expected) & set(discovered))
    edges, excluded = build_edges(packet, entries)
    assert not excluded
    if mode == 'partial':
        trials = list(iter_trials(packet, edges))
        compat = None
        matches = reversal_hit
        learned = evaluate_trials(trials)
        checked, _ = verify(packet, entries, trials, learned)
    else:
        trials, learned, checked, compat = exact_scores(packet, entries, edges)

        def matches(trial):
            return reversal_hit(trial) and strict_specific(compat[trial_key(trial)])

    index = {trial_key(trial): trial for trial in trials}
    supplied = evaluate_trials(trials, supplied_rank=marker, is_hit=matches)
    true_sites = []
    for site in placed:
        trial = index.get(site['key'])
        if trial is None:
            assert mode == 'deletion' and site['key'][3] == 11
            true_sites.append(None)
        else:
            assert trial.marker == marker
            true_sites.append(matches(trial))
            site['scores'] = trial.scores
            if compat is not None:
                site['exact_compatibility'] = compat[site['key']]

    return {'case': case, 'generation_seed': generation_seed, 'marker': marker, 'sites': placed,
            'mode': mode, 'dose': dose, 'true_holds': true_sites, 'verified_trials': checked,
            'expected_in_catalogue': expected_count, 'extra_endpoints': len(discovered) - expected_count,
            'cuts': cuts, 'supplied_statistic': supplied['statistic'], 'nominee': learned['nominee'],
            'learned_statistic': learned['statistic']}


def report_counts(rows):
    counts = Counter()
    for row in rows:
        counts['packets'] += 1
        counts['catalogue_all_three'] += row['expected_in_catalogue'] == 3
        counts['catalogue_exact'] += row['expected_in_catalogue'] == 3 and row['extra_endpoints'] == 0
        counts['extra_endpoints'] += row['extra_endpoints']
        counts['sites_detected'] += sum(bool(hit) for hit in row['true_holds'])
        counts['both_genuine_sites'] += all(row['true_holds'][1:])
        counts['paired_supplied'] += row['supplied_statistic'] == 2
        counts['correct_nominee'] += row['nominee'] == row['marker']
        counts['correct_nominee_and_positive_score'] += row['nominee'] == row['marker'] and bool(row['true_holds'][0])
        counts['paired_learned'] += row['learned_statistic'] == 2
        counts['replayed_trials'] += row['verified_trials']
    return counts


def main():
    started = time.perf_counter()
    rng = random.Random(SEED)
    arms = [(mode, dose, REPLICATES) for mode in ('exact', 'partial') for dose in DOSES]
    arms.extend((mode, 8, 8) for mode in ('deletion', 'in_place'))
    summary = {}
    rows = []
    with subprocess.Popen(['node', str(WRAPPER)], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                          text=True) as process:
        for mode, dose, replicates in arms:
            cases = [candidate_report(process, rng, case, mode, dose) for case in range(replicates)]
            summary[f'{mode}/{dose}'] = report_counts(cases)
            rows.extend(cases)
            print(json.dumps({f'{mode}/{dose}': summary[f'{mode}/{dose}']}), flush=True)
    assert process.returncode == 0
    assert all(not summary[f'{mode}/1']['both_genuine_sites'] for mode in ('exact', 'partial'))
    qualified = (summary['exact/8']['both_genuine_sites'] >= 48
                 and summary['deletion/8']['paired_supplied'] + summary['in_place/8']['paired_supplied'] <= 1)
    output = {'seed': SEED, 'qualified_exact': qualified, 'summary': summary, 'packets': rows,
              'seconds': round(time.perf_counter() - started, 6)}
    write('power.json', output)
    print(json.dumps({key: value for key, value in output.items() if key != 'packets'}))


if __name__ == '__main__':
    main()
