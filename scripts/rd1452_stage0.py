"""Verify the copied 1393 build and reproduce the opened English certificate."""
import random
from pathlib import Path

from fg1412_common import runtime_packet
from fg1412_sources import audit_null
from lb1394_common import evaluate_witness, parse_packet, rows, select_r2
from rd1452_common import (
    ASSETS, HISTORY, OUT, ROOT, WORK, checkpoint, child, copy_pin, load, pin,
    setup, verify_pin,
)

LANE1 = ROOT.parent / 'NoitaEyePuzzle/generated/nc1393'
LANE2 = ROOT.parent / 'NoitaEyePuzzle-lane2/generated/bp1400'
BUILD = ROOT / 'results/nodecost2_1393_20261117/BUILD_fast.json'
GUARDS = ROOT / 'results/guard38_1404_20261118/GUARD_THRESHOLDS.json'
C1_CODE = ('scripts/lb1394_common.py', 'scripts/mc1383_run.py', 'scripts/cr1413_run.py')


def layout(n, a, stride):
    return tuple(x*stride % n for x in range(a))


def spaced_strides(n, a):
    return [s for s in range(1, n) if n - 1 not in layout(n, a, s)]


def pull(text, q, move, readers, advance=1):
    deck = list(q)
    emitted = []
    for x in text:
        emitted.append(deck[readers[x]])
        deck = [deck[(site + advance) % len(deck)] for site in move[x]]
    return emitted


def transform(q, move, readers, offset, stride):
    n = len(q)
    sites = [(offset+stride*u) % n for u in range(n)]
    inverse = {r: u for u, r in enumerate(sites)}
    return ([q[r] for r in sites], [[inverse[row[r]] for r in sites] for row in move],
            [inverse[r] for r in readers])


def symmetry_checks():
    n = 7
    q, x = list(range(n)), [0, 1, 0, 1, 1, 0, 1, 0]
    random.Random(1452).shuffle(q)
    cycle = [1, 2, 0, 3, 4, 5, 6]
    moves = [list(range(n)), cycle, cycle.copy(), [0, 2, 3, 1, 4, 5, 6]]
    checks = 0
    for stride in range(1, n):
        for offset in range(n):
            readers = [(offset+stride*r) % n for r in range(4)]
            # Test the full law including no-double equivalence, even on illegal rows.
            nq, nt, nr = transform(q, moves, readers, offset, stride)
            assert pull(x, q, moves, readers, stride) == pull(x, nq, nt, nr)
            for old, new in zip(moves, nt, strict=True):
                assert [[(old[r]+stride) % n == s for s in readers] for r in readers] == [
                    [(new[r]+1) % n == s for s in nr] for r in nr]
            assert pull(x, nq, nt, nr) == pull(x, nq, [*nt[:2], nt[3], nt[2]], [*nr[:2], nr[3], nr[2]])
            checks += 1
    return dict(seven_card_affine_checks=checks, absent_labels_permuted=[2, 3],
                offsets_after_rotation=1, nonzero_strides_before_identity_rule=28,
                allowed_29_strides=spaced_strides(29, 27),
                reader_equivalence='Coordinate scale normalizes advance; fixed +1 preserves the residual stride.')


def prepare():
    setup()
    checkpoint('STAGE0_START')
    freeze = load(HISTORY / 'RUN_FREEZE.json')
    seal = load(HISTORY / 'SEALED_INPUTS.json')
    assert load(HISTORY / 'JOB_GRADE.json')['status'] == 'PASS'
    assert freeze['seconds_per_case'] == 14400 and freeze['beam_width'] == 20000
    for spec in [seal['run_freeze'], seal['generation'], freeze['stage0'], *freeze['code']]:
        verify_pin(spec)
    build = load(BUILD)
    origin = [copy_pin(LANE1 / 'fast', WORK / 'fast', build['binary']),
              copy_pin(LANE1 / 'fast.cpp', WORK / 'fast.cpp', build['source'])]
    evaluation = next(x for x in load(ROOT / 'results/nodecost2_1393_20261117/STAGE0.json')
                      ['verified_pins'] if x['path'] == 'scripts/mc1383_eval.h')
    for spec in [evaluation, *build['headers']]:
        origin.append(copy_pin(ROOT / spec['path'], WORK / Path(spec['path']).name, spec))
    assets = []
    for spec in freeze['assets']:
        name = Path(spec['path']).name
        source = WORK / 'fast' if name == 'refill' else LANE2 / name
        assets.append(copy_pin(source, ASSETS / name, spec))
        verify_pin(spec)
    readers = tuple(load(HISTORY / 'GENERATION_FREEZE.json')['framing']['readers'])
    assert readers == tuple(x*29//27 for x in range(27))
    inventory = []
    for item in seal['rows']:
        case = item['case']
        source = item['input']
        target = WORK / 'packets' / f'{case}.txt'
        record = dict(case=case, packet=copy_pin(ROOT / source['path'], target, source))
        if 'answer' in item:
            source = item['answer']
            target_answer = WORK / 'answers' / f'{case}.json'
            record['answer'] = copy_pin(ROOT / source['path'], target_answer, source)
            assert len(evaluate_witness(load(target_answer), parse_packet(target))) == 1027
            record.update(readers=readers, evenly_spaced=any(
                tuple((r-readers[0]) % 29 for r in readers) == layout(29, 27, s)
                for s in range(1, 29)))
        inventory.append(record)
    audit_null(parse_packet(WORK / 'packets/en0.txt'), parse_packet(WORK / 'packets/null_en0.txt'),
               load(HISTORY / 'GENERATION_FREEZE.json')['null_seed'])
    write_ready = checkpoint('STAGE0_PINS', origin=origin, assets=assets, cases=inventory,
                             historical=[pin(HISTORY / (name+'.json')) for name in
                                         ('RUN_FREEZE', 'GENERATION_FREEZE', 'SEALED_INPUTS', 'JOB_GRADE')],
                             selection=[pin(ROOT / path) for path in C1_CODE]+[pin(GUARDS)],
                             symmetries=symmetry_checks())
    return write_ready


def replay():
    directory = WORK / 'stage0'
    runtime = directory / 'en0.txt'
    source = WORK / 'packets/en0.txt'
    native = directory / 'native.json'
    runtime_packet(source, runtime, 600, 'en', ASSETS, enum_limit=1)
    receipt = child([WORK / 'fast', runtime, native], directory, 620)
    assert receipt['returncode'] == 0 and receipt['watchdog'] is None
    historical = load(HISTORY / 'JOB_SEALED_OUTPUTS.json')['case_seals'][0]
    assert historical['case'] == 'en0'
    evaluation = load(ROOT / verify_pin(historical['file'])['path'])['evaluations'][0]
    meta, = rows(directory / 'native.json.certificates.jsonl')
    witness, = rows(directory / 'native.json.texts.jsonl')
    assert witness['witness'] == load(ROOT / verify_pin(evaluation['witness'])['path'])
    assert select_r2([(meta, evaluate_witness(witness['witness'], parse_packet(source)))]) == meta
    for field in ('text_sha256', 'S', 'old4'):
        assert meta[field] == evaluation['selected'][field]
    checkpoint('STAGE0', status='PASS', certificate=meta, correct=1027, exact_messages=9,
               child=receipt, outputs=[pin(path) for path in (runtime, native,
                   directory/'native.json.texts.jsonl', directory/'native.json.certificates.jsonl')])


if __name__ == '__main__':
    try:
        prepare()
        replay()
    except Exception as exc:
        checkpoint('STAGE0', status='FAIL', error=repr(exc))
        raise
