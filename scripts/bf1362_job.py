"""Resumable, ungraded BANK2 synthetic puzzle job. Fresh commands stay frozen.

Production: python -B scripts/bf1362_job.py --resume
Development-only lifecycle test: python -B scripts/bf1362_smoke.py
No answer file or candidate plaintext is read by the coordinator.
"""
import argparse
import datetime as dt
import fcntl
import hashlib
import json
import os
from pathlib import Path
import shlex
import shutil
import signal
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
PY = '/Users/vycdev/eyeloop/venv/bin/python'
RECEIPTS = ROOT / 'results/bank2fresh_1362_20261117'
B = Path('results/bank2_1358_20261117')
G = Path('generated/b2_1358')
JOB = Path('results/bank2_fresh_1362/generated')
SMOKE_ROOT = ROOT / 'generated/bf1362/smoke/repo'
TAGS = ('EN_b', 'FI_b', 'EN_c', 'FI_c', 'gate_null')
THREAD_VARS = ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS',
               'VECLIB_MAXIMUM_THREADS', 'NUMEXPR_NUM_THREADS', 'BLIS_NUM_THREADS',
               'RAYON_NUM_THREADS', 'UV_THREADPOOL_SIZE')


def utc():
    return dt.datetime.now(dt.timezone.utc).isoformat()


def read(path):
    return json.loads(path.read_text())


def write(path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_name(path.name + '.tmp')
    with temp.open('w') as stream:
        json.dump(obj, stream, indent=2, sort_keys=True, allow_nan=False)
        stream.write('\n')
        stream.flush()
        os.fsync(stream.fileno())
    os.replace(temp, path)


def pin(root, rel):
    path = root / rel
    assert 'answers' not in path.parts, 'NO_ANSWER_ACCESS'
    digest = hashlib.sha256()
    with path.open('rb') as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b''):
            digest.update(chunk)
    return dict(path=str(rel), bytes=path.stat().st_size, sha256=digest.hexdigest())


def verify(root, record):
    assert pin(root, record['path']) == record, ('PIN_MISMATCH', record['path'])


def ensure_disk(root):
    free = shutil.disk_usage(root).free
    if free < 6 * 1024**3:
        raise RuntimeError(f'DISK_BELOW_6_GIB: {free}')
    return free


def workers_from_env():
    value = int(os.environ.get('LONGJOB_WORKERS', '2'))
    if not 1 <= value <= 2:
        raise ValueError('LONGJOB_WORKERS must be 1 or 2')
    return value


def sealed(root, tag):
    path = root / B / f'FRESH_SEALED_{tag}.json'
    if not path.exists():
        return None
    metadata = read(path)  # Input-side seal metadata, never the candidate contents.
    assert metadata['tag'] == tag and metadata['answer_not_opened'] is True
    output = metadata['output']
    assert output['path'] == str(G / f'outputs/fresh_{tag}.json')
    for record in [output, *metadata['components'], metadata['bank']['bank']]:
        assert Path(record['path']).is_relative_to(G)
        verify(root, record)
    return dict(output=output, seal=pin(root, path.relative_to(root)))


def archive_interrupted(root, tag, number):
    # Only exact case-owned paths; preserve partial data instead of overwriting it.
    target = root / 'generated/bf1362/interrupted' / tag / f'attempt{number}'
    paths = []
    output_dir = root / G / 'outputs'
    for path in output_dir.iterdir() if output_dir.exists() else ():
        if path.name == f'fresh_{tag}.json' or path.name.startswith(f'fresh_{tag}_') or path.name.startswith(f'fresh_{tag}.'):
            paths.append(path)
    for name in (f'{tag}.in', f'{tag}.pool'):
        paths.append(root / G / 'inputs' / name)
    for suffix in ('bank', 'json'):
        paths.append(root / G / 'banks' / f'{tag}_d2_deg.{suffix}')
    paths += [root / B / f'FRESH_TASK_CLOCK_{tag}.json']
    moved = []
    for path in paths:
        if not path.exists():
            continue
        dest = target / path.relative_to(root)
        dest.parent.mkdir(parents=True, exist_ok=True)
        assert not dest.exists(), ('ARCHIVE_EXISTS', dest)
        path.rename(dest)
        moved.append(str(dest.relative_to(root)))
    return moved


def stop_child(item, grace=1.5):
    process = item['process']
    # A new session contains only this launched worker and its numerical helpers.
    try:
        os.killpg(process.pid, signal.SIGTERM)
    except ProcessLookupError:
        pass
    try:
        process.wait(timeout=grace)
    except subprocess.TimeoutExpired:
        pass
    try:
        os.killpg(process.pid, signal.SIGKILL)
    except ProcessLookupError:
        pass
    process.wait()


def supervise(tag, parent_pid, summary_rel, smoke=False):
    """An idle guardian reaps the frozen worker even if the coordinator crashes.

    The inherited coordinator lock prevents a new attempt until cleanup finishes.
    Guardians do no numerical work; there are at most two numerical worker slots.
    """
    root = SMOKE_ROOT if smoke else ROOT
    if smoke:
        assert tag in ('SMOKE_A', 'SMOKE_B')
        command = [PY, '-B', str(Path(__file__)), '--smoke-child', tag]
        cap = 125
    else:
        assert tag in TAGS
        handoff = read(root / B / 'FRESH_HANDOFF.json')
        command = shlex.split(handoff['full_commands'][tag])
        assert command == [PY, '-B', 'scripts/b2_1358_fresh.py', 'worker', tag, '--new-authorized-task-clock']
        cap = 6205
    summary = Path(summary_rel)
    assert summary.is_relative_to(JOB) and '..' not in summary.parts
    stopping = []
    for signum in (signal.SIGINT, signal.SIGTERM, signal.SIGHUP):
        signal.signal(signum, lambda number, _frame: stopping.append(number))
    ensure_disk(root)
    start = time.monotonic()
    process = subprocess.Popen(command, cwd=root, start_new_session=True)
    reason = 'worker_exit'
    try:
        while process.poll() is None:
            if stopping or os.getppid() != parent_pid or time.monotonic()-start >= cap:
                reason = 'signal' if stopping else ('parent_ended' if os.getppid() != parent_pid else 'outer_cap')
                stop_child(dict(process=process), grace=0.5)
                break
            time.sleep(0.5)
    finally:
        if process.poll() is None:
            stop_child(dict(process=process), grace=0.5)
        process.wait()
        write(root / summary, dict(tag=tag, command=command, worker_pid=process.pid,
            returncode=process.returncode, wall_seconds=time.monotonic()-start,
            ended_utc=utc(), reason=reason, worker_reaped=True))
    return process.returncode if process.returncode >= 0 else 128-process.returncode


def run_job(smoke=False):
    root = SMOKE_ROOT if smoke else ROOT
    job = root / JOB
    job.mkdir(parents=True, exist_ok=True)
    lock = (job / 'LOCK').open('a')
    lock_deadline = time.monotonic()+15
    while True:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            break
        except BlockingIOError:
            if time.monotonic() >= lock_deadline:
                raise RuntimeError('COORDINATOR_OR_GUARDIAN_ALREADY_RUNNING')
            time.sleep(1)
    workers = workers_from_env()
    if smoke:
        specs = [dict(tag=tag, cap=125, command=[PY, '-B', str(Path(__file__)), '--smoke-child', tag])
                 for tag in ('SMOKE_A', 'SMOKE_B')]
    else:
        receipt = read(RECEIPTS / 'STAGE0.json')
        assert receipt['status'] == 'PASS'
        for record in receipt['runtime_pins']:
            verify(root, record)
        handoff = read(root / B / 'FRESH_HANDOFF.json')
        assert tuple(c['tag'] for c in handoff['cases']) == TAGS
        assert handoff['per_case_budget']['outer_cap_seconds'] == 6205
        specs = [dict(tag=tag, cap=6205, command=shlex.split(handoff['full_commands'][tag])) for tag in TAGS]
        for spec in specs:
            assert spec['command'] == [PY, '-B', 'scripts/b2_1358_fresh.py', 'worker', spec['tag'], '--new-authorized-task-clock']
    state_path = job / 'CHECKPOINT.json'
    state = read(state_path) if state_path.exists() else dict(
        name='bank2_fresh_1362', mode='smoke' if smoke else 'fresh', created_utc=utc(),
        cases={s['tag']: dict(status='pending', attempts=[]) for s in specs})
    assert state['mode'] == ('smoke' if smoke else 'fresh')
    assert set(state['cases']) == {s['tag'] for s in specs}
    live = {}
    stopping = []

    def on_signal(signum, _frame):
        stopping.append(signum)

    for signum in (signal.SIGINT, signal.SIGTERM, signal.SIGHUP):
        signal.signal(signum, on_signal)

    def checkpoint(status):
        now = time.monotonic()
        for tag, item in live.items():
            state['cases'][tag]['attempts'][-1]['wall_seconds'] = now - item['start']
        state.update(updated_utc=utc(), status=status, workers=workers)
        write(state_path, state)
        rows = state['cases']
        write(job / 'PROGRESS.json', dict(
            name=state['name'], mode=state['mode'], updated_utc=state['updated_utc'], status=status,
            done=[t for t, c in rows.items() if c['status'] == 'done'],
            running=[t for t, c in rows.items() if c['status'] == 'running'],
            pending=[t for t, c in rows.items() if c['status'] in ('pending', 'interrupted', 'waiting_disk')],
            failed=[t for t, c in rows.items() if c['status'] in ('failed', 'timed_out')],
            cases=rows, answer_files_opened=0))

    # Recover seals before classifying stale work. A sealed case is never rerun.
    for spec in specs:
        tag = spec['tag']
        case = state['cases'][tag]
        seal = sealed(root, tag)
        if seal:
            if case['status'] != 'done':
                case.update(status='done', recovered_existing_seal=True, **seal)
                if case['attempts']:
                    case['attempts'][-1].update(status='sealed_after_restart', returncode=case['attempts'][-1].get('returncode'))
            else:
                assert case['output'] == seal['output'] and case['seal'] == seal['seal']
        elif case['status'] == 'done':
            raise RuntimeError(('FINISHED_SEAL_MISSING', tag))
        elif case['status'] == 'running':
            attempt = case['attempts'][-1]
            summary = root / attempt['guarded_child_summary']
            if summary.exists():
                worker_receipt = read(summary)
                attempt.update(worker_receipt=worker_receipt, wall_seconds=worker_receipt['wall_seconds'],
                               returncode=worker_receipt['returncode'], ended_utc=worker_receipt['ended_utc'])
            attempt.update(status='interrupted', interruption='previous_coordinator_ended', observed_utc=utc())
            case['status'] = 'interrupted'
        if case['status'] == 'interrupted':
            attempt = case['attempts'][-1]
            if 'archived_paths' not in attempt:
                attempt['archived_paths'] = archive_interrupted(root, tag, len(case['attempts']))
    checkpoint('running')
    last_checkpoint = time.monotonic()
    error = None
    try:
        while True:
            for tag, item in list(live.items()):
                process = item['process']
                timed_out = time.monotonic() - item['start'] >= item['spec']['cap']
                if timed_out and process.poll() is None:
                    stop_child(item)
                if process.poll() is None:
                    continue
                process.wait()
                item['stream'].close()
                case = state['cases'][tag]
                attempt = case['attempts'][-1]
                attempt.update(returncode=process.returncode, ended_utc=utc(), wall_seconds=time.monotonic()-item['start'])
                summary = root / attempt['guarded_child_summary']
                if summary.exists():
                    attempt['worker_receipt'] = read(summary)
                seal = sealed(root, tag)
                if seal:
                    case.update(status='done', **seal)
                else:
                    case['status'] = 'timed_out' if timed_out else 'failed'
                attempt['status'] = case['status']
                del live[tag]
                checkpoint('running')
            if stopping:
                break
            for spec in specs:
                if len(live) >= workers:
                    break
                tag = spec['tag']
                case = state['cases'][tag]
                if case['status'] not in ('pending', 'interrupted', 'waiting_disk'):
                    continue
                try:
                    free = ensure_disk(root)
                except RuntimeError as exc:
                    case.update(status='waiting_disk', launch_refusal=str(exc))
                    checkpoint('waiting_disk')
                    continue
                attempt = dict(number=len(case['attempts'])+1, started_utc=utc(), wall_seconds=0,
                               returncode=None, command=spec['command'], free_bytes_at_launch=free,
                               outer_cap_seconds=spec['cap'], status='running')
                summary_rel = JOB / f'{tag}.attempt{attempt["number"]}.child.json'
                attempt['guarded_child_summary'] = str(summary_rel)
                case['attempts'].append(attempt)
                case['status'] = 'running'
                # Persist the launch intent before starting a process (crash-safe).
                checkpoint('running')
                stream = (job / f'{tag}.attempt{attempt["number"]}.log').open('ab')
                environment = os.environ.copy()
                environment.update({key: '1' for key in THREAD_VARS})
                environment['PYTHONDONTWRITEBYTECODE'] = '1'
                guardian = [PY, '-B', str(Path(__file__)), '--supervise-tag', tag,
                            '--parent-pid', str(os.getpid()), '--child-summary', str(summary_rel)]
                if smoke:
                    guardian.append('--smoke')
                process = subprocess.Popen(guardian, cwd=root, env=environment,
                                           stdout=stream, stderr=stream, start_new_session=True,
                                           pass_fds=(lock.fileno(),))
                live[tag] = dict(process=process, stream=stream, start=time.monotonic(), spec=spec)
                attempt['pid'] = process.pid
                checkpoint('running')
            active = [c for c in state['cases'].values() if c['status'] in ('pending', 'running', 'interrupted', 'waiting_disk')]
            if not active:
                break
            if time.monotonic() - last_checkpoint >= 10:
                checkpoint('running' if live else 'waiting_disk')
                last_checkpoint = time.monotonic()
            time.sleep(1 if live else 30)
    except BaseException as exc:
        error = repr(exc)
        state['error'] = error
        raise
    finally:
        for tag, item in live.items():
            stop_child(item)
            item['stream'].close()
            attempt = state['cases'][tag]['attempts'][-1]
            attempt.update(status='interrupted', interruption='signal' if stopping else 'coordinator_error',
                           signal=stopping[0] if stopping else None, returncode=item['process'].returncode,
                           ended_utc=utc(), wall_seconds=time.monotonic()-item['start'])
            summary = root / attempt['guarded_child_summary']
            if summary.exists():
                attempt['worker_receipt'] = read(summary)
            state['cases'][tag]['status'] = 'interrupted'
        live.clear()
        final_status = 'interrupted' if stopping or error else 'complete'
        checkpoint(final_status)
        if final_status == 'complete':
            write(job / 'RESULT.json', dict(name=state['name'], mode=state['mode'], completed_utc=utc(),
                all_cases_sealed=all(c['status'] == 'done' for c in state['cases'].values()),
                cases=[dict(tag=tag, status=case['status'], sealed_output=case.get('output'),
                            seal=case.get('seal'), returncode=case['attempts'][-1].get('returncode') if case['attempts'] else None,
                            wall_seconds=case['attempts'][-1].get('wall_seconds') if case['attempts'] else None,
                            total_attempt_wall_seconds=sum(a['wall_seconds'] for a in case['attempts']),
                            attempts=case['attempts']) for tag, case in state['cases'].items()],
                answers_opened=0, grading_performed=False))
        lock.close()
    return 128 + stopping[0] if stopping else (0 if all(c['status'] == 'done' for c in state['cases'].values()) else 1)


def smoke_child(tag):
    """Tiny development pipeline using the unchanged frozen puzzle components."""
    assert Path.cwd().resolve() == SMOKE_ROOT and tag in ('SMOKE_A', 'SMOKE_B')
    sys.path.insert(0, str(SMOKE_ROOT / 'scripts'))
    import b2_1358_common as common
    from b2_1358_run import assert_freeze, solver_functions
    from b2_1358_stages import build_bank
    common.START = dt.datetime.now(dt.timezone.utc)
    common.priority()
    assert_freeze()
    p = common.read(common.G / f'inputs/{tag}.json')
    common.native_input(p, common.G / f'inputs/{tag}.in')
    solve = solver_functions()
    seed = 1362001 if tag == 'SMOKE_A' else 1362002
    pool = common.G / f'outputs/fresh_{tag}_pool0.json'
    os.environ['TT1298_STARTED_MONO'] = str(time.monotonic())
    solve(common.G / f'inputs/{tag}.json', pool, 45, seed)
    key = common.read(pool)['key']
    (common.G / f'inputs/{tag}.pool').write_text(' '.join(map(str, [6]+[v for _ in range(6) for row in key['T'] for v in row]))+'\n')
    bank = build_bank(tag, 2, 1)
    stem = common.G / f'outputs/fresh_{tag}'
    common.run([common.G/'recombine', common.G/f'inputs/{tag}.in', common.G/'lm_en.bin',
                common.G/f'inputs/{tag}.pool', stem, 3, seed, str(stem)+'.receipt.json',
                common.G/f'banks/{tag}_d2_deg.bank'], 'smoke_ascent', timeout=23)
    top = Path(str(stem)+'_top0.json')
    common.write(top, common.parse(str(stem)+'_top0.native'))
    output = Path(str(stem)+'.json')
    os.environ['TT1298_STARTED_MONO'] = str(time.monotonic())
    solve(common.G/f'inputs/{tag}.json', output, 45, seed+1, top)
    common.dump('FRESH_SEALED_'+tag, dict(tag=tag, answer_not_opened=True, smoke_only=True,
        output=common.pin(output), components=[common.pin(pool), common.pin(top)], bank=bank))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--resume', action='store_true')
    parser.add_argument('--smoke', action='store_true')
    parser.add_argument('--smoke-child', choices=('SMOKE_A', 'SMOKE_B'))
    parser.add_argument('--supervise-tag')
    parser.add_argument('--parent-pid', type=int)
    parser.add_argument('--child-summary')
    args = parser.parse_args()
    if args.supervise_tag:
        assert args.parent_pid and args.child_summary
        raise SystemExit(supervise(args.supervise_tag, args.parent_pid, args.child_summary, args.smoke))
    elif args.smoke_child:
        smoke_child(args.smoke_child)
    elif args.resume:
        raise SystemExit(run_job(args.smoke))
    else:
        parser.error('--resume required')
