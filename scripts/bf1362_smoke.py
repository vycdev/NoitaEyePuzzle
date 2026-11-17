"""Exercise real development puzzle components and coordinator restart semantics."""
import importlib.util
import json
import os
from pathlib import Path
import shutil
import signal
import subprocess
import time

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('bf1362_job', ROOT/'scripts/bf1362_job.py')
job = importlib.util.module_from_spec(spec)
spec.loader.exec_module(job)
R = job.RECEIPTS
scratch = job.SMOKE_ROOT
source = Path('/Users/vycdev/code/NoitaEyePuzzle-lane2')


def check_clock(stage):
    elapsed = (job.dt.datetime.now(job.dt.timezone.utc)-job.dt.datetime.fromisoformat('2026-11-17T08:24:35+00:00')).total_seconds()
    assert elapsed < 9000, 'TASK_AWAKE_LIMIT'
    print(json.dumps(dict(stage=stage, utc=job.utc(), elapsed_awake_seconds=elapsed)), flush=True)


def main():
    check_clock('smoke_before')
    assert not scratch.exists(), 'PRESERVE_PRIOR_SMOKE_FOR_REVIEW'
    scratch.mkdir(parents=True)
    (ROOT/'generated/bf1362/.gitignore').write_text('*\n')
    stage0 = job.read(R/'STAGE0.json')
    records = [p for p in stage0['runtime_pins'] if '/inputs/' not in p['path']]
    records += job.read(ROOT/job.B/'RUN_FREEZE.json')['source_pins']
    seen = set()
    for record in records:
        rel = record['path']
        if rel in seen:
            continue
        seen.add(rel)
        job.verify(ROOT, record)
        dest = scratch/rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(ROOT/rel, dest)
    dev = job.read(ROOT/job.B/'STAGE0.json')['pools']['EN_a']['input']
    assert job.pin(source, dev['path']) == dev
    for tag in ('SMOKE_A', 'SMOKE_B'):
        dest = scratch/job.G/f'inputs/{tag}.json'
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source/dev['path'], dest)
    env = os.environ.copy()
    env.update(LONGJOB_WORKERS='1', PYTHONDONTWRITEBYTECODE='1')
    env.update({name:'1' for name in job.THREAD_VARS})
    command = [job.PY, '-B', 'scripts/bf1362_job.py', '--resume', '--smoke']
    logs = ROOT/'generated/bf1362/smoke'
    processes = []

    def launch(label):
        stream = (logs/f'{label}.log').open('wb')
        process = subprocess.Popen(command, cwd=ROOT, env=env, stdout=stream, stderr=stream)
        processes.append((process, stream))
        return process

    progress = scratch/job.JOB/'PROGRESS.json'
    checkpoint = scratch/job.JOB/'CHECKPOINT.json'
    try:
        first = launch('first')
        deadline = time.monotonic()+300
        while True:
            assert first.poll() is None, ('FIRST_RUN_EARLY_EXIT', first.returncode)
            if progress.exists():
                p = job.read(progress)
                if p['done'] == ['SMOKE_A'] and p['running'] == ['SMOKE_B']:
                    break
            assert time.monotonic()<deadline, 'SMOKE_CHECKPOINT_TIMEOUT'
            time.sleep(2)
        first_state = job.read(checkpoint)
        a_before = first_state['cases']['SMOKE_A']
        assert len(a_before['attempts']) == 1
        a_output_before = job.pin(scratch, a_before['output']['path'])
        soft = scratch/job.G/'outputs/fresh_SMOKE_A_pool0.soft.npz'
        assert soft.exists(), 'REAL_SOFT_CHECKPOINT_MISSING'
        time.sleep(6)
        first.send_signal(signal.SIGKILL)
        rc1 = first.wait(timeout=20)
        stopped = job.read(checkpoint)
        assert rc1 == -9 and stopped['status'] == 'running'
        assert stopped['cases']['SMOKE_B']['status'] == 'running'
        job.write(R/'SMOKE_CHECKPOINT.json', dict(stage='interrupted_after_first_completed', utc=job.utc(),
                   checkpoint=job.pin(scratch, checkpoint.relative_to(scratch)),
                   progress=job.pin(scratch, progress.relative_to(scratch)), returncode=rc1))
        check_clock('smoke_resume_before')
        second = launch('second')
        rc2 = second.wait(timeout=300)
        assert rc2 == 0, ('SECOND_RUN_FAILED', rc2)
        completed = job.read(checkpoint)
        assert completed['cases']['SMOKE_A'] == a_before, 'FINISHED_WORK_CHANGED'
        assert job.pin(scratch, a_before['output']['path']) == a_output_before
        b = completed['cases']['SMOKE_B']
        assert len(b['attempts']) == 2 and b['status'] == 'done'
        assert b['attempts'][0]['status'] == 'interrupted'
        assert b['attempts'][0]['worker_receipt']['reason'] == 'parent_ended'
        assert b['attempts'][0]['worker_receipt']['worker_reaped']
        assert b['attempts'][0]['archived_paths'], 'PARTIAL_OUTPUTS_NOT_ARCHIVED'
        third = launch('third')
        assert third.wait(timeout=20) == 0
        assert job.read(checkpoint)['cases'] == completed['cases'], 'COMPLETED_WORK_REPEATED'
        # Check both launch guards without starting any extra worker.
        original_disk_usage = job.shutil.disk_usage
        try:
            job.shutil.disk_usage = lambda _: type('Disk', (), {'free':6*1024**3-1})()
            try:
                job.ensure_disk(ROOT)
            except RuntimeError:
                refused = True
            else:
                raise AssertionError('LOW_DISK_NOT_REFUSED')
        finally:
            job.shutil.disk_usage = original_disk_usage
        old_workers = os.environ.get('LONGJOB_WORKERS')
        try:
            os.environ['LONGJOB_WORKERS'] = '3'
            try:
                job.workers_from_env()
            except ValueError:
                worker_guard = True
            else:
                raise AssertionError('WORKER_LIMIT_NOT_ENFORCED')
        finally:
            if old_workers is None:
                os.environ.pop('LONGJOB_WORKERS', None)
            else:
                os.environ['LONGJOB_WORKERS'] = old_workers
        result = job.read(scratch/job.JOB/'RESULT.json')
        assert result['all_cases_sealed'] and result['grading_performed'] is False
        job.write(R/'SMOKE.json', dict(status='PASS', checkpoint_utc=job.utc(),
            development_input=dev, development_only=True, fresh_cases_started=0, answers_opened=0,
            pipeline='Unchanged frozen45s solve, two-step bank builder,3s recombination,45s warm polish; coordinator125s cap. Same EN_a input for both logical smoke cases; no fresh input in smoke copy.',
            returncodes=[rc1, rc2, third.returncode], completed_case_unchanged=True,
            completed_third_restart_no_new_attempts=True, interrupted_case_restarted_from_seed=True,
            abrupt_coordinator_kill_guardian_reaped_worker=True,
            low_disk_refused=refused, workers_above_two_refused=worker_guard,
            wrapper=job.pin(ROOT, 'scripts/bf1362_job.py'),
            real_soft_checkpoint=job.pin(scratch, soft.relative_to(scratch)),
            progress=job.pin(scratch, progress.relative_to(scratch)),
            checkpoint=job.pin(scratch, checkpoint.relative_to(scratch)),
            result=job.pin(scratch, job.JOB/'RESULT.json'), cases=result['cases']))
        check_clock('smoke_after')
        print('SMOKE PASS: first case preserved, second interrupted/restarted, all-done restart launches none.', flush=True)
    finally:
        for process, stream in processes:
            if process.poll() is None:
                process.terminate()
                try:
                    process.wait(timeout=20)
                except subprocess.TimeoutExpired:
                    process.kill()
                    process.wait()
            stream.close()


if __name__ == '__main__':
    main()
