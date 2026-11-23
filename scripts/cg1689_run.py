"""Freeze, meter, and evaluate the step 1689 W4 practice trials."""

import ctypes
from importlib.metadata import version
import os
from pathlib import Path
import resource
import shutil
import subprocess
import sys
from time import process_time, sleep

from cg1689_packets import grade, input_specs, opened_key, validate_packet, verified
from fm1577_common import GIB, PYTHON, ROOT, awake, read, utc, write
from gp1581_runtime import pin
from wd1579_run import resident

WORK = ROOT / 'generated/core31_1689'
OUT = ROOT / 'results/core31_1689_20261123'
SCRIPT = ROOT / 'scripts/cg1689_worker.py'
DISK_FLOOR = 6 * GIB
ARM_SECONDS = 1500
STAGE_CAPS = {2: 1800, 3: 3600, 4: 3000}
CPU_START = process_time()


def hard_stop():
    start = read(OUT / 'START.json')
    return start['start_awake'] + start['hard_awake_seconds']


def disk_check():
    free = shutil.disk_usage(WORK).free
    if free < DISK_FLOOR:
        raise OSError(f'{free:,} bytes free, below the 6 GiB disk floor')
    return free


def note(name, status, **fields):
    now = awake()
    record = dict(status=status, utc=utc(), awake=now,
                  elapsed_awake_seconds=now - read(OUT / 'START.json')['start_awake'],
                  remaining_awake_seconds=hard_stop() - now, **fields)
    write(OUT / f'{name}.json', record)
    print(f"{name} {status} {record['elapsed_awake_seconds']:.2f}s", flush=True)
    return record


def begin(stage):
    path = OUT / f'STAGE{stage}_START.json'
    if path.exists():
        stop = read(path)['deadline_awake']
        disk_check()
    else:
        stop = min(hard_stop() - 90, awake() + STAGE_CAPS[stage])
        note(f'STAGE{stage}_START', 'RUNNING', deadline_awake=stop, disk_free_bytes=disk_check())
    if awake() >= stop:
        raise TimeoutError(f'Stage {stage} awake limit reached')
    return stop


def environment():
    for key in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS',
                'VECLIB_MAXIMUM_THREADS', 'NUMEXPR_NUM_THREADS', 'BLIS_NUM_THREADS'):
        os.environ[key] = '1'
    for key in ('TMPDIR', 'TMP', 'TEMP'):
        os.environ[key] = str(WORK / 'tmp')
    for key in ('XDG_CACHE_HOME', 'PYTHONPYCACHEPREFIX', 'CLANG_MODULE_CACHE_PATH'):
        os.environ[key] = str(WORK / 'cache')
    os.environ['PYTHONDONTWRITEBYTECODE'] = '1'


def worker(tag, mode, stop, *args):
    disk = disk_check()
    output, log = (WORK / f'{tag}.{ext}' for ext in ('json', 'log'))
    assert not output.exists() and not log.exists(), tag
    began, stamp = awake(), utc()
    if began >= stop:
        raise TimeoutError(f'No stage time remained to launch {tag}')
    cmd = [PYTHON, '-B', SCRIPT, mode, output, stop, *args]
    watchdog, usage, rss = None, None, 0
    with log.open('x') as log_stream:
        child = subprocess.Popen(list(map(str, cmd)), cwd=ROOT, stdout=log_stream,
                                 stderr=subprocess.STDOUT)
    try:
        next_disk = began + 5
        while True:
            pid, state, usage = os.wait4(child.pid, os.WNOHANG)
            if pid:
                break
            now = awake()
            rss = max(rss, resident(child.pid))
            if now >= stop:
                watchdog = 'TIME_CAP'
            elif now >= next_disk:
                if shutil.disk_usage(WORK).free < DISK_FLOOR:
                    watchdog = 'DISK_FLOOR'
                next_disk = now + 5
            if watchdog:
                child.kill()
                _, state, usage = os.wait4(child.pid, 0)
                break
            sleep(min(0.5, max(0.01, stop - awake())))
    finally:
        if usage is None:
            child.kill()
            _, state, usage = os.wait4(child.pid, 0)
        child.returncode = os.waitstatus_to_exitcode(state)
    ended = awake()
    data = read(output) if output.exists() else {}
    status = watchdog or ('ERROR' if child.returncode else data.get('status', 'ERROR'))
    run = note(f'RUN_{tag}', status, mode=mode, start_utc=stamp, stop_awake=stop,
               start_awake=began, wall_awake_seconds=ended - began, allocated_seconds=stop - began,
               cpu_seconds=usage.ru_utime + usage.ru_stime, peak_rss_bytes=max(rss, usage.ru_maxrss),
               disk_free_bytes=disk, reaped=True, exit_code=child.returncode,
               snapshot=pin(output) if output.exists() else None,
               log=pin(log))
    if status == 'ERROR':
        print(log.read_text()[-4000:], file=sys.stderr, flush=True)
    if status == 'DISK_FLOOR':
        raise OSError('Disk free fell below 6 GiB during the worker')
    return run, data


def freeze():
    stop = begin(2)
    assert awake() < stop
    assert read(OUT / 'STAGE1.json')['status'] == 'PASS'
    from cg1689_sat import LEVELS, ROUND_LIMIT

    opened, sealed, commitment = input_specs()
    own = ('cg1689_packets.py', 'cg1689_sat.py', 'cg1689_checks.py',
           'cg1689_worker.py', 'cg1689_run.py')
    base = ('tr1687_smoother.py', 'tr1687_rank.py', 'tr1687_sat.py',
            'cp1589_worker.py', 'fm1577_encoding.py', 'wd1579_lazy.py',
            'sf1683_proposal.py', 'fm1577_common.py', 'sm1645_prefix.py')
    return note(
        'FREEZE', 'FROZEN', model=dict(cards=31, width=4, supplied_letters=899,
                                       readers='floor(31*x/27) for x=0..26'),
        cutoffs=LEVELS, start_m=2, widen_factor=4, free_on_core_hit=4, round_limit=ROUND_LIMIT,
        row_index='zero-based alphabet index, null m means free',
        strategy='One stock 1687 eager pool over opening-root arcs with positive gates per row and cutoff. '
                 'Use one incremental CaDiCaL instance with stock seed, phases and 240-conflict slices. '
                 'Only failed assumption rows advance (2, 8, 32, 128, free). Empty core is a full proof.',
        ranking='Step 1687 unchanged Float64 unrounded scores, opening mask, menu and stable tie order. '
                'Use the two pinned retained tables for opened cases. Smooth the identical sealed crop '
                'once with the unchanged 120-second smoother and reuse its table for both sealed arms.',
        random_control=dict(seeds=dict(en=1687011, fresh_fi=1687012),
                            order='Shuffle the same eligible moves independently in each row with '
                                  '1687 top_domains and the original per-case seeds. Same gates and widening.'),
        arm_awake_seconds=ARM_SECONDS, timed_worker_awake_includes_ranking_build_replay=True,
        smoothing_debit='Charge the respective 1687 measured smoother worker seconds to each opened arm. '
                        'Charge the full measured shared smoother worker cost to both sealed arms.',
        scheduling='Sequential. Opened ranked English then ranked Finnish receive up to the nominal cap. '
                   'Controls English then Finnish split the remaining Stage 3 worker time when needed, '
                   'letting the second use anything the first did not consume. A truncated control cap '
                   'does not clear the gate. Stage 4 reserves time for the local seal before grading.',
        limits_awake=dict(stage0=900, stage1=900, stage2=1800, stage3=3600, stage4=3000,
                          total=10800, disk_floor_bytes=DISK_FLOOR, worker_threads=1),
        acceptance='First legal complete key with exact independent encryption and decryption of all nine '
                   'bodies and agreement with all 899 supplied characters. Stop on this first witness.',
        opened_gate='Both ranked arms must yield the planted plaintext exactly within 1,500 charged awake '
                    'seconds. Both random controls must return empty-core UNSAT or use their full frozen '
                    'budget without an accepted key. A solved random arm defeats the gate.',
        sealed_gate='Only after opened gate. Run plant and matched shuffle, locally commit decisions and '
                    'snapshot hashes first, then open the answer only if there is a candidate plant key. '
                    'Require exact plaintext and nine exact re-encryptions with all used rows right or '
                    'differences confined to unvisited slots. Require no accepted key on the shuffle. '
                    'Report a shuffle cap as unresolved and keep it separate from empty-core exhaustion.',
        opened_inputs=opened, sealed_inputs=sealed, sealed_answer_commitment=commitment,
        files=[pin(ROOT / 'scripts' / filename) for filename in (*own, *base)],
        versions=dict(python=sys.version, numpy=version('numpy'), pysat=version('python-sat')),
        scope='Synthetic practice only. Opened answers are evaluator-only, sealed answer absent from worker allowlists.')


def soundness(retry=False):
    stop = begin(2)
    plan = read(OUT / 'FREEZE.json')
    if retry:
        previous = read(OUT / 'STAGE2_INITIAL_FAILURE.json')
        amended = [pin(ROOT / row['path']) for row in plan['files']]
        changes = [row for row, original in zip(amended, plan['files'], strict=True)
                   if row != original]
        note('SOUNDNESS_AMENDMENT', 'FROZEN', changed_files=changes, initial_failure=previous,
             reason='Single permitted correction after the first soundness run.')
    else:
        for spec in plan['files']:
            verified(spec)
    run, result = worker('tiny-retry' if retry else 'tiny', 'check', stop - 1)
    passed = run['status'] == 'PASS'
    note('STAGE2' if passed or retry else 'STAGE2_INITIAL_FAILURE', run['status'],
         worker=run, checks=result)
    return passed


def arm(tag, spec, tables, smoothing, seed, kind, stage_stop, reserve=None):
    full = verified(spec['full'])
    began = awake()
    nominal = began + ARM_SECONDS - smoothing
    stop = min(nominal, stage_stop)
    if reserve is not None:
        stop = min(stop, began + (stage_stop - began) / reserve)
    run, result = worker(tag, 'solve', stop, full, tables, seed, kind)
    chosen = result.get('certificate')
    # Preserve watchdog samples, but only accept a normally completed worker.
    if run['status'] != 'SAT':
        chosen = None
    charged = run['wall_awake_seconds'] + smoothing
    if chosen is not None:
        charged = result['snapshot_awake'] - run['start_awake'] + smoothing
        if result['snapshot_awake'] > stop or charged > ARM_SECONDS:
            chosen = None
    summary = {k: result[k] for k in ('rounds', 'active_round', 'final_m', 'sat',
                                     'base_cnf', 'cnf', 'build_seconds') if k in result}
    record = note(f'ARM_{tag}', run['status'], worker=run, charged_awake_seconds=charged,
                  smoothing_debit_seconds=smoothing, full_frozen_allocation=stop == nominal,
                  accepted_key=chosen is not None, **summary)
    return record, chosen


def opened(plan):
    stop = begin(3) - 8
    if not read(OUT / 'STAGE2.json')['status'] == 'PASS':
        raise ValueError('Soundness has to pass first')
    inputs = plan['opened_inputs']
    seeds = plan['random_control']['seeds']
    outcomes = {}
    for order in ('smoother', 'random'):
        for index, (label, spec) in enumerate(inputs.items()):
            tag = f'{label}-{order}'
            budget_share = len(inputs) - index if order == 'random' else None
            record, key = arm(tag, spec, verified(spec['tables']), spec['historical_smoothing_seconds'],
                              seeds[label], order, stop, budget_share)
            if order == 'smoother':
                grading = grade(read(verified(spec['full'])), key, opened_key(label, spec))
                outcomes[label] = dict(ranked=record, ranked_grade=grading)
            else:
                control_cleared = not record['accepted_key'] and (record['status'] == 'UNSAT' or (
                    record['status'] == 'TIME_CAP' and record['full_frozen_allocation']))
                outcomes[label].update(control=record, control_cleared=control_cleared)
    passed = all(row['ranked_grade'] and row['ranked_grade']['exact_plaintext']
                 and row['control_cleared'] for row in outcomes.values())
    return note('STAGE3', 'PASS' if passed else 'STOP', cases=outcomes)


def git(*args, **kwargs):
    return subprocess.run(['git', *map(str, args)], cwd=ROOT, check=True, **kwargs)


def seal_commit():
    paths = [str(path.relative_to(ROOT)) for path in sorted(OUT.glob('*.json'))]
    paths.extend(str(path.relative_to(ROOT)) for path in sorted((ROOT / 'scripts').glob('cg1689_*.py')))
    assert not git('diff', '--cached', '--name-only', stdout=subprocess.PIPE).stdout
    git('add', '--', *paths)
    subprocess.run([PYTHON, '-B', ROOT / 'scripts/check_artifact_budget.py'], cwd=ROOT, check=True)
    git('commit', '-m', 'Seal step 1689 Finnish practice decisions')
    commit = git('rev-parse', 'HEAD', stdout=subprocess.PIPE, text=True).stdout.strip()
    seal = OUT / 'SEALED_DECISIONS.json'
    stored = git('show', f'{commit}:{seal.relative_to(ROOT)}', stdout=subprocess.PIPE).stdout
    assert stored == seal.read_bytes()
    return commit


def sealed(plan):
    assert read(OUT / 'STAGE3.json')['status'] == 'PASS'
    stop = begin(4)
    paths = plan['sealed_inputs']
    crop = verified(paths['plant']['crop'])
    assert verified(paths['shuffle']['crop']).read_bytes() == crop.read_bytes()
    for spec in paths.values():
        validate_packet(read(verified(spec['full'])), read(crop))
    tables = WORK / 'sealed-tables.npz'
    smooth_run, _ = worker('sealed-smooth', 'smooth', min(awake() + 135, stop - 30), crop, tables)
    if smooth_run['status'] != 'RANKED':
        note('STAGE4', 'ERROR', reason='Sealed smoother failed', answer_opened=False)
        return
    smoothing = smooth_run['wall_awake_seconds']
    plant, key = arm('sealed-plant', paths['plant'], tables, smoothing, 1687013, 'smoother', stop - 20)
    shuffle, _ = arm('sealed-shuffle', paths['shuffle'], tables, smoothing, 1687013, 'smoother', stop - 20)
    note('SEALED_DECISIONS', 'SEALED', plant=plant, shuffle=shuffle, tables=pin(tables),
         answer_commitment=plan['sealed_answer_commitment'], answer_opened=False)
    commit = seal_commit()
    grading = None
    if key is not None:
        if awake() >= stop:
            note('STAGE4', 'TIME_CAP_BEFORE_GRADING', seal_commit=commit, answer_opened=False)
            return
        packet = read(verified(paths['plant']['full']))
        answer = read(verified(plan['sealed_answer_commitment']))
        grading = grade(packet, key, answer)
    exact = bool(grading and grading['exact_plaintext'] and (
        not grading['different_used_rows'] or grading['differences_only_unvisited']))
    status = 'PASS' if exact and not shuffle['accepted_key'] and shuffle['status'] in (
        'UNSAT', 'TIME_CAP') else 'FAIL'
    if status != 'PASS' and (plant['status'] == 'TIME_CAP' or shuffle['status'] == 'TIME_CAP'):
        status = 'UNRESOLVED'
    note('STAGE4', status, seal_commit=commit, plant_grade=grading, answer_opened=grading is not None,
         exact_plant=exact, shuffle_key=shuffle['accepted_key'],
         shuffle_full_unsat=shuffle['status'] == 'UNSAT')


def resources():
    runs = [read(path) for path in sorted(OUT.glob('RUN_*.json'))]
    note('RESOURCES', 'RECORDED', workers=len(runs), worker_cpu_seconds=sum(r['cpu_seconds'] for r in runs),
         worker_awake_seconds=sum(r['wall_awake_seconds'] for r in runs),
         controller_cpu_seconds=process_time() - CPU_START,
         peak_worker_rss_bytes=max((r['peak_rss_bytes'] for r in runs), default=0),
         ending_disk_free_bytes=shutil.disk_usage(WORK).free,
         all_workers_reaped=all(r['reaped'] for r in runs))


def main():
    os.umask(0o077)
    resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
    ctypes.CDLL(None).pthread_set_qos_class_self_np(9, 0)
    environment()
    part, = sys.argv[1:]
    if part == 'freeze-check':
        freeze()
        soundness()
    elif part == 'retry-check':
        soundness(retry=True)
    elif part == 'check-clock-audit':
        stop = begin(2)
        prior = read(OUT / 'FREEZE.json')
        changed = [pin(ROOT / f'scripts/{name}') for name in ('cg1689_sat.py', 'cg1689_run.py')]
        note('CLOCK_AUDIT', 'FROZEN', changed_files=changed,
             prior_files=[row for row in prior['files'] if row['path'] in
                          {spec['path'] for spec in changed}],
             reason='Compute time to accepted replay from worker launch to the verified snapshot. '
                    'This includes packet and rank loading and excludes worker teardown. '
                    'An errored sealed shuffle cannot clear the gate.')
        run, result = worker('tiny-clock-audit', 'check', stop - 1)
        note('CLOCK_AUDIT_CHECK', run['status'], worker=run, checks=result)
        if run['status'] != 'PASS':
            note('STAGE2', run['status'], worker=run, checks=result)
    elif part == 'pilots':
        plan = read(OUT / 'FREEZE.json')
        newer = {}
        for name in ('SOUNDNESS_AMENDMENT', 'CLOCK_AUDIT'):
            path = OUT / f'{name}.json'
            if path.exists():
                newer.update({row['path']: row for row in read(path)['changed_files']})
        for spec in plan['files']:
            verified(newer.get(spec['path'], spec))
        try:
            outcome = opened(plan)
            if outcome['status'] == 'PASS':
                sealed(plan)
            else:
                disk_check()
                note('STAGE4', 'SKIPPED_OPENED_GATE', sealed_plant_run=False,
                     matched_shuffle_run=False, answer_opened=False)
        finally:
            resources()
    else:
        raise ValueError(part)


if __name__ == '__main__':
    main()
