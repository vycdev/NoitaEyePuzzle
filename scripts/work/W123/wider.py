"""Exhaust nested outward widths while preserving each marker and its two successors."""

import json
import random
import runpy
import subprocess
import time
from collections import Counter
from fractions import Fraction
from itertools import accumulate

from operator_test import (Trial, atlas_entries, build_edges, evaluate_trials, reversal_hit,
                           trial_key)
from independent import physical_bodies
from plants import (ALL_BODIES, ATTEMPT_CAP, CORE_SPECS, CORE_START, LENGTH,
                    random_no_double, substitute)
from run import null_law, write
from catalogue import (BRUTE, CUTS, WRAPPER, cut_replay, make_catalogue, selector)
from flanks import free_runs, geometry
from screen import has_double


MAXIMUM = 30
MINIMUM = 12
PREFIX = 24
SEED = 12392026
NULLS = (('rotation', 12372026), ('shape', 12382026))
TOKENS = list(range(82))


def near_outward(body, core, side, n):
    lo, hi = core
    return list(reversed(body[lo - n:lo])) if side == 'left' else body[hi:hi + n]


def cumulative_matches(halos, chart, edited, marker, successors, size):
    one, two = successors
    swap = {one: two, two: one}
    scores = []
    for remove, reverse in ((False, False), (True, False), (True, True), (False, True)):
        altered = []
        for offset in range(size - 1):
            raw = offset + int(remove and offset >= marker)
            altered.append(halos[edited][swap.get(raw, raw) if reverse else raw])
        other = halos[1 - edited]
        pairs = zip(altered, other) if edited == 0 else zip(other, altered)
        scores.append(list(accumulate(chart.get(x) == y for x, y in pairs)))
    return scores


def explicit_score(packet, edge, edited, position):
    halos = [packet[body][lo:lo + edge.width] for body, lo in zip(edge.bodies, edge.starts)]
    counts = []
    for remove, reverse in ((False, False), (True, False), (True, True), (False, True)):
        left, right = [list(halo) for halo in halos]
        edited_halo = (left, right)[edited]
        if reverse:
            edited_halo[position + 1:position + 3] = edited_halo[position + 1:position + 3][::-1]
        if remove:
            del edited_halo[position]
        if edge.side == 'left':
            left, right = left[-edge.width + 1:], right[-edge.width + 1:]
        else:
            left, right = left[:edge.width - 1], right[:edge.width - 1]
        pairs = set(edge.chart.items())
        counts.append(sum((x, y) in pairs for x, y in zip(left, right)))
    return tuple(counts)


def widest_trials(packet, edges):
    representatives = []
    audit = Counter()
    receipts = []
    for edge in edges:
        if edge.side == 'left':
            limit = min(MAXIMUM, *(lo - PREFIX for lo, _ in edge.core))
        else:
            assert all(hi >= PREFIX for _, hi in edge.core)
            limit = min(MAXIMUM, *(len(packet[body]) - hi for body, (_, hi) in zip(edge.bodies, edge.core)))
        if limit < MINIMUM:
            audit['left_edges_clipped_by_fixed_prefix'] += 1
            continue
        halos = [near_outward(packet[body], core, edge.side, limit) for body, core in zip(edge.bodies, edge.core)]
        for edited in (0, 1):
            for base_position in range(10):
                if edge.side == 'left':
                    marker, step = MINIMUM - 1 - base_position, -1
                else:
                    marker, step = base_position, 1
                sums = cumulative_matches(halos, edge.chart, edited, marker,
                                          (marker + step, marker + 2 * step), limit)
                width_rows = []
                for width in range(MINIMUM, limit + 1):
                    extension = width - MINIMUM if edge.side == 'left' else 0
                    extended = edge._replace(starts=tuple(lo - extension for lo in edge.starts), width=width)
                    position = base_position + extension
                    scores = tuple(row[width - 2] for row in sums)
                    assert scores == explicit_score(packet, extended, edited, position)
                    width_rows.append(Trial(extended, edited, position, halos[edited][marker], scores))
                differences = {row.scores[2] - row.scores[1] for row in width_rows}
                assert len(differences) == 1
                difference = differences.pop()
                chosen = next((row for row in width_rows if reversal_hit(row)), width_rows[0])
                phase = 'training' if edge.id <= 'P05' else 'heldout'
                audit[f'{phase}_physical_placements'] += 1
                audit[f'{phase}_positive_local_lift'] += difference > 0
                audit[f'{phase}_width_trials'] += len(width_rows)
                audit[f'{phase}_rescued'] += chosen.edge.width > MINIMUM
                best_delta = max(trial.scores[2] - trial.scores[0] for trial in width_rows)
                receipts.append({'key_at_width_12': trial_key(width_rows[0]), 'marker': chosen.marker,
                                 'local_lift': difference, 'maximum_gain_over_identity': best_delta,
                                 'maximum_width': limit, 'selected_width': chosen.edge.width})
                representatives.append(chosen)
    return representatives, audit, receipts


def wide_controls():
    master = random.Random(SEED)
    cases = []
    for case in range(16):
        case_seed = master.getrandbits(64)
        rng = random.Random(case_seed)
        marker = rng.randrange(83)
        packet = ({}, {})
        entries = []
        expected = []
        charted = []
        alphabet = [rank for rank in range(83) if rank != marker]
        for i, (id_, src, dst, width, repeats) in enumerate(CORE_SPECS):
            end = CORE_START + width
            edited = (case + i) % 2
            charts = [rng.sample(alphabet, len(alphabet)) + [marker] for _ in range(2)]
            visible = {0, 1, *rng.sample(range(11, 29), 3)}
            distinct = width - repeats
            for _ in range(ATTEMPT_CAP):
                core = list(range(distinct)) + rng.sample(range(distinct), repeats)
                rng.shuffle(core)
                clean = [rng.randrange(distinct) if j in visible else rng.randrange(distinct, 82) for j in range(29)]
                original = []
                control = []
                for k, chart in enumerate(charts):
                    prefix = random_no_double(rng, TOKENS, CORE_START - 1) + [k]
                    suffix = random_no_double(rng, TOKENS, LENGTH - end - MAXIMUM)
                    if k == edited:
                        flank = [82, clean[1], clean[0]] + clean[2:]
                        rival = [82] + clean
                    else:
                        flank = clean + [rng.randrange(distinct, 82)]
                        rival = flank
                    original.append(substitute(prefix + core + flank + suffix, chart))
                    control.append(substitute(prefix + core + rival + suffix, chart))
                if not any(map(has_double, original + control)):
                    break
            else:
                raise RuntimeError(f'wide-rescue control generation cap at {case}, {id_}')
            entries.append((id_, (src, CORE_START, end), (dst, CORE_START, end)))
            expected.append((id_, 'right', edited, 0))
            charted.append(sorted(visible))
            for arm, body_values in zip(packet, (original, control)):
                arm[src], arm[dst] = body_values
            for arm in (original, control):
                raw = [charts[k].index(arm[k][end]) for k in range(2)]
                assert 82 in raw and clean[0] in raw
                assert [charts[k].index(arm[k][CORE_START - 1]) for k in range(2)] == [0, 1]
            inverse = [charts[edited].index(label) for label in original[edited][end:end + MAXIMUM]]
            assert inverse[0] == 82 and [inverse[2], inverse[1]] + inverse[3:] == clean

        for body in ALL_BODIES:
            if body not in packet[0]:
                background = random_no_double(rng, alphabet, LENGTH)
                for arm in packet:
                    arm[body] = background
        reports = []
        for mode, arm in zip(('rescue', 'deletion'), packet):
            edges, _ = build_edges(arm, entries)
            trials, audit, _ = widest_trials(arm, edges)
            grades = evaluate_trials(trials, supplied_rank=marker)
            learned = evaluate_trials(trials)
            genuine = {trial_key(trial): trial for trial in trials if trial.edge.side == 'right'}
            true = [genuine[key] for key in expected]
            success = [trial.edge.width > 12 and reversal_hit(trial) for trial in true]
            if mode == 'rescue':
                for trial in true:
                    scores_12 = explicit_score(arm, trial.edge._replace(width=12), trial.edited, 0)
                    assert scores_12[2] - scores_12[0] == 1 and scores_12[2] - scores_12[1] == 2
            reports.append({'arm': mode, 'true_site_rescues': success,
                            'shortest_widths': [trial.edge.width for trial in true],
                            'paired_supplied': grades['statistic'], 'nominee': learned['nominee'],
                            'paired_learned': learned['statistic'], 'checks': audit})
        cases.append({'case': case, 'seed': case_seed, 'marker': marker, 'sites': expected,
                      'charted': charted, 'arms': reports})
    power = sum(all(case['arms'][0]['true_site_rescues'][1:]) for case in cases)
    false = sum(case['arms'][1]['paired_supplied'] == 2 for case in cases)
    qualified = power >= 12 and false <= 1
    return {'seed': SEED, 'qualified': qualified, 'powered': power, 'false_pairs': false, 'cases': cases}


def conditional_nulls(packet, entries, edges, statistic):
    if statistic == 0:
        return {'tails': ['1', '1'], 'zero_statistic_certain_tail': True}
    endpoints = make_catalogue(entries)
    protected, _ = geometry(packet, entries)
    runs, _ = free_runs(packet, protected)
    brute = runpy.run_path(str(BRUTE))['brute_detector']

    def score_packet(candidate):
        trials, audit, _ = widest_trials(candidate, edges)
        return audit['training_width_trials'] + audit['heldout_width_trials'], evaluate_trials(trials)

    with subprocess.Popen(['node', str(WRAPPER)], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                          text=True) as process:
        cuts, actual = selector(process, packet)
        assert cuts == CUTS == cut_replay(packet) and actual == endpoints
        references = [null_law(process, brute, packet, protected, runs, endpoints, statistic, law, seed,
                               score_packet) for law, seed in NULLS]
    assert process.returncode == 0
    return {'tails': [row['tail'] for row in references], 'samples': references}


def main():
    started = time.perf_counter()
    controls = wide_controls()
    _, packet, _ = physical_bodies()
    entries = atlas_entries()
    edges, _ = build_edges(packet, entries)
    trials, audit, detail = widest_trials(packet, edges)
    scores = evaluate_trials(trials)
    refs = conditional_nulls(packet, entries, edges, scores['statistic'])
    lead = (controls['qualified'] and scores['nomination_score'] > 0 and scores['statistic'] == 2
            and all(tail is not None and Fraction(tail) <= Fraction(1, 20) for tail in refs['tails']))
    status = {key: scores[key] for key in ('nominee', 'nomination_score', 'statistic', 'rivals')}
    report = {'eye': status, 'checks': audit, 'references': refs, 'lead': lead, 'controls': controls,
              'per_placement': detail, 'seconds': round(time.perf_counter() - started, 6)}
    write('wider.json', report)
    print(json.dumps({**status, **audit, 'power': controls['powered'], 'false_pairs': controls['false_pairs'],
                      'qualified': controls['qualified'], 'tails': refs['tails'], 'seconds': report['seconds']}))


if __name__ == '__main__':
    main()
