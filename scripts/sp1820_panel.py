"""Transfer the committed puzzle inputs and supervise the unchanged panel commands."""

from datetime import datetime, timezone
import os
from pathlib import Path
from random import Random
import shutil
import signal
import subprocess
import sys
from unittest.mock import patch

import fs1817_run as reader
from fs1817_panels import verify_freeze
from ft1578_runtime import ROOT, awake, free_disk, pin, read, utc, verify, write


OUT = ROOT / 'results/sealpanel_1820_20261126'
LANE2 = ROOT.with_name('NoitaEyePuzzle-lane2')
START_UTC = '2026-11-26T07:24:00+00:00'
HARD_SECONDS = 12600
STAGE_SECONDS = {0: 1200, 1: 9000, 2: 1800}


def git(*args):
    return subprocess.check_output(['git', *args], cwd=ROOT, timeout=50)


def mark(name, **fields):
    start = read(OUT / 'START.json')
    row = dict(utc=utc(), awake_seconds=round(awake() - start['start_awake'], 3), **fields)
    write(OUT / f'{name}.json', row)
    print(name, row['awake_seconds'], row.get('status'), flush=True)


def begin(stage):
    OUT.mkdir(parents=True, exist_ok=True)
    start_path = OUT / 'START.json'
    if stage == 0 and not start_path.exists():
        elapsed = (datetime.now(timezone.utc) - datetime.fromisoformat(START_UTC)).total_seconds()
        write(start_path, dict(start_utc=START_UTC, start_awake=awake() - elapsed,
                               clock='CLOCK_UPTIME_RAW', hard_seconds=HARD_SECONDS,
                               disk_floor_bytes=6 << 30, workers=1))
    first = read(start_path)['start_awake']
    now = awake()
    end = min(first + HARD_SECONDS, (first if stage == 0 else now) + STAGE_SECONDS[stage])
    if now >= end:
        raise TimeoutError(f'Stage {stage} awake deadline expired')
    mark(f'STAGE{stage}_START', status='STARTED', deadline_awake=end, free_bytes=free_disk())
    return end


def copy_spec(spec, *, vault=False):
    source, dest = LANE2 / spec['path'], ROOT / spec['path']
    assert dest.is_relative_to(reader.WORK) and not dest.exists() and not dest.is_symlink(), dest
    assert not source.is_symlink() and source.is_file(), source
    dest.parent.mkdir(parents=True, exist_ok=True)
    if not vault:
        shutil.copy2(source, dest)
        return verify(spec, dest)

    assert source.stat().st_mode & 0o777 == 0, source
    source.chmod(0o400)
    try:
        shutil.copyfile(source, dest)
    finally:
        try:
            source.chmod(0)
        finally:
            if dest.exists():
                dest.chmod(0)
    assert source.stat().st_mode & 0o777 == dest.stat().st_mode & 0o777 == 0
    dest.chmod(0o400)
    try:
        return verify(spec, dest) | {'source_restored_mode': '000', 'local_mode': '000'}
    finally:
        dest.chmod(0)


def commitments():
    job = read(reader.OUT / 'SEALED_JOB.json')
    intake = reader.prior.checked(job['inputs'])
    frozen = reader.prior.checked(intake['freeze'])
    assert intake['seed_commitment'] == read(reader.OUT / 'SEALED_SEEDS.json')['seed_commitment']
    return job, intake, frozen


def practice(end, frozen):
    from el1774_model import IDENTITY, proposal, universal_no_double
    from fm1577_common import encrypt
    from fs1795_checks import blind_packet
    from nj1775_model import bank
    from ls1748_data import LENGTHS

    with patch.object(reader.prior, 'WORK', reader.WORK):
        harness, _, _ = reader.configure(end)
    tag, seed = 'sp1820-known-key', 1820
    rng = Random(seed)
    sites = list(bank('no-adjacent', seed))
    reset = rng.sample(IDENTITY, len(IDENTITY))
    rows = []
    for letter in range(len(sites)):
        row = proposal('L1249', letter, rng)
        while not universal_no_double(row, letter, sites):
            row = proposal('L1249', letter, rng)
        rows.append(row)
    text = [[rng.randrange(len(sites)) for _ in range(length)] for length in LENGTHS]
    cipher = encrypt(text, reset, rows, sites)
    key = dict(q=reset, T=rows, sites=sites, plaintext=text)
    full = dict(n=len(reset), a=len(sites), names=[], moves=[[0, IDENTITY]], lm='-',
                source_model='-', ciphertext=cipher, crib=text, sites=sites)
    packet = blind_packet(full, frozen['model']['cuts'])
    source = reader.WORK / 'inputs' / f'{tag}.json'
    output = reader.WORK / 'workers' / f'{tag}.json'
    write(source, dict(tag=tag, packet=packet, key=key, menus=[[site] for site in sites]))
    timing = reader.prior.checked_timing(harness.simple_worker(tag, 'frozen-roundtrip', 150, source, output))
    result = read(output)
    assert timing['status'] == 'FINISHED' and result['eligible'], (timing, result)
    assert result['replay'] == dict(messages=9, letters=1027, forward=True, reverse=True), result
    mark('ROUND_TRIP', status='PASS', seed=seed, input=pin(source), output=pin(output),
         timing=timing, replay=result['replay'])


def run_frozen(action, end):
    command = [sys.executable, '-B', 'scripts/fs1817_panels.py', action]
    with subprocess.Popen(command, cwd=ROOT, start_new_session=True) as child:
        try:
            child.wait(timeout=max(0.01, end - awake()))
        except subprocess.TimeoutExpired:
            raise TimeoutError(f'{action} reached its awake limit') from None
        finally:
            if child.poll() is None:
                # The group contains only this stage and its own serial worker.
                os.killpg(child.pid, signal.SIGKILL)
                child.wait()
        if child.returncode:
            raise subprocess.CalledProcessError(child.returncode, command)


def remote_seal():
    path = reader.OUT / 'STAGE5_SEALED.json'
    git('fetch', 'origin', 'main')
    revision = git('rev-parse', 'origin/main').decode().strip()
    assert git('show', f'{revision}:{path.relative_to(ROOT)}') == path.read_bytes()
    return dict(revision=revision, seal=pin(path))


def main(stage):
    end = begin(stage)
    try:
        if stage == 0:
            git('merge-base', '--is-ancestor', '7f8c2b929', 'origin/main')
            job, intake, frozen = commitments()
            assert git('show', f'{job["inputs_commit"]}:{job["inputs"]["path"]}') == (
                ROOT / job['inputs']['path']).read_bytes()
            reader.WORK.mkdir(parents=True, exist_ok=True)
            (reader.WORK / '.gitignore').write_text('*\n')
            copied = [copy_spec(spec) for spec in (*intake['packets'].values(), *frozen['native_assets'])]
            verify_freeze(frozen)
            mark('INPUT_PINS', status='VERIFIED', files=copied, handoff='7f8c2b929',
                 origin=git('rev-parse', 'origin/main').decode().strip())
            practice(end, frozen)
        elif stage == 1:
            run_frozen('solve-sealed', end)
            mark('ORIGIN_SEAL', status='VERIFIED', **remote_seal())
        else:
            remote = remote_seal()
            _, intake, _ = commitments()
            seal = reader.prior.checked(remote['seal'])
            assert not seal['unstarted'] and set(seal['decisions']) == set(intake['order'])
            # The frozen grader opens the four answer commitments. It does not read the seed vault.
            copied = [copy_spec(intake['answers'][tag], vault=True)
                      for tag in intake['order'] if tag in intake['answers']]
            mark('VAULT_PINS', status='VERIFIED', **remote, files=copied,
                 grader_lane=3, frozen_protocol_lane=2,
                 reason='Step 1820 requested local grading to keep the solver outputs in lane 3.')
            run_frozen('grade-sealed', end)
        mark(f'STAGE{stage}_END', status='COMPLETE')
    except Exception as error:
        mark(f'STAGE{stage}_END', status='STOPPED', error=repr(error))
        raise


if __name__ == '__main__':
    main(int(sys.argv[1]))
