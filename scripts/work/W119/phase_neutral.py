#!/usr/bin/env python3
"""Synthetic-only test of first-conflict selection without a collinear prefilter."""

import argparse
import random
import time
from collections import Counter
from itertools import product

from boundary import (
    EXTENT, GENERATED, RESULTS, digest, entries_from_rows, file_record, load, open_brute, open_detector,
    read_bodies, save, score_packet, selector,
)
from graft import diagnostic
from literal import check_histograms, independent_catalogue, kernel, literal_indices, verify_packet
from plants import layouts, make_packet, no_double, story, verify_truth


ARMS = ('substitution', 'insertion', 'deletion', 'anchored_decoy')
PHASE_PACKETS = GENERATED / 'phase_packets.json'
PHASE_ANSWERS = GENERATED / 'phase_answers.json'
PHASE_PREDICTIONS = GENERATED / 'phase_predictions.json'


def scramble_flank(packet, intervals, rng):
    replacement = packet.copy()
    attempts = []
    for name, lo, _ in intervals:
        left = lo - EXTENT
        right = lo - 1  # preserve the first conflict, nearest the core
        original = packet[name]
        interior = original[left:right]
        for trial in range(1, 1001):
            rng.shuffle(interior)
            body = original[:left] + interior + original[right:]
            if no_double(body):
                replacement[name] = body
                attempts.append(trial)
                break
        else:
            raise RuntimeError('anchored decoy shuffle cap')
    return replacement, attempts


def generate():
    started = time.perf_counter()
    hist = {name: Counter(seq) for name, seq in read_bodies().items()}
    rng = random.Random(119631226)
    blocked = layouts(rng)
    sample_ids = list(product(range(4), range(12)))
    rng.shuffle(sample_ids)
    packets = {}
    truth = {}
    for serial, (arm_i, group) in enumerate(sample_ids, 1):
        arm, layout = ARMS[arm_i], blocked[group]
        seed = 119731226 + 100 * arm_i + group
        own_rng = random.Random(seed)
        construct = 'substitution' if arm == 'anchored_decoy' else arm
        packet, intervals, attempts, shuffles = make_packet(construct, layout, hist, own_rng)
        answer = {'arm': arm, 'site': intervals, 'layout': layout, 'case_group': group,
                  'seed': seed, 'actual_event': story(construct, layout['block']),
                  'fragment_attempts': attempts, 'fill_attempts': shuffles}
        if arm == 'anchored_decoy':
            decoy, scrambles = scramble_flank(packet, intervals, own_rng)
            answer['scramble_attempts'] = scrambles
            check_histograms(decoy, hist)
            for name, lo, _ in intervals:
                start = lo - EXTENT
                assert packet[name][:start] == decoy[name][:start]
                assert packet[name][lo - 1:] == decoy[name][lo - 1:]
                assert Counter(packet[name][start:lo - 1]) == Counter(decoy[name][start:lo - 1])
            packet = decoy
        else:
            verify_truth(packet, answer)
        row_id = f'R{serial:02}'
        packets[row_id] = packet
        truth[row_id] = answer
    assert len({digest(packet) for packet in packets.values()}) == 48
    out = {'packets': save(PHASE_PACKETS, packets, compact=True), 'answers': save(PHASE_ANSWERS, truth, compact=True),
           'wall_seconds': round(time.perf_counter() - started, 6)}
    save(RESULTS / 'phase_input.json', out)
    print(out, flush=True)


def score():
    started = time.perf_counter()
    packets = load(PHASE_PACKETS)
    brute = open_brute()
    predictions = {}
    with open_detector() as detector:
        for key, packet in packets.items():
            cuts, selected = selector(detector, packet)
            independent_catalogue(brute, packet, cuts, selected)
            entries = entries_from_rows(selected)
            old = score_packet(packet, entries)
            checks = verify_packet(packet, entries, old)
            rows = diagnostic(packet, entries, old)
            predictions[key] = {'cuts': cuts, 'catalogue': entries, 'candidate_sites': rows,
                                'w074_hits': len(old['selected']), 'literal_checks_of_w074_hits': checks,
                                'packet_sha256': digest(packet)}
    assert detector.returncode == 0
    out = {'predictions': save(PHASE_PREDICTIONS, predictions, compact=True),
           'wall_seconds': round(time.perf_counter() - started, 6)}
    save(RESULTS / 'phase_seal.json', out)
    print(out, flush=True)


def pairings(size):
    return {kind: literal_indices(kind, 0, size) for kind in ARMS[:3]}


def alternating_components(size, edits):
    # Build connected components from the actual two sets of shift edges.
    links = {(side, pos): set() for side in range(2) for pos in range(size)}
    for shift in ('insertion', 'deletion'):
        for i, j in edits[shift]:
            links[0, i].add((1, j))
            links[1, j].add((0, i))
    pending = set(links)
    groups = []
    while pending:
        first = pending.pop()
        vertices = {first}
        neighbors = links[first].copy()
        while neighbors:
            node = neighbors.pop()
            if node in pending:
                pending.remove(node)
                vertices.add(node)
                neighbors.update(links[node] - vertices)
        assert len(vertices) == size
        degrees = Counter(len(links[v]) for v in vertices)
        assert degrees[1] == 2 and degrees[2] == size - 2
        groups.append(vertices)
    assert len(groups) == 2
    return groups


def ambiguous_parity(a, b, core, groups):
    bindings = dict(core)
    inverse = {y: x for x, y in core}
    for group in groups:
        left = [a[i] for side, i in group if side == 0]
        right = [b[i] for side, i in group if side == 1]
        given_left = set(left) & set(bindings)
        given_right = set(right) & set(inverse)
        if given_left or given_right:
            assert len(given_left) == len(given_right) == 1
            assert given_left == set(left) and given_right == set(right)
            assert set(map(bindings.get, given_left)) == given_right
            assert min(len(left), len(right)) >= len(a) // 2


def finite_bound():
    reports = {}
    for width in range(2, 9):
        edits = pairings(width)
        groups = alternating_components(width, edits)
        ledger = Counter()
        words = [seq for seq in product(range(3), repeat=width) if no_double(seq)]
        for a, b in product(words, repeat=2):
            all_arrows = {kind: [(a[i], b[j]) for i, j in data] for kind, data in edits.items()}
            for rank in range(4):
                ledger['chart_and_flank_pairs'] += 1
                core = [(x, x) for x in range(rank)]
                if kernel(core + [(a[0], b[0])]):
                    continue
                ledger['first_pair_conflicts'] += 1
                compatible = {kind for kind, arrows in all_arrows.items() if kernel(core + arrows)}
                if {'insertion', 'deletion'} <= compatible:
                    ambiguous_parity(a, b, core, groups)
                    ledger['both_phases'] += 1
                    if any(arrow in core for arrows in all_arrows.values() for arrow in arrows):
                        ledger['both_phases_and_a_core_arrow'] += 1
                for phase in ('insertion', 'deletion'):
                    if {'substitution', phase} <= compatible:
                        # This verifies the stronger bound on all retained pairs, including the seam.
                        assert not any(arrow in core for kind in ('substitution', phase) for arrow in all_arrows[kind])
                        ledger['substitution_and_phase_without_core_reuse'] += 1
        reports[width] = ledger
    witnesses = []
    data = pairings(EXTENT)
    groups = alternating_components(EXTENT, data)
    for two in (False, True):
        a = tuple(0 if i % 2 == 0 else 1 if two else i + 8 for i in range(EXTENT))
        b = tuple(0 if i % 2 == 1 else 1 if two else i + 24 for i in range(EXTENT))
        core = [(0, 0), (1, 1)] if two else [(0, 0)]
        assert not kernel(core + [(a[0], b[0])]) and no_double(a) and no_double(b)
        details = {}
        for phase in ('insertion', 'deletion'):
            aligned = data[phase]
            assert kernel(core + [(a[i], b[j]) for i, j in aligned])
            arrows = [(a[i], b[j]) for i, j in aligned if min(i, j) >= 8 and (a[i], b[j]) in core]
            assert len(arrows) >= 2 and len(set(arrows)) == len(core)
            details[phase] = arrows
        ambiguous_parity(a, b, core, groups)
        witnesses.append({'left': a, 'right': b, 'core': core, 'prediction_arrows': details})
    return {'enumeration': reports, 'phase_ambiguity_witnesses': witnesses}


def grade():
    started = time.perf_counter()
    seal = load(RESULTS / 'phase_seal.json')
    inputs = load(RESULTS / 'phase_input.json')
    assert seal['predictions'] == file_record(PHASE_PREDICTIONS)
    assert inputs['answers'] == file_record(PHASE_ANSWERS) and inputs['packets'] == file_record(PHASE_PACKETS)
    packets, truth, predicted = map(load, (PHASE_PACKETS, PHASE_ANSWERS, PHASE_PREDICTIONS))
    hist = {name: Counter(seq) for name, seq in read_bodies().items()}
    maximum = {name: max(h.values()) for name, h in hist.items()}
    counts = {arm: Counter() for arm in ARMS}
    result = []
    for key, answer in truth.items():
        arm = answer['arm']
        packet = packets[key]
        obs = predicted[key]
        assert digest(packet) == obs['packet_sha256']
        check_histograms(packet, hist)
        observations = {(id_, side): row for id_, side, row in obs['candidate_sites']}
        if arm == 'anchored_decoy':
            [id_] = [i for i, a, b in obs['catalogue'] if [a, b] == answer['site']]
            assert (id_, 'left') in observations
            state = 'false_declaration' if any(r['status'] == 'unique_type' for r in observations.values()) else 'silent'
        else:
            verify_truth(packet, answer)
            matches = [i for i, a, b in obs['catalogue'] if [a, b] == answer['site']]
            if not matches:
                state = 'core_not_selected'
            else:
                [id_] = matches
                observed = observations.get((id_, 'left'), {'status': 'not_eligible', 'types': []})
                state = observed['status']
                if state == 'unique_type':
                    state = 'correct' if observed['types'] == [arm] else 'wrong_type'
        counts[arm][state] += 1
        result.append({'id': key, 'outcome': state, 'catalogue_rows': len(obs['catalogue']),
                       'diagnostic_rows': len(observations), 'answer': answer})
    assert all(sum(x.values()) == 12 for x in counts.values())
    qualified = all(counts[arm]['correct'] >= 9 for arm in ARMS[:3]) and counts[ARMS[-1]]['false_declaration'] <= 1
    receipt = {'breakdown': counts, 'phase_neutral_synthetic_qualified': qualified,
               'full_body_max_label_multiplicities': maximum, 'bound': finite_bound(), 'cases': result,
               'wall_seconds': round(time.perf_counter() - started, 6)}
    save(RESULTS / 'phase_neutral.json', receipt)
    print({k: v for k, v in receipt.items() if k not in ('bound', 'cases')}, flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage', choices=('generate', 'score', 'grade'))
    {'generate': generate, 'score': score, 'grade': grade}[parser.parse_args().stage]()
