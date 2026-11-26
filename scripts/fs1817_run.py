"""Run the letter-release experiments on synthetic practice decks."""
from datetime import datetime, timezone
from hashlib import sha256
from subprocess import check_output
from unittest.mock import patch

import fs1808_run as base
import fs1815_run as prior
from ft1578_runtime import ROOT, awake, free_disk, pin, read, utc, verify, write

WORK = ROOT / 'generated/freesite7_1817'
OUT = ROOT / 'results/freesite7_1817_20261126'
RULE = OUT / 'RULE.json'
START_UTC = '2026-11-26T05:54:36+00:00'
LIMIT = 14400
CLOSEOUT = 180
STAGE_SECONDS = (900, 2400, 3600, 6000, LIMIT)
PRIOR_REV = 'd5bb811a8'
REGRESSION = prior.STAGE1
MISSES = ('open-fi1', 'open-en1')


def start():
    path = OUT / 'START.json'
    if not path.exists():
        elapsed = (datetime.now(timezone.utc) - datetime.fromisoformat(START_UTC)).total_seconds()
        write(path, dict(start_utc=START_UTC, start_awake=awake() - elapsed,
                         hard_awake_seconds=LIMIT, clock='CLOCK_UPTIME_RAW',
                         worker_limit=1, memory_limit_bytes=5 << 30, disk_floor_bytes=6 << 30,
                         free_bytes=free_disk()))
    return read(path)


def checkpoint(name, **fields):
    elapsed = awake() - start()['start_awake']
    row = dict(utc=utc(), awake_seconds=round(elapsed, 3),
               remaining_awake_seconds=round(LIMIT - elapsed, 3), **fields)
    write(OUT / f'{name}.json', row)
    print(name, fields.get('status'), fields.get('case'), row['awake_seconds'], flush=True)
    return row


def stage_begin(stage):
    began = start()['start_awake']
    now = awake()
    label = f'STAGE{stage}_START'
    receipt = read(OUT / f'{label}.json')
    end = receipt['deadline_awake'] if receipt else min(
        began + LIMIT - CLOSEOUT, (began if stage == 0 else now) + STAGE_SECONDS[stage])
    if now >= end:
        raise TimeoutError(f'Stage {stage} awake limit')
    if not receipt:
        if stage == 4 and began + LIMIT - now < 2700:
            raise TimeoutError('Fewer than 45 minutes of awake time remain')
        checkpoint(label, status='RUNNING', deadline_awake=end, free_bytes=free_disk())
    return end


def configure(end):
    with patch.multiple(base, WORK=WORK, OUT=OUT, PRIOR_WORK=prior.WORK):
        h, fit, old = base.configure(end)
    h.adapter.WORKER = ROOT / 'scripts/fs1817_worker.py'
    return h, fit, old


def archived(tag):
    return read(prior.OUT / f'STAGE1_DECISION_{tag}.json')['decision']


def prior_pins():
    paths = [prior.RULE, prior.OUT / 'RETENTION.json', prior.OUT / 'STAGE1.json',
             *(prior.OUT / f'STAGE1_DECISION_{tag}.json' for tag in REGRESSION),
             *(ROOT / 'scripts' / f'fs1815_{name}.py' for name in ('reader', 'worker', 'run', 'stages'))]
    for path in paths:
        assert check_output(['git', 'show', f'{PRIOR_REV}:{path.relative_to(ROOT)}']) == path.read_bytes(), path
    retained = read(prior.OUT / 'RETENTION.json')['files']
    native = [spec for spec in retained
              if spec['path'].startswith('generated/freesite6_1815/assets/')
              or spec['path'] in ('generated/freesite6_1815/kernels.dylib',
                                  'generated/freesite6_1815/proposal-footprint')]
    decisions = {tag: {key: value for key, value in archived(tag).items()
                       if key in ('input', 'output', 'witness') and value} for tag in REGRESSION}
    for spec in [*native, *(s for decision in decisions.values() for s in decision.values())]:
        verify(spec)
    for spec in native:
        verify(spec, WORK / (ROOT / spec['path']).relative_to(prior.WORK))
    return dict(prior_revision=PRIOR_REV, prior_tracked=list(map(pin, paths)),
                prior_native=native, archived_decisions=decisions)


def stage0(h, pins):
    from fs1795_checks import blind_packet

    results = {}
    for tag in ('1815-certificate', 'fresh-known-key'):
        seed = None
        if tag == '1815-certificate':
            record = archived('open-en1')
            packet = prior.checked(record['input'])['packet']
            key = prior.checked(record['witness'])
        else:
            frozen = read(ROOT / 'results/freesite_1795_20261125/fs1795_freeze.json')
            practice, books = h.practice({'en0': frozen['roster']['books']['en0']})
            with patch.object(h.plants, 'seed', lambda label: int.from_bytes(
                    sha256(f'fs1817-known-key/{label}'.encode()).digest()[:8], 'big')):
                full, key, draw = h.plants.draw(practice, books['en0'], 'L1249', 'no-adjacent', tag)
            key['sites'] = full['sites']
            packet, seed = blind_packet(full, h.CUTS), draw['seed']
        source = WORK / 'inputs' / f'{tag}.json'
        output = WORK / 'workers' / f'{tag}.json'
        write(source, dict(tag=tag, packet=packet, key=key, menus=[[s] for s in key['sites']]))
        timing = prior.checked_timing(h.simple_worker(tag, 'frozen-roundtrip', 150, source, output))
        row = read(output)
        assert timing['status'] == 'FINISHED' and row['eligible'], (timing, row)
        assert row['replay'] == dict(messages=9, letters=1027, forward=True, reverse=True), row
        results[tag] = dict(input=pin(source), output=pin(output), timing=timing, replay=row['replay'], seed=seed)
        checkpoint('STAGE0_PROGRESS', status='RUNNING', cases=results)

    spec = archived('shuffle-en')['input']
    verify(spec)
    output = WORK / 'workers' / 'stage0-shuffle.json'
    timing = prior.checked_timing(h.simple_worker('stage0-shuffle', 'ranked-conflicts', 60,
                                                  ROOT / spec['path'], output, h.ACTIVE, 55))
    null = read(output)
    assert timing['status'] == 'FINISHED' and null['status'] == 'PROVED_KEYLESS' and not null.get('key'), null
    results['shuffle'] = dict(input=spec, output=pin(output), timing=timing, proof=null['proof'])
    checkpoint('STAGE0', status='PASS', pins=pins, cases=results)


def main(stage):
    end = stage_begin(stage)
    try:
        if stage == 0:
            h, _, _ = configure(end)
            pins = prior_pins()
            checkpoint('STAGE0_PINS', status='VERIFIED', **pins)
            stage0(h, pins)
        elif stage == 1:
            assert read(OUT / 'STAGE0.json')['status'] == 'PASS'
            from fs1817_checks import run
            run(end)
        else:
            from fs1817_stages import run
            run(stage, end)
    except Exception as error:
        checkpoint(f'STAGE{stage}_ERROR', status='ERROR', error=repr(error))
        raise


if __name__ == '__main__':
    import sys
    main(int(sys.argv[1]))
