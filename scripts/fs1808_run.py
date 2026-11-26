"""Run the synthetic 840-letter reader checkpoints for step 1808."""
from datetime import datetime, timezone
from hashlib import sha256
from shutil import copy2
from subprocess import check_output
from unittest.mock import patch

from ft1578_runtime import ROOT, awake, environment, free_disk, pin, read, utc, verify, write

WORK = ROOT / 'generated/freesite3_1808'
OUT = ROOT / 'results/freesite3_1808_20261126'
PRIOR = ROOT / 'results/freesite2_1805_20261126'
PRIOR_WORK = ROOT / 'generated/freesite2_1805'
PRIOR_REV = 'e0be0c21c'
START_UTC = '2026-11-26T03:21:26+00:00'
LIMIT = 14400
CLOSEOUT = 180


def start():
    path = OUT / 'START.json'
    if row := read(path):
        return row
    elapsed = (datetime.now(timezone.utc) - datetime.fromisoformat(START_UTC)).total_seconds()
    row = dict(start_utc=START_UTC, start_awake=awake() - elapsed,
               hard_awake_seconds=LIMIT, initial_df_available_kib=128800000,
               measured_free_bytes=free_disk(), workers=1, disk_floor_bytes=6 << 30,
               footprint_bytes=5 << 30)
    write(path, row)
    return row


def checkpoint(name, **fields):
    elapsed = awake() - start()['start_awake']
    row = dict(utc=utc(), awake_seconds=round(elapsed, 3),
               remaining_awake_seconds=round(LIMIT - elapsed, 3), **fields)
    write(OUT / f'{name}.json', row)
    print(name, row.get('status'), row['awake_seconds'], flush=True)
    return row


def stage_begin(name, cap=LIMIT):
    previous = read(OUT / f'{name}_START.json')
    end = (previous['deadline_awake'] if previous else
           min(start()['start_awake'] + LIMIT - CLOSEOUT, awake() + cap))
    if awake() >= end:
        raise TimeoutError(f'{name} awake limit')
    if not previous:
        checkpoint(f'{name}_START', status='RUNNING', deadline_awake=end, free_bytes=free_disk())
    return end


def configure(end):
    for name in ('assets', 'inputs', 'workers', 'sources', 'tmp'):
        (WORK / name).mkdir(parents=True, exist_ok=True)
    (WORK / '.gitignore').write_text('*\n')
    environment(WORK / 'tmp')
    import ho1783_run as h
    import js1789_run as fit
    import fs1795_run as old
    import fs1805_reader as scheduler

    for src in (PRIOR_WORK / 'assets').iterdir():
        dest = WORK / 'assets' / src.name
        if src.is_file() and not dest.exists():
            copy2(src, dest)
    for name in ('proposal-footprint', 'kernels.dylib'):
        if not (WORK / name).exists():
            copy2(PRIOR_WORK / name, WORK / name)
    for src in (PRIOR_WORK / 'sources').glob('pg*.txt'):
        dest = WORK / 'sources' / src.name
        if not dest.exists():
            copy2(src, dest)
    h.WORK, h.OUT, h.ASSETS, h.ACTIVE = WORK, OUT, WORK / 'assets', end
    h.setup()
    h.adapter.WORKER = ROOT / 'scripts/fs1808_worker.py'
    fit.WORK, fit.LIB = WORK, WORK / 'assets/js1789.dylib'
    old.WORK = WORK
    scheduler.WORK = WORK
    return h, fit, old


def checked(spec):
    return read(ROOT / verify(spec)['path'])


def verify_prior():
    paths = [PRIOR / name for name in (
        'STAGE0.json', 'STAGE1.json', 'COVERAGE.json', 'CERTIFICATES.json',
        'MENU_RULE.json', 'READER_RULE.json', 'RETENTION.json', 'SHUFFLE_PROOF.json')]
    paths.extend(ROOT / 'scripts' / f'fs1805_{name}.py' for name in ('reader', 'worker', 'run', 'develop'))
    for path in paths:
        assert check_output(['git', 'show', f'{PRIOR_REV}:{path.relative_to(ROOT)}']) == path.read_bytes(), path
    baseline = read(PRIOR / 'STAGE0.json')
    evidence = [verify(spec) for spec in [*baseline['pins'], baseline['frozen_receipt'],
                *read(PRIOR / 'RETENTION.json')['frozen_reader']]]
    stage1 = read(PRIOR / 'STAGE1.json')['cases']
    coverage = read(PRIOR / 'COVERAGE.json')['cases']
    for tag, case in stage1.items():
        if tag == 'shuffle-en':
            continue
        for spec in [case['source'], coverage[tag]['selection'], coverage[tag]['masked'],
                     coverage[tag]['bank']['output']]:
            evidence.append(verify(spec))
        if case.get('witness'):
            evidence.append(verify(case['witness']))
    return [*map(pin, paths), *evidence]


def fresh_roundtrip(h):
    from fs1795_checks import blind_packet

    freeze = read(ROOT / 'results/freesite_1795_20261125/fs1795_freeze.json')
    tag = 'fs1808-known-key'
    practice, books = h.practice({'en0': freeze['roster']['books']['en0']})
    with patch.object(h.plants, 'seed', lambda label: int.from_bytes(
            sha256(f'{tag}/{label}'.encode()).digest()[:8], 'big')):
        packet, key, draw = h.plants.draw(practice, books['en0'], 'L1249', 'no-adjacent', tag)
    key['sites'] = packet['sites']
    source = WORK / 'inputs' / f'{tag}.json'
    dest = WORK / 'workers' / f'{tag}.json'
    write(source, dict(tag=tag, key=key, packet=blind_packet(packet, h.CUTS),
                       menus=[[site] for site in packet['sites']]))
    timing = h.simple_worker(tag, 'roundtrip', 150, source, dest)
    result = read(dest)
    assert timing['status'] == 'FINISHED' and result['eligible']
    assert result['replay'] == dict(messages=9, letters=1027, forward=True, reverse=True)
    return dict(result=result, input=pin(source), draw_seed=draw['seed'], timing=timing)


def stage0(h, old):
    from fs1795_reader import certify

    pins = verify_prior()
    cases = {}
    certified = read(PRIOR / 'CERTIFICATES.json')['cases']
    checkpoint('STAGE0_CASE', status='RUNNING', case='open-en0')
    h.require_time()
    case = certified['open-en0']
    cases['open-en0'] = dict(replay=certify(checked(case['original_masked_input']), checked(case['witness'])),
                             correct_historical=case['correct'], witness=case['witness'])
    checkpoint('STAGE0_CASE', status='RUNNING', case='dev-fi-2')
    h.require_time()
    case = read(PRIOR / 'STAGE1.json')['cases']['dev-fi-2']
    data = checked(case['source'])
    row = old.read_case(h, 'fs1808-dev-fi-2-early-free', data['packet'],
                        dict(menus=data['menus']), data['proposal'], 125)
    truth = read(ROOT / 'generated/freesite_1795/inputs/dev-fi-2.key.json')
    grade = old.inspect_grade(data['packet'], truth, row)
    assert grade['correct'] == 1027 and grade['replays'] == 9, row
    cases['dev-fi-2'] = dict(grade=grade, decision=row)
    checkpoint('STAGE0_CASE', status='RUNNING', case='fresh-known-key')
    h.require_time()
    cases['fresh-known-key'] = fresh_roundtrip(h)
    return checkpoint('STAGE0', status='PASS', pins=pins, cases=cases)


def main(action):
    if action == 'stage0':
        h, _, old = configure(stage_begin('STAGE0'))
        try:
            stage0(h, old)
        except Exception as error:
            checkpoint('STAGE0', status='FAIL', error=repr(error))
            raise
    elif action == 'stage1':
        from fs1808_diagnose import stage1
        h, fit, old = configure(stage_begin('STAGE1', 2400))
        stage1(h, fit, old)
    elif action == 'diagnosis':
        from fs1808_diagnose import short_paths
        h, fit, old = configure(stage_begin('STAGE1', 2400))
        short_paths(h, fit, old)
    else:
        raise ValueError(action)


if __name__ == '__main__':
    import sys
    main(sys.argv[1])
