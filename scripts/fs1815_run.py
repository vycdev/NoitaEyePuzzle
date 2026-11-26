"""Run the ranked-release trials on synthetic Noita puzzle decks."""
from datetime import datetime, timezone
from hashlib import sha256
from pathlib import Path
from subprocess import check_output
from unittest.mock import patch

import fs1808_run as base
import fs1813_run as prior
from ft1578_runtime import ROOT, awake, free_disk, pin, read, utc, verify, write

WORK = ROOT / 'generated/freesite6_1815'
OUT = ROOT / 'results/freesite6_1815_20261126'
RULE = OUT / 'RULE.json'
START_UTC = '2026-11-26T05:22:32+00:00'
LIMIT = 14400
STAGE_SECONDS = (900, 4500, 2700, 5400)
HISTORICAL_REV = 'd6ba5be54'
STAGE1 = ('open-fi1', 'open-en1', 'open-en0', 'hold-en-3', 'shuffle-en')
STAGE2 = ('dev-en-3', 'dev-fi-2', 'extra-en', 'extra-fi', 'shuffle-development')


def start():
    path = OUT / 'START.json'
    if not path.exists():
        OUT.mkdir(parents=True, exist_ok=True)
        elapsed = (datetime.now(timezone.utc) - datetime.fromisoformat(START_UTC)).total_seconds()
        write(path, dict(start_utc=START_UTC, start_awake=awake() - elapsed, hard_awake_seconds=LIMIT,
                         workers=1, disk_floor_bytes=6 << 30, footprint_bytes=5 << 30,
                         free_bytes=free_disk(), clock='CLOCK_UPTIME_RAW, initial whole-second UTC anchor'))
    return read(path)


def checkpoint(name, **fields):
    elapsed = round(awake() - start()['start_awake'], 3)
    write(OUT / f'{name}.json', dict(utc=utc(), awake_seconds=elapsed,
                                     remaining_awake_seconds=round(LIMIT - elapsed, 3), **fields))
    print(name, fields.get('status'), fields.get('case'), elapsed, flush=True)


def stage_begin(stage):
    began = start()['start_awake']
    label = f'STAGE{stage}_START'
    receipt = read(OUT / f'{label}.json')
    end = (receipt['deadline_awake'] if receipt else
           min(began + LIMIT - 180, (began if stage == 0 else awake()) + STAGE_SECONDS[stage]))
    if awake() >= end:
        raise TimeoutError(f'Stage {stage} awake limit')
    if not receipt:
        checkpoint(label, status='RUNNING', deadline_awake=end, free_bytes=free_disk())
    return end


def configure(end):
    with patch.multiple(base, WORK=WORK, OUT=OUT, PRIOR_WORK=prior.WORK):
        h, fit, old = base.configure(end)
    h.adapter.WORKER = ROOT / 'scripts/fs1815_worker.py'
    return h, fit, old


def checked(spec):
    return read(ROOT / verify(spec)['path'])


def prior_decision(tag):
    return read(prior.OUT / f'STAGE2_DECISION_{tag}.json')


def historical_pins():
    retained = read(prior.OUT / 'RETENTION.json')['files']
    for spec in retained:
        assert spec['path'].startswith('generated/freesite5_1813/')
        verify(spec)
    tracked = [ROOT / 'notes/FREESITE5_20261126.md']
    tracked.extend(sorted((ROOT / 'scripts').glob('fs1813_*.py')))
    tracked.extend(prior.OUT / f'{name}.json' for name in
                   ('JOINT_RULE', 'ROW_RULE', 'RETENTION', 'STAGE2',
                    *(f'STAGE2_DECISION_{tag}' for tag in STAGE1)))
    for path in tracked:
        assert check_output(['git', 'show', f'{HISTORICAL_REV}:{path.relative_to(ROOT)}']) == path.read_bytes()
    return dict(retained=retained, tracked=list(map(pin, tracked)))


def checked_timing(timing):
    assert timing['footprint_confirmed'] and timing['reaped'], timing
    assert timing['peak_sampled_threads'] == 1, timing
    return timing


def stage0(h):
    from fs1795_checks import blind_packet

    pins = historical_pins()
    checkpoint('STAGE0', status='RUNNING', retained_count=len(pins['retained']), pins=pins['tracked'])
    historical = prior_decision('open-en0')
    packet = checked(historical['input'])['packet']
    key = checked(historical['witness'])
    cases = [('1813-certificate', packet, key, None)]
    frozen = read(ROOT / 'results/freesite_1795_20261125/fs1795_freeze.json')
    practice, books = h.practice({'en0': frozen['roster']['books']['en0']})
    tag = 'fs1815-known-key'
    with patch.object(h.plants, 'seed', lambda label: int.from_bytes(
            sha256(f'{tag}/{label}'.encode()).digest()[:8], 'big')):
        packet, key, draw = h.plants.draw(practice, books['en0'], 'L1249', 'no-adjacent', tag)
    key['sites'] = packet['sites']
    cases.append(('fresh-known-key', blind_packet(packet, h.CUTS), key, draw['seed']))
    results = {}
    for label, packet, key, seed in cases:
        source = WORK / 'inputs' / f'fs1815-{label}.json'
        output = WORK / 'workers' / f'fs1815-{label}.json'
        write(source, dict(tag=label, packet=packet, key=key, menus=[[site] for site in key['sites']]))
        timing = checked_timing(h.simple_worker(f'fs1815-{label}', 'frozen-roundtrip', 150, source, output))
        row = read(output)
        assert timing['status'] == 'FINISHED' and row['eligible'], (timing, row)
        assert row['replay'] == dict(messages=9, letters=1027, forward=True, reverse=True)
        results[label] = dict(input=pin(source), output=pin(output), timing=timing, replay=row['replay'], seed=seed)
        checkpoint('STAGE0_CONTROLS', status='RUNNING', cases=results)

    source = ROOT / prior_decision('shuffle-en')['input']['path']
    verify(prior_decision('shuffle-en')['input'])
    output = WORK / 'workers' / 'fs1815-stage0-shuffle.json'
    timing = checked_timing(h.simple_worker('fs1815-stage0-shuffle', 'frozen-conflicts', 60,
                                            source, output, h.ACTIVE, 55))
    null = read(output)
    assert timing['status'] == 'FINISHED' and null['status'] == 'PROVED_KEYLESS' and not null.get('key')
    results['shuffle'] = dict(input=pin(source), output=pin(output), timing=timing, proof=null['proof'])
    checkpoint('STAGE0', status='PASS', retained_count=len(pins['retained']), pins=pins['tracked'], cases=results)


def main(stage):
    end = stage_begin(stage)
    try:
        h, fit, old = configure(end)
        if stage == 0:
            stage0(h)
        else:
            from fs1815_stages import run_stage
            assert read(OUT / 'STAGE0.json')['status'] == 'PASS'
            run_stage(stage, h, fit, old)
    except Exception as error:
        checkpoint(f'STAGE{stage}_ERROR', status='ERROR', error=repr(error))
        raise


if __name__ == '__main__':
    import sys
    main(int(sys.argv[1]))
