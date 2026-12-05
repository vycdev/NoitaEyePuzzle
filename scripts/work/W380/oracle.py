"""Fresh all-placement structural bound for any two 32-cell donors."""

import argparse
from bisect import bisect_left
from collections import Counter
from itertools import chain
from pathlib import Path
import sys
import time

from method import (
    ALPHABET, BULK, FRAME, GENRE, LENGTHS, NOTE, RESULTS, ROOT, WIDTH, WINDOWS, BookDraws,
    catalogue, check, cpu, framing, hidden_names, historical, load, physical, pin, prose_splits,
    reserved, rng, sha, training_text, undertake,
)
from check380 import independently_framed
from design import plant
from packets import dump

sys.path.insert(0, str(ROOT / 'scripts/work'))
from W380.run import checked, manifest, save, write_manifest
from W380.dose import bit_indices, popcount

FIRST = 17
AFTER = 49
POSITIONS = tuple(start for _, _, start in WINDOWS)


def targets_in_crops(vectors, truth, starts, deadline, independent=False):
    if independent:
        width = len(truth)
        by_position = [0] * width
        for i, start in enumerate(starts):
            for position in range(start, start + WIDTH):
                by_position[position] |= 1 << i
        hit = [0] * len(starts)
        for k, vector in enumerate(vectors):
            if k % 16 == 0:
                check(deadline)
            windows = 0
            for at, (a, b) in enumerate(zip(vector, truth)):
                if a != b:
                    windows |= by_position[at]
            for i in bit_indices(windows):
                hit[i] |= (1 << k)
        return hit
    hit = []
    for i, start in enumerate(starts):
        if i % 16 == 0:
            check(deadline)
        end = start + WIDTH
        donor = truth[start:end]
        hit.append(sum(1 << k for k, vector in enumerate(vectors) if vector[start:end] != donor))
    return hit


def pair_oracle(starts, targets, n, deadline, independent=False):
    if independent:
        entire = (1 << n) - 1
        equal = [entire ^ pattern for pattern in targets]
        masks = equal
    else:
        masks = targets
    table = {}
    histogram = Counter()
    best = None
    if independent:
        remaining = 0
        for j, b in enumerate(starts):
            if j % 32 == 0:
                check(deadline)
            while remaining < j and starts[remaining] + WIDTH <= b:
                remaining += 1
            for i in range(remaining):
                intersection = masks[i] & masks[j]
                if intersection not in table:
                    table[intersection] = popcount(intersection)
                hits = table[intersection]
                histogram[hits] += 1
                row = hits, starts[i], b
                if best is None or row < best:
                    best = row
    else:
        for i, a in enumerate(starts):
            if i % 32 == 0:
                check(deadline)
            for j in range(bisect_left(starts, a + WIDTH, lo=i + 1), len(starts)):
                distinguished = masks[i] | masks[j]
                if distinguished not in table:
                    table[distinguished] = n - popcount(distinguished)
                hits = table[distinguished]
                histogram[hits] += 1
                pair = hits, a, starts[j]
                if best is None or pair < best:
                    best = pair
    return best, histogram


def verify_geometry(vectors, truth, deadline, starts=POSITIONS):
    domain = len(vectors)
    assert truth in vectors and vectors == sorted(set(vectors))
    first = targets_in_crops(vectors, truth, starts, deadline)
    second = targets_in_crops(vectors, truth, starts, deadline, independent=True)
    assert first == second
    result, counts = pair_oracle(starts, first, domain, deadline)
    assert (result, counts) == pair_oracle(starts, second, domain, deadline, independent=True)
    least, a, b = result
    actual = [v for v in vectors if v[a:a + WIDTH] == truth[a:a + WIDTH] and v[b:b + WIDTH] == truth[b:b + WIDTH]]
    assert len(actual) == least
    exposed = [p for p in range(len(truth)) if any(s <= p < s + WIDTH for s in starts)]
    singleton_positions = set()
    for v in vectors:
        changes = [p for p, (x, y) in enumerate(zip(v, truth)) if x != y]
        if len(changes) == 1:
            singleton_positions.update(changes)
    packing = []
    for position in sorted(singleton_positions):
        if not packing or position >= packing[-1] + WIDTH:
            packing.append(position)
    return dict(alias_minimum=least, optimum=[a, b], placements=sum(counts.values()), pair_singletons=counts[1],
                best_pair_count=counts[least], single_crop_minimum=domain - max(map(popcount, first)),
                distinct_alias_counts=len(counts), impossible_singleton_edits=sorted(singleton_positions - set(exposed)),
                packed_singleton_edits=packing, singleton_edits=len(singleton_positions)), actual


def verify_examples(vectors, answer, witnesses):
    truth = bytes.fromhex(answer['truth'])
    check_vectors = [truth, *(v for v in vectors if v != truth)][:3]
    cipher = [[FRAME, *body] for body in answer['cipher']]
    for v in check_vectors:
        assert physical(answer['key'], answer['ring'], v, witnesses[v]) == cipher
    return [dict(vector_sha256=sha(v), witness=witnesses[v]) for v in check_vectors]


def controls():
    base = b'\x00' * 128
    starts = list(range(97))

    def variants(cells):
        out = {base}
        for at in cells:
            value = bytearray(base)
            value[at] = 1
            out.add(bytes(value))
        return sorted(out)

    expected = [([12, 14], 1, 1), ([12, 68], 2, 1), ([12, 54, 100], 3, 2)]
    for cells, lower, residual in expected:
        result, _ = verify_geometry(variants(cells), base, cpu() + 10, starts)
        assert result['alias_minimum'] == residual and len(result['packed_singleton_edits']) == lower
    return len(expected)


def source_sampler(primary, independent):
    pieces = prose_splits(independent)['cal']
    intervals = set(chain(reserved(), (tuple(p) for row in primary['rows'] for p in row['positions'])))
    eligible = {chapter: (start, start + len(txt)) for chapter, start, txt in pieces}
    restrict = []
    for chapter, at, n in sorted(intervals):
        if chapter in eligible:
            start, end = eligible[chapter]
            lo, hi = max(at, start), min(at + n, end)
            if lo < hi:
                restrict.append((chapter, lo, hi - lo))
    return BookDraws([(s, start, ' ' * start + text) for s, start, text in pieces], restrict, GENRE,
                     independent=independent)


def fresh_stage():
    start = time.monotonic()
    source = RESULTS / 'primary.json'
    primary = load(source)
    earlier = load(manifest('freeze'))
    assert all(pin(ROOT / entry['path']) == entry for entry in earlier['files'])
    native = earlier['tools']
    assert all(pin(ROOT / native[tag]['path']) == native[tag] for tag in ('absolute', 'rotated'))
    proof = BULK / 'oracle_protocol.md'
    proof.write_bytes(NOTE.read_bytes())
    frozen = write_manifest('oracle_freeze', source=pin(Path(__file__)), protocol=pin(proof),
                            previous=pin(source), prior_freeze=pin(manifest('freeze')), ids=[FIRST, AFTER - 1],
                            tiny_controls=controls())
    left, right = (source_sampler(primary, independent) for independent in (False, True))
    encoder = historical()
    names = hidden_names(training_text(), ALPHABET)
    rows = []
    for packet in range(FIRST, AFTER):
        row = dict(packet=packet, status='pending')
        rows.append(row)

        def work(deadline):
            positions, body = left.draw(LENGTHS, rng('windows', GENRE, packet))
            assert (positions, body) == right.draw(LENGTHS, rng('windows', GENRE, packet))
            row['positions'] = positions
            if body is None:
                row['status'] = 'source-cap'
                return
            key, ring, truth, cipher, hidden = plant(encoder, body, names, GENRE, packet)
            frame = framing(cipher)
            assert frame == independently_framed(cipher)
            row['framing'] = frame
            assert physical(key, ring, truth, None) == [[FRAME, *block] for block in cipher]
            if any(frame.values()):
                row['status'] = 'frame-reject'
                return
            a, main = catalogue(ROOT / native['absolute']['path'], key, ring, cipher, truth, hidden, names, encoder, deadline)
            b, replay = catalogue(ROOT / native['rotated']['path'], key, ring, cipher, truth, hidden, names, encoder,
                                  deadline, independent=True)
            assert main.keys() == replay.keys()
            assert all(a[field] == b[field] for field in ('tried', 'covered', 'distinct', 'matched', 'crops', 'truth_collision'))
            ordered = sorted(main)
            metric, residual = verify_geometry(ordered, truth, deadline)
            answer = dict(truth=truth.hex(), key=key, ring=ring, cipher=cipher)
            row.update(status='verified', catalogue=a, catalogue_sha256=sha(b''.join(ordered)),
                       geometry=metric, examples=verify_examples(residual, answer, main),
                       independent_examples=verify_examples(residual, answer, replay))

        undertake(row, 'oracle', work)
        print('fresh structural oracle', packet, row['status'], round(row['cpu']['oracle'], 3), flush=True)
    dump(RESULTS / 'oracle_fresh.json', dict(rows=rows, freeze=frozen, wall_seconds=time.monotonic() - start))


def original_stage():
    start = time.monotonic()
    original = load(RESULTS / 'primary.json')
    known = load(RESULTS / 'dose.json')['rows']
    structures = load(manifest('disclosures'))
    evaluator = checked(dict(pin(manifest('evaluator')), sha256=structures['evaluator_commitment']))
    previous = {r['packet']: r for r in known}
    records = []
    for entry in original['rows']:
        if 'grade' not in entry.get('replay', {}):
            continue
        n = entry['packet']
        row = dict(packet=n, status='pending', cpu=previous[n]['cpu'])
        records.append(row)
        answer = checked(evaluator['answers'][str(n)])
        item = checked(structures['inputs'][str(n)])

        def work(deadline):
            truth = bytes.fromhex(answer['truth'])
            vectors = list(map(bytes.fromhex, item['vectors']))
            if truth not in vectors:
                row['status'] = 'no-truth'
                return
            metric, residual = verify_geometry(vectors, truth, deadline)
            witnesses = dict(zip(vectors, answer['retained_witnesses']))
            row.update(status='verified', geometry=metric, examples=verify_examples(residual, answer, witnesses))

        undertake(row, 'oracle', work)
        print('original structural oracle', n, row['status'], round(sum(row['cpu'].values()), 3), flush=True)
    dump(RESULTS / 'oracle_original.json', dict(rows=records, freeze=pin(manifest('oracle_freeze')),
                                              wall_seconds=time.monotonic() - start))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage', choices=['fresh', 'original'])
    args = parser.parse_args()
    {'fresh': fresh_stage, 'original': original_stage}[args.stage]()
