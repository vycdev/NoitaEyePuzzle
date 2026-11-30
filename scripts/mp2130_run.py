"""Stage clocks and frozen-chain replay for the synthetic move proposal experiment."""
from itertools import chain, pairwise
from datetime import datetime
from pathlib import Path
import sys
from time import process_time

import cc2123_baseline as baseline
import cc2123_chain as frozen
import cc2123_pilot as pilot
from cc2123_common import BASIN, EXACT_S, READER, OUT as OLD, run_one
from dr2012_model import CELLS, LENGTHS, encrypt, replay, trace
from ft1578_runtime import ROOT, awake, environment, free_disk, interruptible, pin, read, utc, verify, write

OUT = ROOT / 'results/movepropose_2130_20261130'
WORK = OUT / 'generated'
MISSES = ('FI2', 'fresh-EN2', 'fresh-FI1', 'EN1', 'EN3')
INTAKE_UTC = '2026-11-30T09:50:25Z'


def stamp(label, **fields):
    row = dict(utc=utc(), awake_s=round(awake() - read(OUT/'START.json')['start_awake'], 3), **fields)
    write(OUT/f'{label}.json', row)
    print(label, fields.get('status', ''), row['awake_s'], flush=True)


def begin(stage, allowance):
    start = read(OUT/'START.json')
    delay = (datetime.fromisoformat(start['utc']) - datetime.fromisoformat(start['recorded_intake_utc'])).total_seconds()
    anchored = start['start_awake'] - delay
    end = min(anchored + 14400 - 120, (anchored if stage == 0 else awake()) + allowance)
    if awake() >= end:
        raise TimeoutError(f'Stage {stage} awake limit reached')
    stamp(f'STAGE{stage}_START', status='RUNNING', deadline_awake=end, free_bytes=free_disk())
    return end


def archived(label):
    if label not in (*pilot.ORDER, *('fresh-'+x for x in pilot.LABELS)):
        raise ValueError(label)
    job = read(OLD/'STAGE2_PACKETS.json')['jobs'][label]
    packet = read(ROOT/verify(job['packet'])['path'])
    answer = read(OLD/'generated/pilot/evaluator'/f'{label}.json')
    assert pilot.digest(answer) == job['answer_commitment']
    assert packet['crib'] == pilot.opening(answer) and packet['glyphs'] == answer['glyphs']
    return packet, answer


def stage0():
    import cd2089_run
    from unittest.mock import patch

    end = begin(0, 1200)
    checks = [verify(row) for row in read(OLD/'CC2123_FREEZE.json')['build']]
    matches = {
        'br2061-v1': read(BASIN/'FREEZE.json')['program'],
        'em2064-v1.dylib': read(EXACT_S/'STAGE0.json')['builds']['binaries'][0],
        'co2012-v1': read(READER/'FREEZE.json')['executable'],
    }
    for name, reference in matches.items():
        verify(reference, baseline.BUILD/name)
    packet, answer = archived('fresh-FI2')
    target = WORK/'known'
    target.mkdir(exist_ok=True)

    def check():
        if awake() >= end:
            raise TimeoutError('Known-key deadline')

    plain = archived('FI3')[1]['plain']
    with patch.object(cd2089_run, 'check', check):
        key, glyphs, _ = cd2089_run.draw_cipher(plain, 'mp2130-v1', 'known-control', 12, align_glyph=False)
    case = dict(key=key, plain=plain, glyphs=glyphs)
    write(target/'sheet.json', case)
    assert encrypt(key, plain) == glyphs and trace(key, glyphs) == plain
    assert replay(key, plain, glyphs) == LENGTHS and baseline.exact_score(case) == 0
    assert all(a != b for body in glyphs for a, b in pairwise(body))
    native = []
    for name in ('br2061-v1', 'co2012-v1'):
        wire = baseline.wire(case, -1, key['physical'], 'mp2130-known', 0, end, (key['sites'], key['row']))
        output, receipt = run_one(baseline.exe(name), target, name, end, wire)
        header, flat = output.splitlines()
        assert header.split()[:2] == ['decode', str(CELLS)]
        assert list(map(int, flat.split())) == list(chain.from_iterable(plain))
        native.append(receipt['cpu_s'])
    folder = WORK/'replay'
    folder.mkdir(exist_ok=True)
    frozen.search(packet, folder, end)
    grade = pilot.grade(answer, read(folder/'result.json'), folder)
    status = 'PASS' if grade['read'] and grade['named'] == CELLS else 'FAIL'
    stamp('STAGE0', status=status, frozen_pins=checks, links=matches,
          known=dict(bodies=9, cells=CELLS, doubles=0, exact_S=0, sheet=pin(target/'sheet.json'), native_cpu_s=native),
          replay=grade)
    return status == 'PASS'


def main():
    environment(WORK/'tmp')
    interruptible()
    mode = sys.argv[1]
    if mode == 'start':
        assert not (OUT/'START.json').exists()
        stamp_time = awake()
        write(OUT/'START.json', dict(utc=utc(), start_awake=stamp_time, hard_awake_seconds=14400,
                                   free_bytes=free_disk(), recorded_intake_utc=INTAKE_UTC))
        try:
            return 0 if stage0() else 1
        except Exception as error:
            stamp('STAGE0', status='FAIL', error=repr(error))
            raise
    if mode == 'diagnose':
        from mp2130_diagnose import stage1
        stage1()
        return 0
    raise ValueError(mode)


if __name__ == '__main__':
    sys.exit(main())
