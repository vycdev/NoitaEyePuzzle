"""Run the frozen Noita decoder in an input-only long-job tree and seal its output."""
import argparse
import contextlib
import fcntl
import os
from pathlib import Path
import signal
import subprocess
import time

from fg1412_common import (
    BUDGET, CASES, CUTOFFS, INTAKE, JOB, RECEIPTS, ROOT, awake, free_disk, load,
    own_environment, pin, require, runtime_packet, utc, verify_pin, write,
)
from lb1394_common import parse_packet, rows
from lb1394_job import Active, append_checkpoint, artifact, finish, interrupt

FREEZE = RECEIPTS / 'RUN_FREEZE.json'
INPUTS = RECEIPTS / 'SEALED_INPUTS.json'
ASSETS = INTAKE / 'assets'
WATCHDOG_GRACE = 25
HEARTBEAT_SECONDS = 840


def local_file(entry, parent):
    path = ROOT / entry['path']
    require(path.is_relative_to(parent) and path.resolve() == path, f'Unexpected path: {path}')
    verify_pin(entry, path)
    return path


def configuration(development=False):
    freeze = load(FREEZE)
    for spec in freeze['code']:
        local_file(spec, ROOT / 'scripts')
    names = {'refill', 'lm_en.bin', 'lm_fi.bin', 'S_en.bin', 'S_fi.bin'}
    require({local_file(row, ASSETS).name for row in freeze['assets']} == names, 'Unexpected asset roster')
    source = RECEIPTS / 'DEV_PLAN.json' if development else INPUTS
    sealed = load(source)
    if development:
        require(ROOT.parent.name == 'dev_smoke' and not INPUTS.exists() and sealed['scope'] == 'revealed practice',
                'Development mode requires an isolated revealed-practice tree')
        tags, budget, cutoffs = ('fresh0_en', '1389_en0'), 120, (30, 60, 90, 120)
    else:
        require(sealed['run_freeze'] == pin(FREEZE) and sealed['answers_sealed'] and not sealed['decode_started'],
                'Fresh input seal or run freeze differs')
        require((freeze['seconds_per_case'], tuple(freeze['cutoffs_seconds'])) == (BUDGET, CUTOFFS),
                'Frozen timing differs')
        tags, budget, cutoffs = CASES, BUDGET, CUTOFFS
    entries = sealed['rows']
    require(tuple(entry['case'] for entry in entries) == tags, 'Unexpected case order')
    for entry in entries:
        given = parse_packet(local_file(entry['input'], INTAKE / 'packets'))
        require(given['language'] == entry['language'] and (development or given['budget'] == budget),
                'Fresh packet has wrong language or budget')
    # The intake is exported from an explicit file list. Refuse a whole-clone launch.
    actual_dirs = {path.name for path in JOB.iterdir() if path.is_dir()}
    require(actual_dirs <= {'intake', 'attempts', 'tmp', 'cache'}, 'Use the isolated, input-only intake tree')
    require(not (ROOT / 'generated').exists(), 'Unexpected root generated directory in job tree')
    return entries, budget, cutoffs, pin(source)


def launch(entry, budget, directory):
    free_disk()
    directory.mkdir()
    packet = directory / 'input.txt'
    source = local_file(entry['input'], INTAKE / 'packets')
    runtime_packet(source, packet, budget, entry['language'], ASSETS)
    start = awake()
    with (directory / 'solver.log').open('w') as log:
        child = subprocess.Popen([ASSETS / 'refill', packet, artifact(directory, '')], cwd=ROOT,
                                 stdout=log, stderr=subprocess.STDOUT)
    print(f'launch {entry["case"]} pid={child.pid} cap={budget}', flush=True)
    return Active(entry, directory, child, start)


def read_checkpoints(entries, budget, cutoffs, checks, attempts):
    allowed = {entry['case'] for entry in entries}
    completed = {}
    saved = list(rows(checks))
    for file in sorted(attempts.glob('*/SEALED.json')):
        outcome = load(file)
        case = outcome['case']
        require(case in allowed and case not in completed, 'Duplicate or unexpected completed case')
        require(file.parent.name.startswith(case + '-') and ROOT / outcome['attempt'] == file.parent and
                outcome['cap_seconds'] == budget, 'Completed case differs from its attempt or cap')
        if outcome['native_status'] != 'ERROR':
            require(tuple(row['seconds'] for row in outcome['evaluations']) == cutoffs,
                    'Completed case differs from the cutoff schedule')
        for spec in outcome['files']:
            local_file(spec, file.parent)
        completed[case] = outcome
        print(f'skip finished {case}', flush=True)
    require(all(completed.get(outcome['case']) == outcome for outcome in saved),
            'Checkpoint and sealed case receipts disagree')
    if len(completed) != len(saved):
        append_checkpoint(checks, completed.values())
    return completed


def progress(entries, budget, completed, active):
    running = {}
    for tag, item in active.items():
        native = artifact(item.directory, '')
        report = load(native) if native.exists() else {}
        best = next(rows(artifact(item.directory, '.texts.jsonl')), None)
        running[tag] = dict(attempt=str(item.directory.relative_to(ROOT)), pid=item.native.pid,
                            awake_seconds=awake() - item.start, expanded=report.get('expanded'),
                            certificates=report.get('distinct_texts'),
                            best_retained_S=best['witness']['S_unknown_mean'] if best else None)
    snapshot = dict(utc=utc(), free_bytes=free_disk(), budget_seconds=budget,
                    finished=[completed[tag] for tag in (row['case'] for row in entries) if tag in completed],
                    running=running, remaining=[row['case'] for row in entries
                                                if row['case'] not in completed and row['case'] not in active])
    write(JOB / 'PROGRESS.json', snapshot)
    return snapshot


def run(entries, budget, cutoffs, input_seal, workers):
    attempts, checks = JOB / 'attempts', JOB / 'CHECKPOINT.jsonl'
    attempts.mkdir(exist_ok=True)
    completed = read_checkpoints(entries, budget, cutoffs, checks, attempts)
    pending = iter(row for row in entries if row['case'] not in completed)
    active = {}
    stop_signals = {signal.SIGTERM, signal.SIGINT}
    progress(entries, budget, completed, active)
    last = awake()
    try:
        while len(completed) < len(entries):
            free_disk()
            changed = False
            for tag, item in tuple(active.items()):
                item.capture(cutoffs[:-1])
                if item.native.poll() is None and awake() - item.start < budget + WATCHDOG_GRACE:
                    continue
                completed[tag] = finish(item, budget, cutoffs)
                append_checkpoint(checks, completed.values())
                del active[tag]
                changed = True
            while len(active) < workers and (entry := next(pending, None)) is not None:
                tag = entry['case']
                attempt = attempts / f'{tag}-{time.time_ns()}'
                old_mask = signal.pthread_sigmask(signal.SIG_BLOCK, stop_signals)
                try:
                    active[tag] = launch(entry, budget, attempt)
                finally:
                    signal.pthread_sigmask(signal.SIG_SETMASK, old_mask)
                changed = True
            if changed or awake() - last >= HEARTBEAT_SECONDS:
                progress(entries, budget, completed, active)
                last = awake()
            if active:
                time.sleep(1)
    finally:
        for item in active.values():
            if item.native.poll() is None:
                with contextlib.suppress(ProcessLookupError):
                    item.native.kill()
        for item in active.values():
            item.native.wait()
            print(f'reaped interrupted {item.case["case"]} pid={item.native.pid}', flush=True)
    result = progress(entries, budget, completed, active)
    seal = JOB / 'JOB_SEALED_OUTPUTS.json'
    if not seal.exists():
        write(seal, dict(input_seal=input_seal, run_freeze=pin(FREEZE), no_answers_opened=True,
                         cutoffs_seconds=list(cutoffs), case_seals=[
                             dict(case=entry['case'], endpoint=completed[entry['case']]['native_status'],
                                  file=pin(ROOT / completed[entry['case']]['attempt'] / 'SEALED.json'))
                             for entry in entries]))
    write(JOB / 'RESULT.json', dict(result, status='complete', sealed_outputs=pin(seal)))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--verify-only', action='store_true')
    parser.add_argument('--revealed-dev', action='store_true')
    args = parser.parse_args()
    workers = int(os.environ.get('LONGJOB_WORKERS', '2'))
    require(1 <= workers <= (1 if args.revealed_dev else 2), 'Invalid LONGJOB_WORKERS')
    free_disk()
    config = configuration(args.revealed_dev)
    if args.verify_only:
        print(f'Verified {len(config[0])} packets and five pinned runtime assets.', flush=True)
        return
    own_environment(JOB)
    with (JOB / 'LOCK').open('a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        signal.signal(signal.SIGTERM, interrupt)
        signal.signal(signal.SIGINT, interrupt)
        run(*config, workers)


if __name__ == '__main__':
    main()
