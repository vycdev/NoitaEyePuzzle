"""Prepare, seal, and reveal W380 in separate processes."""

import argparse
from itertools import product
from pathlib import Path
import sys
import time

from method import (
    BULK, CASE_CPU, HERE, LENGTHS, NOTE, PACKETS, PRIOR, PROSE, RESULTS, RETOOL, ROOT, SEED, WIDTH,
    controls, draw, hidden_names, historical, load, native_tools, pack, pin,
    reserved, rng, samplers, sha, training_text, undertake, unpack, utc, ALPHABET, KALEVALA,
)
from check380 import verify
from rank import CONDITIONS, MENUS, ORDERS, decision, training
from replay import sign_test
from packets import dump


def manifest(stage):
    return BULK / f'{stage}.json'


def write_manifest(stage, **content):
    path = manifest(stage)
    dump(path, dict(utc=utc(), **content))
    return pin(path)


def save(packet, stage, value):
    path = BULK / f'{packet:02d}.{stage}.json.gz'
    pack(path, value)
    return pin(path)


def checked(expected):
    path = ROOT / expected['path']
    assert pin(path) == expected, path
    return unpack(path) if path.suffix == '.gz' else load(path)


def open_manifest(stage, digest):
    typed = pin(manifest(stage))
    assert typed['sha256'] == digest
    return checked(typed)


def freeze(native):
    note = BULK / 'protocol.md'
    note.write_bytes(NOTE.read_bytes())
    code = {Path(module.__file__).resolve() for module in list(sys.modules.values())
            if getattr(module, '__file__', None)}
    scripts = {p for p in code if p.is_relative_to(ROOT / 'scripts')}
    scripts.update(ROOT / p for p in RETOOL)
    paths = scripts | {PROSE, KALEVALA, ROOT / 'data/raw/manifest.json',
                       ROOT / 'data/reference_texts/kalevala_manifest.json', *PRIOR}
    return write_manifest('freeze', protocol=pin(note), files=[pin(path) for path in sorted(paths)],
                          tools=native, seed=SEED, lengths=LENGTHS, packets=PACKETS, case_cpu=CASE_CPU,
                          width=WIDTH, python=sys.version, previous_prose_intervals=len(reserved()))


def prepare():
    started = time.monotonic()
    native = native_tools()
    protocol = freeze(native)
    names = hidden_names(training_text(), ALPHABET)
    assert ''.join(ALPHABET[n] for n in names) == 'AEIN '
    encoder = historical()
    body_sampler, donor_sampler = samplers()
    executive = ROOT / native['absolute']['path']
    inputs, answers, records = {}, {}, []
    for packet in range(1, PACKETS + 1):
        row = dict(packet=packet)

        def work(deadline):
            record, values = draw(encoder, body_sampler, names, packet, deadline, executive)
            row.update(record)
            if values is None:
                return None
            answer, item = values
            if row['status'] == 'ready':
                vectors = list(map(bytes.fromhex, item['vectors']))
                hidden = [s for s in item['sites'] if item['mapping'][s] < 0]
                places, nulls = controls(vectors, item['starts'], item['mapping'], hidden, names, donor_sampler, packet)
                row['control_positions'] = places
                if nulls is None:
                    row['status'] = 'control-source-cap'
                else:
                    item.update(nulls)
                    row['unrelated_unique_texts'] = [len(set(rows.values())) for rows in item['unrelated']]
            return answer, item

        result = undertake(row, 'prepare', work)
        if result is not None:
            answer, disclosure = result
            answers[packet] = save(packet, 'evaluator', answer)
            inputs[packet] = save(packet, 'input', disclosure)
        records.append(row)
        print('prepare', packet, row['status'], round(row['cpu']['prepare'], 3), flush=True)
    evaluator_pin = write_manifest('evaluator', answers=answers, rows=records)
    stage = write_manifest('disclosures', freeze=protocol, inputs=inputs,
                           evaluator_commitment=evaluator_pin['sha256'],
                           schedule=[dict(packet=r['packet'], cpu=r['cpu'], status=r['status']) for r in records],
                           wall_seconds=time.monotonic() - started)
    print('disclosures', stage['sha256'], flush=True)


def score(digest):
    start = time.monotonic()
    prepared = open_manifest('disclosures', digest)
    model, projector = training(training_text())
    forecasts, schedule = {}, prepared['schedule']
    for row in schedule:
        packet = str(row['packet'])
        if row['status'] != 'ready':
            continue
        item = checked(prepared['inputs'][packet])
        report = undertake(row, 'score', lambda _: decision(item, model, projector))
        if report is not None:
            forecasts[packet] = save(row['packet'], 'score', report)
        print('score', packet, row['status'], round(row['cpu']['score'], 3), flush=True)
    stage = write_manifest('sealed', disclosures=pin(manifest('disclosures')), schedule=schedule,
                           forecasts=forecasts, wall_seconds=time.monotonic() - start)
    print('sealed', stage['sha256'], flush=True)


def summary(rows):
    totals = {}
    for tag, order, menu in product(CONDITIONS, ORDERS, MENUS):
        views = [r['replay']['grade'][tag][order][menu] for r in rows if 'grade' in r.get('replay', {})]
        fields = ['exact', 'truth_in_tie', 'vector', 'naming', 'correct', 'called', 'cells']
        totals.setdefault(tag, {}).setdefault(order, {})[menu] = {field: sum(v[field] for v in views) for field in fields}
    gains = [r['replay']['grade']['main']['full']['intact']['exact']
             - r['replay']['grade']['main']['full']['representative']['exact']
             if 'grade' in r.get('replay', {}) else 0 for r in rows]
    retained = sum(r.get('replay', {}).get('retained_truth_group', False) for r in rows)
    unresolved = sum(r['status'].endswith('cpu-cap') or r['status'] in ('source-cap', 'control-source-cap') for r in rows)
    both_nulls = [totals[tag]['full']['intact']['exact'] for tag in ('unrelated', 'shuffled')]
    pass_cut = retained >= 12 and sum(gains) >= 3 and both_nulls == [0, 0]
    verdict = 'TOOL' if pass_cut and not unresolved else 'NOTHING'
    if unresolved and max(both_nulls) == 0 and retained + unresolved >= 12 and sum(gains) + unresolved >= 3:
        verdict = 'UNCLEAR'
    return dict(verdict=verdict, retained_truth_groups=retained, gains=sum(gains),
                positive=gains.count(1), negative=gains.count(-1), sign_tail=sign_test(gains),
                unresolved=unresolved, totals=totals, scheduled=len(rows), scored=sum('grade' in r.get('replay', {}) for r in rows))


def reveal(digest):
    start = time.monotonic()
    sealed = open_manifest('sealed', digest)
    prepared = checked(sealed['disclosures'])
    frozen = checked(prepared['freeze'])
    assert all(pin(ROOT / item['path']) == item for item in frozen['files'])
    assert pin(ROOT / frozen['protocol']['path']) == frozen['protocol']
    executable = ROOT / frozen['tools']['rotated']['path']
    assert pin(executable) == frozen['tools']['rotated']
    evaluator = open_manifest('evaluator', prepared['evaluator_commitment'])
    body_sampler, donor_sampler = samplers(independent=True)
    text = training_text(independent=True)
    assert text == training_text()
    names = hidden_names(text, ALPHABET)
    model, projector, basis = training(text, independent=True)
    encoder = historical()
    rows = evaluator['rows']
    for row, schedule in zip(rows, sealed['schedule']):
        assert row['packet'] == schedule['packet']
        row.update(cpu=schedule['cpu'], status=schedule['status'])
        packet = str(row['packet'])
        answer = checked(evaluator['answers'][packet]) if packet in evaluator['answers'] else None
        item = checked(prepared['inputs'][packet]) if packet in prepared['inputs'] else None
        report = checked(sealed['forecasts'][packet]) if packet in sealed['forecasts'] else None

        def work(deadline):
            stage = verify(row, item, answer, report, names, donor_sampler, body_sampler, encoder,
                           executable, model, projector, deadline)
            row['replay'] = stage

        if row['status'] == 'prepare-cpu-cap':
            body_sampler.draw(LENGTHS, rng('windows', 'prose', row['packet']))
            continue
        undertake(row, 'replay', work)
        if row['status'] == 'replay-cpu-cap':
            row.pop('replay', None)
        if 'control_positions' in row:
            row['control_positions_sha256'] = sha(repr(row.pop('control_positions')).encode())
        print('replay', packet, row['status'], round(sum(row['cpu'].values()), 3), flush=True)
    result = summary(rows)
    dump(RESULTS / 'primary.json', dict(utc=utc(), summary=result, rows=rows, basis=basis, freeze=pin(manifest('freeze')),
                                      disclosure=pin(manifest('disclosures')), answer=pin(manifest('evaluator')),
                                      sealed=pin(manifest('sealed')), stages=dict(prepare=prepared['wall_seconds'],
                                                                                 score=sealed['wall_seconds'],
                                                                                 replay=time.monotonic() - start)))
    print('result', {k: v for k, v in result.items() if k != 'totals'}, flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage', choices=['prepare', 'score', 'reveal'])
    parser.add_argument('digest', nargs='?')
    args = parser.parse_args()
    if args.stage == 'prepare':
        prepare()
    else:
        if not args.digest:
            parser.error('the previous seal digest is required')
        {'score': score, 'reveal': reveal}[args.stage](args.digest)
