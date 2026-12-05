"""Fresh fixed comparison of exactly ten and up-to-ten fingerprint groups."""

import argparse
from collections import defaultdict
from itertools import product
from pathlib import Path
import sys
import time

from method import (
    ALPHABET, FRAME, GENRE, LENGTHS, RESULTS, ROOT, SIZE, WIDTH, catalogue, check, controls,
    draw, hidden_names, historical, load, physical, pin, rng, second_crop, selection, sha,
    training_text, undertake,
)
from check380 import independently_framed, named_replay
from coverage import block_fingerprint
from design import fingerprint, plant
from packets import dump
from rank import CONDITIONS, MENUS, audit_decision, decision, grading, training

sys.path.insert(0, str(ROOT / 'scripts/work'))
from W380.run import checked, manifest, open_manifest, save, write_manifest
from W380.diagnose import freeze
from W380.oracle import source_sampler
from W380.dose import sampler_for_dose, extend_nulls

FIRST = 49
AFTER = 73


def sources(independent=False):
    p = load(RESULTS / 'primary.json')
    f = load(RESULTS / 'oracle_fresh.json')
    return source_sampler(dict(rows=p['rows'] + f['rows']), independent)


def prior_donors(independent=False):
    sampler = sampler_for_dose(independent)
    seal = load(manifest('dose_sealed'))
    dossiers = load(manifest('disclosures'))['inputs']
    for key, path in sorted(seal['forecasts'].items(), key=lambda row: int(row[0])):
        saved = checked(path)
        original = checked(dossiers[key])
        value, positions = extend_nulls(original, saved['starts'], int(key), sampler)
        assert value == saved['item'] and positions == saved['positions']
    return sampler


def decoded_groups(item):
    groups = defaultdict(list)
    vectors = list(map(bytes.fromhex, item['vectors']))
    start = item['starts'][0]
    for vector in vectors:
        groups[fingerprint(vector[start:start + WIDTH])].append(vector)
    order = [fingerprint(vectors[v][start:start + WIDTH]) for v in item['representatives']]
    assert len(set(order)) == len(groups)
    return dict(start=start, groups=[tuple(groups[p]) for p in order]), vectors


def prepare():
    start = time.monotonic()
    frozen = freeze('adaptive', primary=RESULTS / 'primary.json', prior=RESULTS / 'oracle_fresh.json',
                    dose=manifest('dose_sealed'), program=Path(__file__))
    tools = load(manifest('freeze'))['tools']
    native = ROOT / tools['absolute']['path']
    assert pin(native) == tools['absolute']
    sampler, donor = sources(), prior_donors()
    names = hidden_names(training_text(), ALPHABET)
    encoder = historical()
    inputs, answers, rows = {}, {}, []
    for number in range(FIRST, AFTER):
        row = dict(packet=number)
        rows.append(row)

        def work(deadline):
            record, pair = draw(encoder, sampler, names, number, deadline, native)
            row.update(record)
            if pair is None:
                return None
            answer, item = pair
            hidden = [p for p in item['sites'] if item['mapping'][p] < 0]
            groups, vectors = decoded_groups(item)
            if len(vectors) == 1:
                row['status'] = 'trivial-vector'
                return item, answer
            if len(groups['groups']) < SIZE:
                row['second'] = second_crop(groups, frozenset(hidden), deadline)
                if row['second'] is None:
                    row['status'] = 'no-matched-crop'
                    return item, answer
                item['starts'].append(row['second']['start'])
                row['status'] = 'ready'
            if row['status'] == 'ready':
                places, nulls = controls(vectors, item['starts'], item['mapping'], hidden, names, donor, number)
                row['control_positions'] = places
                if nulls is None:
                    row['status'] = 'control-source-cap'
                else:
                    item.update(nulls)
            return item, answer

        out = undertake(row, 'prepare', work)
        if out is not None:
            item, answer = out
            inputs[number] = save(number, 'adaptive-input', item)
            answers[number] = save(number, 'adaptive-answer', answer)
        print('adaptive prepare', number, row['status'], round(row['cpu']['prepare'], 3), flush=True)
    evaluator = write_manifest('adaptive_evaluator', answers=answers, rows=rows)
    docket = write_manifest('adaptive_inputs', freeze=frozen, inputs=inputs, evaluator_commitment=evaluator['sha256'],
                            schedule=[dict(packet=r['packet'], status=r['status'], cpu=r['cpu']) for r in rows],
                            wall_seconds=time.monotonic()-start)
    print(docket['sha256'], flush=True)


def calculate(digest):
    start = time.monotonic()
    source = open_manifest('adaptive_inputs', digest)
    rows = source['schedule']
    model, matrix = training(training_text())
    results = {}
    for row in rows:
        if row['status'] != 'ready':
            continue
        n = row['packet']
        item = checked(source['inputs'][str(n)])
        report = undertake(row, 'score', lambda _: decision(item, model, matrix))
        if report is not None:
            results[n] = save(n, 'adaptive-score', report)
        print('adaptive score', n, row['status'], round(row['cpu']['score'], 3), flush=True)
    seal = write_manifest('adaptive_sealed', inputs=pin(manifest('adaptive_inputs')), forecasts=results,
                          rows=rows, wall_seconds=time.monotonic()-start)
    print(seal['sha256'], flush=True)


def replay(digest):
    start = time.monotonic()
    seal = open_manifest('adaptive_sealed', digest)
    prepared = checked(seal['inputs'])
    frozen = checked(prepared['freeze'])
    assert frozen['program'] == pin(Path(__file__))
    evaluator = open_manifest('adaptive_evaluator', prepared['evaluator_commitment'])
    names = hidden_names(training_text(independent=True), ALPHABET)
    encoder = historical()
    sampler, donors = sources(True), prior_donors(True)
    model, basis, _ = training(training_text(independent=True), independent=True)
    tools = load(manifest('freeze'))['tools']
    native = ROOT / tools['rotated']['path']
    assert pin(native) == tools['rotated']
    rows = evaluator['rows']
    for row, scored in zip(rows, seal['rows']):
        number = row['packet']
        assert number == scored['packet']
        row.update(cpu=scored['cpu'], status=scored['status'])
        key = str(number)
        expect = evaluator['answers'].get(key)
        positions, text = sampler.draw(LENGTHS, rng('windows', GENRE, number))
        assert row['positions'] == positions
        if text is None:
            assert row['status'] == 'source-cap'
            continue
        if expect is None:
            _, _, _, cipher, _ = plant(encoder, text, names, GENRE, number)
            assert independently_framed(cipher) == row['framing']
            assert row['status'] == 'frame-reject'
            continue
        item = checked(prepared['inputs'][key])
        answer = checked(expect)

        def work(deadline):
            absolute, ring, cipher, truth = answer['key'], answer['ring'], answer['cipher'], bytes.fromhex(answer['truth'])
            hidden = [p for p in item['sites'] if item['mapping'][p] < 0]
            assert ''.join(ALPHABET[ring['lambda_'][p]] for p in truth) == ''.join(text)
            assert independently_framed(cipher) == row['framing'] == dict(missing=[], doubles=[])
            a, witnesses = catalogue(native, absolute, ring, cipher, truth, hidden, names, encoder, deadline,
                                     independent=True)
            for field in ('tried', 'covered', 'matched', 'distinct', 'truth_collision', 'crops'):
                assert a[field] == row['catalogue'][field]
            assert sha(b''.join(sorted(witnesses))) == row['catalogue_digest']
            first = selection(witnesses, hidden, number, deadline, independent=True)
            assert first['anchor'].hex() == answer['anchor']
            assert -first['rank'][0] == row['first']['available_groups']
            assert first['start'] == item['starts'][0]
            decoded, vectors = decoded_groups(item)
            assert decoded['groups'] == first['groups']
            assert [vectors[i] for i in item['representatives']] == first['representatives']
            assert [len(g) for g in decoded['groups']] == row['first']['group_sizes']
            number_groups = len(decoded['groups'])
            if len(vectors) > 1:
                found = second_crop(first, frozenset(hidden), deadline, independent=True)
                if found is not None:
                    found['profiles'] = list(map(list, found['profiles']))
                assert found == row['second']
            glyphs = [[FRAME, *body] for body in cipher]
            for i, v in enumerate(vectors):
                if i % 16 == 0:
                    check(deadline)
                witness = answer['retained_witnesses'][i]
                assert physical(absolute, ring, v, witness) == glyphs
                if witness != (None if witnesses[v] is None else list(witnesses[v])):
                    assert physical(absolute, ring, v, witnesses[v]) == glyphs
            has_truth = truth in vectors
            out = dict(groups=number_groups, vectors=len(vectors), retained_strict=number_groups == SIZE and has_truth,
                       retained_adaptive=len(vectors) > 1 and has_truth, anchor_exact=first['anchor'] == truth)
            if 'control_positions' in row:
                places, data = controls(vectors, item['starts'], item['mapping'], hidden, names, donors, number)
                assert row['control_positions'] == places
                if data is not None:
                    assert all(item[label] == value for label, value in data.items())
            if key in seal['forecasts']:
                report = checked(seal['forecasts'][key])
                out.update(audit_decision(item, report, model, basis))
                out['grade'] = grading(item, answer, report)
                out['selected_replays'] = named_replay(item, answer, report, vectors, deadline)
            return out

        out = undertake(row, 'replay', work)
        if out is not None:
            row['adaptive'] = out
        if 'control_positions' in row:
            row['control_positions_sha256'] = sha(repr(row.pop('control_positions')).encode())
        print('adaptive replay', number, row['status'], round(sum(row['cpu'].values()), 3), flush=True)
    dump(RESULTS / 'adaptive.json', dict(rows=rows, seal=pin(manifest('adaptive_sealed')),
                                      wall_seconds=time.monotonic()-start,
                                      score_wall_seconds=seal['wall_seconds'], prepare_wall_seconds=prepared['wall_seconds']))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage', choices=['prepare', 'score', 'replay'])
    parser.add_argument('digest', nargs='?')
    args = parser.parse_args()
    if args.stage == 'prepare':
        prepare()
    elif args.digest:
        {'score': calculate, 'replay': replay}[args.stage](args.digest)
    else:
        parser.error('the previous seal digest is required')
