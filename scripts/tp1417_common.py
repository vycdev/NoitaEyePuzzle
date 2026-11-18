"""Local timing, pinned inputs and serial child execution for TIEPROP."""
from datetime import datetime, timezone
from pathlib import Path
import shutil
import subprocess
import time

from cr1413_common import FLAGS, ROOT, load, pin, setup as original_setup, verify, write

OUT = ROOT / 'results/tieprop_1417_20261118'
WORK = ROOT / 'generated/tp1417'
OLD = ROOT / 'results/copyrung_1413_20261118'
CURRENT = Path('/Users/vycdev/eyeloop/longjob/current.json')
HARD = 14400
GIB = 1024**3


def awake():
    return time.clock_gettime(time.CLOCK_UPTIME_RAW)


def elapsed():
    return awake() - load(WORK / 'start.json')['awake_origin']


def setup():
    import cr1413_common
    WORK.mkdir(parents=True, exist_ok=True)
    OUT.mkdir(parents=True, exist_ok=True)
    cr1413_common.WORK = WORK
    original_setup()


def check_space():
    free = shutil.disk_usage(ROOT).free
    if free < 6 * GIB:
        raise OSError(f'Only {free} bytes free. Native children require 6 GiB.')
    return free


def stamp():
    return dict(utc=datetime.now(timezone.utc).isoformat(), awake_seconds=elapsed(),
                free_bytes=shutil.disk_usage(ROOT).free)


def checkpoint(name, *, boundary=False, **fields):
    row = dict(stamp(), **fields)
    if boundary:
        current = load(CURRENT)
        row['current_longjob'] = current['name']
        if current['name'] == 'gate38_1411':
            row['gate_accepted_utc'] = datetime.fromtimestamp(
                current['accepted'], timezone.utc).isoformat()
    write(OUT / f'{name}.json', row)
    print(name, round(row['awake_seconds'], 3), row.get('status', ''), flush=True)
    return row


def begin(name, required=0):
    row = checkpoint(name, boundary=True)
    if row['awake_seconds'] + required >= HARD:
        raise TimeoutError(f'Only {HARD - row["awake_seconds"]:.1f}s before the awake limit')


def child(args, log, timeout):
    check_space()
    budget = min(timeout, HARD - elapsed() - 15)
    if budget <= 0:
        raise TimeoutError('No time for another child')
    with log.open('wb') as stream:
        subprocess.run(args, stdout=stream, stderr=subprocess.STDOUT, check=True, timeout=budget)


def build(early):
    baseline = WORK / 'ties.cpp'
    if not early:
        fast = load(ROOT / 'results/nodecost2_1393_20261117/BUILD_fast.json')
        base = WORK / 'base.cpp'
        child(['patch', '-s', '-o', base, 'scripts/fg1386_refill.cpp', '-i',
               ROOT / 'scripts/nc1393_fast.patch'], WORK / 'base_patch.log', 15)
        verify(fast['source'], base)
        child(['patch', '-s', '-o', baseline, base, '-i', ROOT / 'scripts/cr1413_ties.patch'],
              WORK / 'ties_patch.log', 15)
        verify(load(OLD / 'PROTOCOL.json')['native_build']['source'], baseline)
    source = baseline
    if early:
        source = WORK / 'early.cpp'
        child(['patch', '-s', '-o', source, baseline, '-i', ROOT / 'scripts/tp1417_early.patch'],
              WORK / 'early_patch.log', 15)
    binary = WORK / ('refill_early' if early else 'refill_1413')
    child(['clang++', *FLAGS, '-I', 'scripts', source, '-o', binary],
          WORK / (binary.name + '.log'), 120)
    return dict(source=pin(source), binary=pin(binary), flags=FLAGS)


def case_inputs(tag, fraction, tied=True):
    seal = load(OLD / 'INPUTS.json')
    if tag == 'null':
        arm = seal['nulls'][fraction]
        answer = None
    else:
        case = seal['cases'][tag]
        arm = case['arms'][f'{fraction}_{"ties" if tied else "base"}']
        answer = case['answer']
    return (arm, answer, ROOT / verify(seal['native_ties' if tied else 'empty_ties'])['path'])


def runtime_input(src, dst, seconds, nodes=0):
    lines = src.read_text().splitlines()
    header = lines[0].split()
    header[3] = str(seconds)
    lines[0] = ' '.join(header)
    tracker, _, experiment = lines[-1].split()
    assert tracker == '-'
    lines[-1] = f'- {nodes} {experiment}'
    dst.write_text('\n'.join(lines) + '\n')
