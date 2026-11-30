"""Clock, artifact and native worker helpers for the synthetic crib chain."""
from hashlib import sha256
from pathlib import Path
import os
from random import Random
import shutil
import signal
import subprocess
import sys
from time import sleep

from ft1578_runtime import ROOT, awake, environment, free_disk, pin, read, task_info, utc, verify, write

OUT = ROOT / 'results/cribchain_2123_20261130'
WORK = OUT / 'generated'
BUILD = WORK / 'build'
SHEETS = WORK / 'sheets'
TWINS = ROOT / 'results/twomoverdiag_2111_20261130'
LANE2 = ROOT.parent / 'NoitaEyePuzzle-lane2'
LANE3 = ROOT.parent / 'NoitaEyePuzzle-lane3'
BASIN = LANE2 / 'results/basinreach_2061_20261129'
EXACT_S = LANE3 / 'results/exactmove_2064_20261129'
READER = ROOT / 'results/deckready_2012_20261128'
ORDER = ('EN1', 'FI1', 'EN2', 'FI2', 'EN3', 'FI3')
SIZES = tuple(range(8, 17))


def prepare():
    environment(WORK / 'tmp')
    for folder in (BUILD, SHEETS):
        folder.mkdir(parents=True, exist_ok=True)


def stamp(name, **row):
    start = read(OUT / 'START.json')['start_awake']
    data = dict(utc=utc(), awake_s=round(awake() - start, 3), **row)
    write(OUT / f'{name}.json', data)
    print(name, data.get('status', ''), data['awake_s'], flush=True)
    return data


def begin(name, seconds, *, from_start=False):
    start = read(OUT / 'START.json')['start_awake']
    now = awake()
    end = min(start + 14400 - 150, (start if from_start else now) + seconds)
    if now >= end:
        raise TimeoutError(f'{name} awake limit reached before launch')
    stamp(name + '_START', status='RUNNING', deadline_awake=end, free_bytes=free_disk())
    return end


def seed(*labels):
    return int.from_bytes(sha256(('/'.join(('cc2123-v1', *map(str, labels)))).encode()).digest()[:8], 'little')


def packet(rows):
    return '\n'.join(' '.join(map(str, row)) for row in rows) + '\n'


def copied(spec, origin, target):
    source = origin / spec['path']
    verify(spec, source)
    shutil.copyfile(source, target)
    return verify(spec, target)


def launch(argv, folder, label, data=None):
    free_disk()
    output = folder / f'{label}.out'
    log = folder / f'{label}.log'
    incoming = folder / f'{label}.in'
    if data is not None:
        incoming.write_text(data)
    with output.open('wb') as out, log.open('wb') as err:
        if data is None:
            child = subprocess.Popen(argv, stdout=out, stderr=err, cwd=folder)
        else:
            with incoming.open('rb') as stdin:
                child = subprocess.Popen(argv, stdin=stdin, stdout=out, stderr=err, cwd=folder)
    return child, output, log


def reap(job, end):
    child, output, log = job
    pid, status, usage = os.wait4(child.pid, os.WNOHANG)
    if not pid:
        _, _, worker_threads = task_info(child.pid)
        if awake() < end + 1 and worker_threads <= 1:
            return None
        child.send_signal(signal.SIGKILL)
        _, status, usage = os.wait4(child.pid, 0)
    child.returncode = os.waitstatus_to_exitcode(status)
    return dict(cpu_s=round(usage.ru_utime + usage.ru_stime, 6), returncode=child.returncode,
                output=pin(output), log=pin(log))


def run_one(argv, folder, label, end, data=None):
    job = launch(argv, folder, label, data)
    try:
        while (receipt := reap(job, end)) is None:
            sleep(.05)
        if receipt['returncode']:
            raise RuntimeError(job[2].read_text()[-2000:])
        return job[1].read_text(), receipt
    finally:
        stop(job)


def stop(job):
    child = job[0]
    if child.returncode is None:
        child.kill()
        child.wait()


def python_worker(script, *args):
    return [sys.executable, '-B', str(ROOT / 'scripts' / script), *map(str, args)]


def scrambled(deck, label):
    rng = Random(seed('baseline', label, 'scramble24'))
    positions = rng.sample(range(len(deck)), 24)
    sources = positions[:]
    while any(a == b for a, b in zip(positions, sources, strict=True)):
        rng.shuffle(sources)
    out = deck[:]
    for target, source in zip(positions, sources, strict=True):
        out[target] = deck[source]
    assert sum(a != b for a, b in zip(out, deck, strict=True)) == 24
    return out
