"""Fresh supplied-marker packets and matched local-edit controls."""

import random
from collections import Counter

from operator_test import build_edges, evaluate_trials, iter_trials, reversal_hit, trial_key
from screen import has_double


SEED = 12302026
CORE_SPECS = (('P01', 'E1', 'E2', 25, 3), ('P06', 'E3', 'E4', 28, 3),
              ('P18', 'W4', 'E5', 33, 5))
ALL_BODIES = ('E1', 'W1', 'E2', 'W2', 'E3', 'W3', 'E4', 'W4', 'E5')
LENGTH = 110
CORE_START = 42
PLANTS = 16
ATTEMPT_CAP = 1000


def substitute(values, chart):
    return [chart[v] for v in values]


def random_no_double(rng, labels, size):
    seq = []
    for _ in range(size):
        value = rng.choice(labels)
        while seq and value == seq[-1]:
            value = rng.choice(labels)
        seq.append(value)
    return seq


def make_site(rng, marker, width, repeats, side, edited, at, mode):
    alphabet = [rank for rank in range(83) if rank != marker]
    distinct = width - repeats
    charts = [rng.sample(alphabet, len(alphabet)) + [marker] for _ in range(2)]
    unknown = set(rng.sample([j for j in range(11) if j not in (at, at + 1)], 3))
    for tries in range(1, ATTEMPT_CAP + 1):
        core = list(range(distinct)) + rng.sample(range(distinct), repeats)
        rng.shuffle(core)
        clean = [rng.randrange(distinct, 82) if j in unknown else rng.randrange(distinct)
                 for j in range(11)]
        pair = []
        for i, chart in enumerate(charts):
            flank = clean.copy()
            if mode == 'in_place':
                flank.insert(at, 82)
                if i == edited:
                    flank[at + 1], flank[at + 2] = flank[at + 2], flank[at + 1]
            elif i == edited:
                if mode == 'insert_swap':
                    flank[at], flank[at + 1] = flank[at + 1], flank[at]
                flank.insert(at, 82)
            elif side == 'left':
                flank.insert(0, rng.randrange(distinct, 82))
            else:
                flank.append(rng.randrange(distinct, 82))

            left = flank if side == 'left' else random_no_double(rng, list(range(82)), 12)
            right = flank if side == 'right' else random_no_double(rng, list(range(82)), 12)
            seq = (random_no_double(rng, list(range(82)), CORE_START - 12) + left + core + right
                   + random_no_double(rng, list(range(82)), LENGTH - CORE_START - width - 12))
            pair.append(substitute(seq, chart))
        if not any(map(has_double, pair)):
            return pair, clean, charts, tries
    raise RuntimeError(f'planted adjacent-double cap at {side}, {edited}, {at}, {mode}')


def verify_plant(pair, clean, charts, start, side, edited, at, mode):
    inverse = [{label: token for token, label in enumerate(chart)} for chart in charts]
    halos = [[inverse[i][glyph] for glyph in seq[start:start + 12]]
             for i, seq in enumerate(pair)]
    edited_halo = list(halos[edited])
    assert edited_halo[at] == 82
    if mode == 'in_place':
        expected = halos[1 - edited]
        assert expected[at] == 82
        assert (edited_halo[:at + 1] + [edited_halo[at + 2], edited_halo[at + 1]]
                + edited_halo[at + 3:]) == expected
    else:
        other = halos[1 - edited]
        assert (other[1:] if side == 'left' else other[:-1]) == clean
        erased = edited_halo[:at] + edited_halo[at + 1:]
        if mode == 'insert_swap':
            erased = erased[:at] + [erased[at + 1], erased[at]] + erased[at + 2:]
        assert erased == clean


def make_packet(rng, case, marker, mode):
    packet = {}
    entries = []
    expected = []
    plant_tries = []
    for index, (id_, src, dst, width, repeats) in enumerate(CORE_SPECS):
        side = ('left', 'right')[(case + index) % 2]
        edited = (case // 2 + index) % 2
        at = (case + 3 * index) % 8
        pair, clean, charts, tries = make_site(rng, marker, width, repeats, side, edited, at, mode)
        plant_tries.append(tries)
        packet[src], packet[dst] = pair
        entries.append((id_, (src, CORE_START, CORE_START + width),
                        (dst, CORE_START, CORE_START + width)))
        start = CORE_START - 12 if side == 'left' else CORE_START + width
        verify_plant(pair, clean, charts, start, side, edited, at, mode)
        expected.append((id_, side, edited, at))
    labels = [rank for rank in range(83) if rank != marker]
    for body in ALL_BODIES:
        if body not in packet:
            packet[body] = random_no_double(rng, labels, LENGTH)
    return packet, entries, expected, plant_tries


def controls(replay):
    master = random.Random(SEED)
    rows = []
    for case in range(PLANTS):
        marker = master.randrange(83)
        case_seed = master.getrandbits(64)
        modes = ('insert_swap', 'deletion' if case < 8 else 'in_place')
        for mode in modes:
            packet, entries, expected, tries = make_packet(random.Random(case_seed), case, marker, mode)
            edges, excluded = build_edges(packet, entries)
            assert not excluded
            trials = list(iter_trials(packet, edges))
            index = {trial_key(trial): trial for trial in trials}
            genuine = [index[key] for key in expected]
            assert all(trial.marker == marker for trial in genuine)
            supplied = evaluate_trials(trials, supplied_rank=marker)
            nominated = evaluate_trials(trials)
            replay(packet, entries, trials, nominated)
            identity_events = [reversal_hit(trial) for trial in genuine]
            rows.append({'case': case, 'case_seed': case_seed, 'mode': mode, 'marker': marker,
                         'gen_tries': tries, 'true_site_passes': identity_events,
                         'both_true_holdout_pass': all(identity_events[1:]),
                         'true_site_scores': [trial.scores for trial in genuine],
                         'true_trial_keys': expected, 'supplied_statistic': supplied['statistic'],
                         'nominee': nominated['nominee'],
                         'nominated_statistic': nominated['statistic']})
    counts = {}
    for mode in ('insert_swap', 'deletion', 'in_place'):
        cases = [row for row in rows if row['mode'] == mode]
        counts[mode] = Counter({
            'packets': len(cases),
            'both_genuine_sites': sum(row['both_true_holdout_pass'] for row in cases),
            'paired_supplied': sum(row['supplied_statistic'] == 2 for row in cases),
            'correct_nominee': sum(row['marker'] == row['nominee'] for row in cases),
            'paired_nominated': sum(row['nominated_statistic'] == 2 for row in cases),
        })
    qualified = (counts['insert_swap']['both_genuine_sites'] >= 12
                 and counts['deletion']['paired_supplied'] + counts['in_place']['paired_supplied'] <= 1)
    return {'seed': SEED, 'qualified': qualified, 'counts': counts, 'packets': rows}
