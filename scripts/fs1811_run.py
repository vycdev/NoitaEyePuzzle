"""Run step 1811 on synthetic practice decks."""
from hashlib import sha256
from pathlib import Path
from subprocess import check_output
from unittest.mock import patch

import fs1808_run as prior
from ft1578_runtime import ROOT, awake, free_disk, pin, read, utc, verify, write

WORK = ROOT / 'generated/freesite4_1811'
OUT = ROOT / 'results/freesite4_1811_20261126'
MISSES = ('open-en1', 'open-fi1')
LIMIT = 4 * 3600
CLOSEOUT = 180


def checkpoint(name, **fields):
    elapsed = awake() - read(OUT / 'START.json')['start_awake']
    record = dict(utc=utc(), awake_seconds=round(elapsed, 3),
                  remaining_awake_seconds=round(LIMIT - elapsed, 3), **fields)
    write(OUT / f'{name}.json', record)
    print(name, fields.get('status'), fields.get('case'), record['awake_seconds'], flush=True)
    return record


def stage_begin(stage, seconds):
    start_path = OUT / 'START.json'
    if not start_path.exists():
        start = read(WORK / 'start.json')
        write(start_path, dict(start_utc=start['utc'], start_awake=start['awake'],
                              free_bytes=start['free'], workers=1, hard_awake_seconds=LIMIT,
                              disk_floor_bytes=6 << 30, footprint_bytes=5 << 30))
    start = read(start_path)['start_awake']
    label = f'STAGE{stage}_START'
    previous = read(OUT / f'{label}.json')
    end = previous['deadline_awake'] if previous else min(start + LIMIT - CLOSEOUT, awake() + seconds)
    if awake() >= end:
        raise TimeoutError(f'Stage {stage} awake limit')
    if not previous:
        checkpoint(label, status='RUNNING', deadline_awake=end, free_bytes=free_disk())
    return end


def configure(end):
    with patch.multiple(prior, WORK=WORK, OUT=OUT, PRIOR_WORK=prior.WORK):
        h, fit, old = prior.configure(end)
    import fs1805_reader as scheduler
    scheduler.RULE = prior.PRIOR / 'READER_RULE.json'
    h.adapter.WORKER = ROOT / 'scripts/fs1811_worker.py'
    return h, fit, old


def checked(spec):
    return read(ROOT / verify(spec)['path'])


def verify_pins():
    frozen = prior.OUT / 'STAGE0.json'
    short = prior.OUT / 'SHORT_PATHS.json'
    for path in [frozen, short, prior.OUT / 'STAGE1.json',
                 *(ROOT / f'scripts/fs1808_{name}.py' for name in ('run', 'diagnose', 'paths', 'worker'))]:
        assert check_output(['git', 'show', f'c5e703779:{path.relative_to(ROOT)}']) == path.read_bytes(), path
    return [verify(spec) for spec in read(frozen)['pins']]


def stage0(h, old):
    from fs1795_checks import blind_packet
    from fs1795_reader import certify

    pins = verify_pins()
    cases = {}
    for tag in MISSES:
        checkpoint('STAGE0_CASE', status='REPLAY', case=tag)
        h.require_time()
        oracle = read(prior.OUT / 'SHORT_PATHS.json')['cases'][tag]['move_row_oracle']['decision']
        archived = checked(oracle['witness'])
        data = checked(oracle['source'])
        certificate = certify(data['packet'], archived)
        decision = old.read_case(h, f'fs1811-{tag}-move-replay', data['packet'],
                                 {'menus': data['menus']}, data['proposal'], 60)
        grade = old.inspect_grade(data['packet'], archived, decision)
        assert grade['correct'] == 1027 and grade['replays'] == 9, decision
        cases[tag] = dict(archived_replay=certificate, replay=decision, grade=grade)
        checkpoint('STAGE0', status='RUNNING', pins=pins, cases=cases)

    tag = 'dev-fi-2'
    checkpoint('STAGE0_CASE', status='REPLAY', case=tag)
    h.require_time()
    data = checked(read(prior.PRIOR / 'STAGE1.json')['cases'][tag]['source'])
    decision = old.read_case(h, f'fs1811-{tag}-early-free', data['packet'],
                             {'menus': data['menus']}, data['proposal'], 125)
    truth = read(ROOT / 'generated/freesite_1795/inputs/dev-fi-2.key.json')
    grade = old.inspect_grade(data['packet'], truth, decision)
    assert grade['correct'] == 1027 and grade['replays'] == 9, decision
    cases[tag] = dict(replay=decision, grade=grade)

    tag = 'fs1811-known-key'
    checkpoint('STAGE0_CASE', status='ROUNDTRIP', case=tag)
    h.require_time()
    freeze = read(ROOT / 'results/freesite_1795_20261125/fs1795_freeze.json')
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
    assert timing['status'] == 'FINISHED' and result['eligible'], timing
    assert result['replay'] == dict(messages=9, letters=1027, forward=True, reverse=True)
    cases[tag] = dict(result=result, input=pin(source), draw_seed=draw['seed'], timing=timing)
    return checkpoint('STAGE0', status='PASS', pins=pins, cases=cases)


def main(stage):
    end = stage_begin(stage, {0: LIMIT, 1: 2100, 2: 3600, 3: 4800}[stage])
    try:
        h, fit, old = configure(end)
        if stage == 0:
            stage0(h, old)
        else:
            assert read(OUT / f'STAGE{stage - 1}.json')['status'] == 'PASS'
            from fs1811_stages import stages
            stages[stage](h, fit, old)
    except Exception as error:
        current = read(OUT / f'STAGE{stage}.json') or {}
        checkpoint(f'STAGE{stage}', status='ERROR', error=repr(error),
                   cases=current.get('cases', {}))
        raise


if __name__ == '__main__':
    import sys
    main(int(sys.argv[1]))
