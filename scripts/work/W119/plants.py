#!/usr/bin/env python3
"""Generate and grade the frozen 48-packet edit-identification ladder."""

import argparse
import random
import time
from collections import Counter
from itertools import product

from boundary import (
    BODY_ORDER, EXTENT, GENERATED, RESULTS, Site, digest, entries_from_rows,
    file_record, load, open_brute, open_detector, read_bodies, save, score_packet,
    selector, simple_report,
)
from literal import check_histograms, independent_catalogue, kernel, literal_indices, verify_packet


ARMS = ('substitution', 'insertion', 'deletion', 'no_copy')
LAYOUT_SEED = 119031226
CASE_SEED = 119131226
ATTEMPTS = 1000
PACKETS = GENERATED / 'plant_packets.json'
ANSWERS = GENERATED / 'plant_answers.json'
PREDICTIONS = GENERATED / 'plant_predictions.json'
SYNTH_RECEIPT = RESULTS / 'plants.json'


def no_double(seq):
    return all(a != b for a, b in zip(seq, seq[1:]))


def layouts(rng):
    out = []
    for stratum, (names, starts, excess, jitter) in enumerate([
        (('E4', 'E5'), (56, 57), 3, range(-4, 5)),
        (('W4', 'E5'), (33, 32), 6, range(5)),
    ]):
        possible = [(starts[0] + a, starts[1] + b) for a, b in product(jitter, repeat=2)]
        for block, pair in enumerate(rng.sample(possible, 6)):
            out.append({'stratum': stratum, 'block': block, 'names': names, 'starts': pair, 'repeat_excess': excess})
    return out


def prefix_for(hist, rng):
    capacity = Counter({x: min(h[x] for h in hist.values()) for x in range(83)})
    labels = list(capacity.elements())
    assert len(labels) >= 12
    for _ in range(ATTEMPTS):
        rng.shuffle(labels)
        prefix = labels[:12]
        if no_double(prefix):
            return prefix
    raise RuntimeError('shared prefix no-double shuffle cap')


def story(arm, block):
    if arm == 'substitution':
        return 'substitution', block % 2
    add = block % 2 == 0
    extra_side = 1 if arm == 'insertion' else 0
    return ('insertion', extra_side) if add else ('deletion', 1 - extra_side)


def fragments(arm, layout, rng, reuse_probability):
    real_edit, damaged = story(arm, layout['block'])
    repeats = layout['repeat_excess']
    distinct = 33 - repeats
    core = list(range(distinct)) + list(range(repeats))
    rng.shuffle(core)
    if not no_double(core):
        return None
    # Draw without replacement from core labels whose planted multiplicity is one.
    available = list(range(repeats, distinct))
    rng.shuffle(available)
    defect = available.pop()
    guards = [label for label in available if label != core[-1]]
    guard = guards[0]
    available.remove(guard)
    outward = list(range(83, 100))  # placeholders, subsequently named in 0..82
    if real_edit != 'insertion':
        outward[0] = defect
    for k in range(1, 9):
        if rng.random() < reuse_probability:
            outward[k] = available.pop()
    for k in (10, 12, 14):
        outward[k] = available.pop()
    original = [outward.copy(), outward.copy()]
    if real_edit == 'substitution':
        original[damaged][0] = 100
    elif real_edit == 'insertion':
        original[damaged].insert(0, defect)
    else:
        del original[damaged][0]
    pieces = [list(reversed(tail[:EXTENT])) + core + [sentinel]
              for tail, sentinel in zip(original, (guard, 101))]
    if not all(no_double(piece) for piece in pieces):
        return None
    return pieces


def assign_names(labels, inventory, rng):
    needed = Counter(labels)
    remaining = inventory.copy()
    mapped = {}
    slots = sorted(needed, key=lambda x: -needed[x])
    for slot in slots:
        eligible = [name for name, count in remaining.items() if count >= needed[slot] and name not in mapped.values()]
        if not eligible:
            return None
        name = rng.choice(eligible)
        mapped[slot] = name
        remaining[name] -= needed[slot]
    return [mapped[slot] for slot in labels]


def fill_body(histogram, prefix, fragment, offset, rng):
    fixed = prefix + fragment
    leftover = histogram - Counter(fixed)
    assert len(fixed) + sum(leftover.values()) == sum(histogram.values())
    unlocked = list(leftover.elements())
    gap = offset - len(prefix) if fragment else len(unlocked)
    assert 0 <= gap <= len(unlocked)
    for attempt in range(1, ATTEMPTS + 1):
        rng.shuffle(unlocked)
        body = prefix + unlocked[:gap] + fragment + unlocked[gap:]
        if no_double(body):
            return body, attempt
    raise RuntimeError('residual no-double shuffle cap')


def make_packet(arm, layout, hist, rng, reuse_probability=1 / 3):
    shared = prefix_for(hist, rng)
    intervals = [(name, start, start + 33) for name, start in zip(layout['names'], layout['starts'])]
    piece_map = {}
    fragment_attempts = 0
    if arm != 'no_copy':
        inventories = [hist[name] - Counter(shared) for name in layout['names']]
        for fragment_attempts in range(1, ATTEMPTS + 1):
            latent = fragments(arm, layout, rng, reuse_probability)
            if latent is None:
                continue
            named = [assign_names(piece, inv, rng) for piece, inv in zip(latent, inventories)]
            if all(piece is not None for piece in named):
                piece_map.update((name, (lo - EXTENT, piece)) for (name, lo, _), piece in zip(intervals, named))
                break
        else:
            raise RuntimeError(f'fragment proposal cap {arm}, {layout}')
    packet = {}
    fills = []
    for name in BODY_ORDER:
        offset, piece = piece_map.get(name, (0, []))
        packet[name], draws = fill_body(hist[name], shared, piece, offset, rng)
        fills.append(draws)
    check_histograms(packet, hist)
    return packet, intervals, fragment_attempts, fills


def generate():
    start = time.perf_counter()
    hist = {name: Counter(seq) for name, seq in read_bodies().items()}
    layout_rng = random.Random(LAYOUT_SEED)
    cases = layouts(layout_rng)
    shuffled = list(product(range(len(ARMS)), range(len(cases))))
    layout_rng.shuffle(shuffled)
    packets = {}
    answers = {}
    for serial, (arm_i, layout_i) in enumerate(shuffled, 1):
        key = f'C{serial:02}'
        seed = CASE_SEED + 100 * arm_i + layout_i
        arm, layout = ARMS[arm_i], cases[layout_i]
        packet, intervals, attempts, fills = make_packet(arm, layout, hist, random.Random(seed))
        packets[key] = packet
        answers[key] = {'arm': arm, 'layout': layout, 'layout_index': layout_i, 'seed': seed,
                        'site': intervals, 'fragment_attempts': attempts, 'fill_attempts': fills,
                        'actual_event': story(arm, layout['block']) if arm != 'no_copy' else None}
    assert len(packets) == len({digest(packet) for packet in packets.values()}) == 48
    out = {'packets': save(PACKETS, packets, compact=True), 'answers': save(ANSWERS, answers, compact=True),
           'wall_seconds': round(time.perf_counter() - start, 6)}
    save(RESULTS / 'plant_inputs.json', out)
    print(out, flush=True)


def score():
    start = time.perf_counter()
    packets = load(PACKETS)
    sealed = {}
    brute = open_brute()
    with open_detector() as detector:
        for key, packet in packets.items():
            cut, rows = selector(detector, packet)
            independent_catalogue(brute, packet, cut, rows)
            entries = entries_from_rows(rows)
            scored = score_packet(packet, entries)
            checks = verify_packet(packet, entries, scored)
            sealed[key] = {'packet_sha256': digest(packet), 'cuts': cut, 'entries': entries,
                           'literal_checks': checks, 'dispositions': [[*id_side, value]
                                                                      for id_side, value in scored['status'].items()],
                           'scored': simple_report(scored), 'detail': scored['selected']}
    assert detector.returncode == 0
    out = {'predictions': save(PREDICTIONS, sealed, compact=True),
           'wall_seconds': round(time.perf_counter() - start, 6)}
    save(RESULTS / 'plant_seal.json', out)
    print(out, flush=True)


def verify_truth(packet, answer):
    intervals = [tuple(row) for row in answer['site']]
    site = Site('true', *intervals, 'left')
    assert site.in_body(packet, EXTENT)
    a, b = [list(packet[name][lo - EXTENT:lo][::-1]) for name, lo, _ in intervals]
    core = site.core(packet)
    assert len(core) == 33 and len(set(core)) == 33 - answer['layout']['repeat_excess']
    assert not kernel(core + [(a[0], b[0])])
    assert not kernel(core + [(packet[intervals[0][0]][intervals[0][2]],
                               packet[intervals[1][0]][intervals[1][2]])])
    true_pairs = literal_indices(answer['arm'], 0, EXTENT)
    assert kernel(core + [(a[i], b[j]) for i, j in true_pairs])
    assert sum((a[i], b[j]) in core for i, j in true_pairs if min(i, j) >= 8) >= 3


def grade():
    start = time.perf_counter()
    seal = load(RESULTS / 'plant_seal.json')
    inputs = load(RESULTS / 'plant_inputs.json')
    assert seal['predictions'] == file_record(PREDICTIONS)
    assert inputs['answers'] == file_record(ANSWERS) and inputs['packets'] == file_record(PACKETS)
    predictions = load(PREDICTIONS)
    answers = load(ANSWERS)
    packets = load(PACKETS)
    hist = {name: Counter(seq) for name, seq in read_bodies().items()}
    breakdown = {arm: Counter() for arm in ARMS}
    cases = []
    for key, prediction in predictions.items():
        answer = answers[key]
        arm = answer['arm']
        packet = packets[key]
        assert digest(packet) == prediction['packet_sha256']
        check_histograms(packet, hist)
        assert len({tuple(seq[:12]) for seq in packet.values()}) == 1
        detail = prediction['detail']
        dec = [row for row in detail if row['status'] == 'unique_type']
        if arm == 'no_copy':
            status = 'false_declaration' if dec else 'silent'
        else:
            verify_truth(packet, answer)
            matching = [id_ for id_, a, b in prediction['entries'] if [a, b] == answer['site']]
            if not matching:
                status = 'core_not_selected'
            else:
                assert len(matching) == 1
                id_ = matching[0]
                original_status = {(site, side): state for site, side, state in prediction['dispositions']}
                status = original_status[id_, 'left']
                if status == 'selected':
                    row = next(row for row in detail if row['id'] == id_ and row['side'] == 'left')
                    status = row['status']
                    if status == 'unique_type':
                        status = 'correct' if row['supported_types'] == [arm] else 'wrong_type'
        breakdown[arm][status] += 1
        cases.append({'id': key, 'outcome': status, 'answer': answer, 'cut': prediction['cuts'],
                      'catalogue_rows': len(prediction['entries']), 'literal_checks': prediction['literal_checks'],
                      'observed': prediction['scored']})
    assert all(sum(counts.values()) == 12 for counts in breakdown.values())
    qualified = (all(breakdown[arm]['correct'] >= 9 for arm in ARMS[:3]) and
                 breakdown['no_copy']['false_declaration'] <= 1)
    out = {'breakdown': breakdown, 'qualified': qualified, 'cases': cases,
           'wall_seconds': round(time.perf_counter() - start, 6)}
    save(SYNTH_RECEIPT, out)
    print({k: v for k, v in out.items() if k != 'cases'}, flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage', choices=('generate', 'score', 'grade'))
    stage = parser.parse_args().stage
    {'generate': generate, 'score': score, 'grade': grade}[stage]()
