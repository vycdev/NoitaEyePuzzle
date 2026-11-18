"""Interrupt and resume the one-worker runner on two revealed Noita practice packets."""
import os
from pathlib import Path
import shutil
import signal
import subprocess
import sys
import time

from fg1412_common import (
    BULK, INTAKE, JOB, RECEIPTS, ROOT, UPSTREAM, awake, load, pin, require,
    stage_receipt, verify_pin, write,
)
from fg1412_job import FREEZE
from fg1412_pack import copy_pinned_files


class Driver:
    def __init__(self, root, log):
        self.log = log
        with log.open('w') as stream:
            self.process = subprocess.Popen([sys.executable, '-B', 'scripts/fg1412_job.py', '--revealed-dev'],
                cwd=root, env=dict(os.environ, LONGJOB_WORKERS='1'), stdout=stream,
                stderr=subprocess.STDOUT, start_new_session=True)

    def stop(self):
        if self.process.poll() is None:
            self.process.terminate()
        try:
            return self.process.wait(timeout=15)
        except subprocess.TimeoutExpired:
            os.killpg(self.process.pid, signal.SIGKILL)
            self.process.wait()
            raise


def main():
    start = awake()
    remaining = stage_receipt('STAGE2_START')
    require(remaining > 400, 'Insufficient awake time for two 120-second practice calls')
    scratch = BULK / 'dev_smoke'
    tree = scratch / 'tree'
    tree.mkdir(parents=True)
    job = tree / JOB.relative_to(ROOT)
    packets = tree / INTAKE.relative_to(ROOT) / 'packets'
    packets.mkdir(parents=True)
    freeze = load(FREEZE)
    copy_pinned_files(tree, [pin(FREEZE), *freeze['code']])
    # Hard-link read-only frozen tables within the task tree. No practice answer is exported.
    for spec in freeze['assets']:
        source = ROOT / verify_pin(spec)['path']
        target = tree / spec['path']
        target.parent.mkdir(parents=True, exist_ok=True)
        os.link(source, target)
    previous = load(UPSTREAM / 'PLAN.json')
    tags = ('fresh0_en', '1389_en0')
    dev = []
    for case in tags:
        entry, = [row for row in previous['cases'] if row['case'] == case]
        target = packets / f'{case}.txt'
        shutil.copyfile(ROOT / verify_pin(entry['input'])['path'], target)
        verify_pin(entry['input'], target)
        dev.append(dict(entry, input=dict(entry['input'], path=str(target.relative_to(tree)))))
    write(tree / RECEIPTS.relative_to(ROOT) / 'DEV_PLAN.json', dict(rows=dev, scope='revealed practice'))
    before = Driver(tree, scratch / 'before.log')
    try:
        deadline = awake() + 155
        progress_path = job / 'PROGRESS.json'
        while awake() < deadline and before.process.poll() is None:
            snapshot = load(progress_path) if progress_path.exists() else {}
            active = snapshot.get('running', {}).get(tags[1])
            if active and (tree / active['attempt'] / 'native.json').is_file():
                break
            time.sleep(.5)
        else:
            raise RuntimeError('First attempt did not reach the second revealed practice case')
        completed, = snapshot['finished']
        require(completed['case'] == tags[0] and len(snapshot['running']) == 1, 'Unexpected one-worker checkpoint')
        first_seal = tree / completed['attempt'] / 'SEALED.json'
        original_bytes = first_seal.read_bytes()
        original = pin(first_seal)
        interrupted = before.stop()
        require(interrupted == 128 + signal.SIGTERM and
                f'reaped interrupted {tags[1]} pid={active["pid"]}' in before.log.read_text() and
                not (tree / active['attempt'] / 'SEALED.json').exists(), 'Interrupted native child was not reaped')
    finally:
        before.stop()
    after = Driver(tree, scratch / 'after.log')
    try:
        require(after.process.wait(timeout=155) == 0, 'Resumed wrapper returned an error')
    finally:
        after.stop()
    result = load(job / 'RESULT.json')
    output_seal = load(job / 'JOB_SEALED_OUTPUTS.json')
    finished = result['finished']
    verify_pin(original, first_seal)
    require(first_seal.read_bytes() == original_bytes and f'skip finished {tags[0]}' in after.log.read_text() and
            f'launch {tags[0]}' not in after.log.read_text(), 'Resume changed or reran the first receipt')
    require(result['status'] == 'complete' and [row['case'] for row in finished] == list(tags) and
            finished[0] == completed and all(row['native_status'] != 'ERROR' for row in finished) and
            finished[1]['attempt'] != active['attempt'] and output_seal['no_answers_opened'],
            'Resumed output seal or fresh second attempt failed')
    stage_receipt('STAGE2_SMOKE', status='PASS', worker_slots=1, case_budget=120,
                  elapsed_seconds=awake()-start, interrupted_exit=interrupted, reaped_pid=active['pid'],
                  first_receipt_before=original, first_receipt_after=pin(first_seal), byte_identical=True,
                  interrupted_attempt=active['attempt'], resumed_attempt=finished[1]['attempt'],
                  outputs=pin(job / 'JOB_SEALED_OUTPUTS.json'), result=pin(job / 'RESULT.json'),
                  logs=[pin(before.log), pin(after.log)],
                  endpoints=[dict(case=row['case'], status=row['native_status'], certificates=row['certificates'],
                           r2_at_120=row['evaluations'][-1]['r2']) for row in finished])


if __name__ == '__main__':
    main()
