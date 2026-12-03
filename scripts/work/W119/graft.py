#!/usr/bin/env python3
"""Test the boundary-selection obstruction on a finite oracle and matched edits."""

import argparse
import random
import time
from collections import Counter, defaultdict
from itertools import combinations, permutations, product

from boundary import (
    EXTENT, HALO, GENERATED, RESULTS, Site, digest, entries_from_rows, evaluate_site, file_record,
    load, open_brute, open_detector, read_bodies, save, score_packet, selector, simple_report,
    sites_from_entries,
)
from literal import (
    check_histograms, independent_catalogue, kernel, literal_indices, outward, test_literal, verify_packet,
)
from plants import (
    ANSWERS, PACKETS, PREDICTIONS, layouts, make_packet, no_double, story, verify_truth,
)


DIRECTIONS = ('insertion', 'deletion')
GRAFT_PACKETS = GENERATED / 'graft_packets.json'
GRAFT_ANSWERS = GENERATED / 'graft_answers.json'
GRAFT_PREDICTIONS = GENERATED / 'graft_predictions.json'


def shape(seq):
    first = {}
    return tuple(first.setdefault(x, i) for i, x in enumerate(seq))


def shortcut(a, b, core):
    assert len(a) == len(b) >= 2
    domain, image = set(x for x, _ in core), set(y for _, y in core)
    if any(x in domain for x in a[1:]):
        return False, False
    return (a[0] not in domain and shape(a[:-1]) == shape(a[1:]),
            b[0] not in image and shape(b[:-1]) == shape(b[1:]))


def literal_phases(a, b, core):
    return tuple(kernel(core + [(a[i], b[j]) for i, j in literal_indices(event, 0, len(a))])
                 for event in DIRECTIONS)


def finite_theorem():
    a4 = range(4)
    maps = [list(zip(src, dst)) for rank in range(3) for src in combinations(a4, rank)
            for dst in permutations(a4, rank)]
    attempted = Counter()
    accepted = Counter()
    outcomes = Counter()
    for width in range(1, 5):
        by_shape = defaultdict(list)
        for seq in product(a4, repeat=width):
            if no_double(seq):
                by_shape[shape(seq[1:])].append(seq)
        for group in by_shape.values():
            for a, b in product(group, repeat=2):
                pairs = list(zip(a, b))
                for core in maps:
                    attempted[width] += 1
                    if kernel(core + pairs[:1]) or not kernel(core + pairs[1:]):
                        continue
                    accepted[width] += 1
                    observed = literal_phases(a, b, core)
                    if width == 1:
                        assert observed == (True, True)
                        continue
                    expected = shortcut(a, b, core)
                    assert observed == expected and sum(observed) <= 1
                    assert all(not kernel(core + pairs[:1] + [(a[i], b[j]) for i, j in literal_indices(
                        event, at, width) if (i, j) != (0, 0)])
                               for event in ('substitution', *DIRECTIONS) for at in range(1, width))
                    outcomes[sum(observed)] += 1
    return {'menu': attempted, 'eligible': accepted, 'number_of_compatible_phases': outcomes}


def audit_main():
    packets = load(PACKETS)
    answers = load(ANSWERS)
    predictions = load(PREDICTIONS)
    theorem = Counter()
    preselection = Counter()
    for key, packet in packets.items():
        pred = predictions[key]
        entries = [(id_, tuple(a), tuple(b)) for id_, a, b in pred['entries']]
        by_site = {(i, side): status for i, side, status in pred['dispositions']}
        for site in sites_from_entries(entries):
            status = by_site[site.key]
            if status not in ('selected', 'multiple_defects'):
                continue
            theorem['eligible_first_defect'] += 1
            coords = site.coords(HALO)
            a, b = [tuple(packet[name][i] for i in cells) for name, cells in zip(site.names, coords)]
            core = site.core(packet)
            assert not kernel(core + [(a[0], b[0])])
            if status == 'selected':
                observed = literal_phases(a, b, core)
                assert observed == shortcut(a, b, core) and sum(observed) <= 1
                theorem[f'old_selected_with_{sum(observed)}_phase_options'] += 1
        ans = answers[key]
        if ans['arm'] not in DIRECTIONS:
            continue
        actual, damaged = ans['actual_event']
        site = Site('generated', *(tuple(item) for item in ans['site']), 'left')
        coordinates = site.coords(EXTENT)
        halo = [[packet[name][p] for p in side] for name, side in zip(site.names, coordinates)]
        core = site.core(packet)
        # Use the intact side, where physical indices and latent template indices agree.
        unchanged = 1 - damaged
        known = {arrow[unchanged] for arrow in core}
        window = range(1, 8) if actual == 'insertion' else range(1, 9)
        allowed = all(halo[unchanged][i] not in known for i in window)
        assert allowed == kernel(core + list(zip(*halo))[1:8])
        preselection[f'{actual}: {"compatible" if allowed else "incompatible"}'] += 1
    return {'theorem': theorem, 'planted_raw_collinear_screen_by_actual_event': preselection}


def legal_donor(seq, value, dest, lo, hi):
    for donor, observed in enumerate(seq):
        if observed != value or donor < 25 or lo - EXTENT - 1 <= donor < hi + 2:
            continue
        amended = seq.copy()
        amended[dest], amended[donor] = amended[donor], amended[dest]
        if no_double(amended):
            return donor
    return None


def one_graft(packet, site, arm):
    index_pair = literal_indices(arm, 0, EXTENT)[4]
    coordinate_pair = [coord[j] for coord, j in zip(site.coords(EXTENT), index_pair)]
    for arrow in sorted(set(site.core(packet))):
        donors = [legal_donor(packet[name], x, dest, lo, hi)
                  for (name, lo, hi), x, dest in zip((site.source, site.target), arrow, coordinate_pair)]
        if None in donors:
            continue
        child = {name: seq.copy() for name, seq in packet.items()}
        moves = []
        for name, target, donor in zip(site.names, coordinate_pair, donors):
            seq = child[name]
            moves.append({'body': name, 'target': target, 'donor': donor, 'before': [seq[target], seq[donor]]})
            seq[target], seq[donor] = seq[donor], seq[target]
        return child, {'added_core_arrow': arrow, 'swaps': moves, 'outward_indices': index_pair}
    return None, None


def generate():
    started = time.perf_counter()
    hist = {name: Counter(seq) for name, seq in read_bodies().items()}
    rng = random.Random(119231226)
    chosen_layouts = layouts(rng)
    jobs = list(product(range(2), range(12), range(2)))
    rng.shuffle(jobs)
    packets = {}
    index = {}
    for serial, (arm_i, row, _) in enumerate(jobs, 1):
        index.setdefault((arm_i, row), []).append(f'G{serial:02}')
    answers = []
    for arm_i, arm in enumerate(DIRECTIONS):
        for row, layout in enumerate(chosen_layouts):
            seed = 119331226 + 100 * arm_i + row
            parent, intervals, attempts, shuffles = make_packet(arm, layout, hist, random.Random(seed), 0)
            intended = Site('intended', *intervals, 'left')
            child, trace = one_graft(parent, intended, arm)
            parent_id, child_id = index[arm_i, row]
            packets[parent_id] = parent
            if child is not None:
                packets[child_id] = child
                check_histograms(child, hist)
            answer = {'arm': arm, 'layout': layout, 'layout_index': row, 'actual_event': story(arm, layout['block']),
                      'site': intervals, 'seed': seed, 'fragment_attempts': attempts, 'fill_attempts': shuffles,
                      'parent': parent_id, 'child': child_id if trace else None, 'graft': trace}
            verify_truth(parent, answer)
            if child is not None:
                verify_truth(child, answer)
            answers.append(answer)
    out = {'packets': save(GRAFT_PACKETS, packets, compact=True), 'answers': save(GRAFT_ANSWERS, answers, compact=True),
           'wall_seconds': round(time.perf_counter() - started, 6)}
    save(RESULTS / 'graft_input.json', out)
    print(out, flush=True)


def diagnostic(packet, entries, original, report_candidates=False):
    positive = set()
    for row in original['selected']:
        hit = Site(row['id'], row['source'], row['target'], row['side'])
        positive.update(hit.wholly_labeled_cells(HALO))
    tested = {}
    for site in sites_from_entries(entries):
        if not site.in_body(packet, EXTENT):
            continue
        core = site.core(packet)
        a, b = [outward(endpoint, site.side, EXTENT) for endpoint in (site.source, site.target)]
        first = packet[a[0][0]][a[0][1]], packet[b[0][0]][b[0][1]]
        if kernel(core + [first]):
            continue
        score = evaluate_site(packet, site, positive, set(), set(), {name: set() for name in packet})
        for row in score['candidates']:
            status, pred, indices, raw_count = test_literal(packet, a, b, core, row['type'], row['at'], positive)
            assert status == row['status']
            if indices is not None:
                assert tuple(indices) == row['paired_indices']
                assert len(pred) == len(row['predictions']) and raw_count == row['raw_prediction_occurrences']
        tested[site.key] = {'status': score['status'], 'types': score['supported_types']}
        if report_candidates:
            tested[site.key]['candidates'] = [
                [row['type'], row['at'], row['status'], len(row.get('predictions', [])),
                 row.get('raw_prediction_occurrences', 0)]
                for row in score['candidates'] if row['status'] != 'inner_conflict'
            ]
    return [[*key, row] for key, row in tested.items()]


def score():
    started = time.perf_counter()
    packets = load(GRAFT_PACKETS)
    brute = open_brute()
    sealed = {}
    with open_detector() as detector:
        for ident, packet in packets.items():
            cuts, selected = selector(detector, packet)
            independent_catalogue(brute, packet, cuts, selected)
            entries = entries_from_rows(selected)
            standard = score_packet(packet, entries)
            verify_packet(packet, entries, standard)
            alternate = diagnostic(packet, entries, standard)
            sealed[ident] = {'cuts': cuts, 'catalogue': entries, 'standard': simple_report(standard),
                             'dispositions': [[*key, value] for key, value in standard['status'].items()],
                             'diagnostic': alternate, 'packet_sha256': digest(packet)}
    assert detector.returncode == 0
    out = {'predictions': save(GRAFT_PREDICTIONS, sealed, compact=True),
           'wall_seconds': round(time.perf_counter() - started, 6)}
    save(RESULTS / 'graft_seal.json', out)
    print(out, flush=True)


def grade_packet(selected, packet, answer):
    assert digest(packet) == selected['packet_sha256']
    matching = [id_ for id_, left, right in selected['catalogue'] if [left, right] == answer['site']]
    if not matching:
        return {'standard': 'core_not_selected', 'diagnostic': 'core_not_selected'}
    (id_,) = matching
    baseline = {(i, s): state for i, s, state in selected['dispositions']}[id_, 'left']
    tested = {(i, s): result for i, s, result in selected['diagnostic']}
    diagnose = tested[id_, 'left']
    assert len(diagnose['types']) <= 4
    standard = baseline
    if baseline == 'selected':
        [result] = [row for row in selected['standard']['selected'] if (row['id'], row['side']) == (id_, 'left')]
        standard = 'correct' if result['supported_types'] == [answer['arm']] else result['status']
    return {'standard': standard, 'diagnostic': 'correct' if diagnose['types'] == [answer['arm']] else diagnose['status']}


def grade():
    started = time.perf_counter()
    inputs = load(RESULTS / 'graft_input.json')
    seal = load(RESULTS / 'graft_seal.json')
    assert inputs['answers'] == file_record(GRAFT_ANSWERS) and inputs['packets'] == file_record(GRAFT_PACKETS)
    assert seal['predictions'] == file_record(GRAFT_PREDICTIONS)
    packets, answers, predicted = map(load, (GRAFT_PACKETS, GRAFT_ANSWERS, GRAFT_PREDICTIONS))
    counts = {arm: Counter() for arm in DIRECTIONS}
    cases = []
    for answer in answers:
        tag = answer['arm']
        p = answer['parent']
        c = answer['child']
        verify_truth(packets[p], answer)
        old = grade_packet(predicted[p], packets[p], answer)
        counts[tag]['parent_ordinary_' + old['standard']] += 1
        new = None
        if c is not None:
            counts[tag]['constructed_graft'] += 1
            verify_truth(packets[c], answer)
            rebuilt = {n: seq.copy() for n, seq in packets[p].items()}
            for swap in answer['graft']['swaps']:
                seq = rebuilt[swap['body']]
                a, b = swap['target'], swap['donor']
                assert [seq[a], seq[b]] == swap['before']
                seq[a], seq[b] = seq[b], seq[a]
                assert no_double(seq)
            assert rebuilt == packets[c]
            new = grade_packet(predicted[c], packets[c], answer)
            counts[tag]['graft_ordinary_' + new['standard']] += 1
            if old['diagnostic'] == new['diagnostic'] == 'correct':
                counts[tag]['both_diagnostic_correct'] += 1
        cases.append({'parent': old, 'child': new, **answer})
    success = all(t['constructed_graft'] > 0 and not t['graft_ordinary_correct'] and
                  not t['graft_ordinary_unique_type'] and not t['graft_ordinary_no_supported_type'] and
                  not t['graft_ordinary_ambiguous_type'] and t['both_diagnostic_correct'] >= 9
                  for t in counts.values())
    report = {'counts': counts, 'dose_prediction_passed': success, 'cases': cases,
              'finite_theorem': finite_theorem(), 'baseline_check': audit_main(),
              'wall_seconds': round(time.perf_counter() - started, 6)}
    save(RESULTS / 'graft.json', report)
    print({k: v for k, v in report.items() if k != 'cases'}, flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage', choices=('generate', 'score', 'grade'))
    {'generate': generate, 'score': score, 'grade': grade}[parser.parse_args().stage]()
