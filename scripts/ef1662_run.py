"""Freeze, meter and seal step 1662's single-worker practice runs."""
from collections import Counter
import os
from pathlib import Path
import resource
import shutil
import signal
import subprocess
import sys
from time import sleep

from cb1654_run import ASSETS, CUTS, verify
from cr1657_frontier import audit
from cr1657_run import panels
from cu1651_worker import CONFLICT_LEVELS
from ef1662_ending import CUBE_DEPTH
from fm1577_common import GIB, PYTHON, ROOT, awake, read, replay, utc, write
from gp1581_grade import grade_plant, key_replay
from gp1581_runtime import pin
from lg1603_runtime import environment
from wd1579_run import resident

OUT = ROOT/'results/eagerfinish31_1662_20261123'
WORK = ROOT/'generated/eagerfinish31_1662'
PREV = ROOT/'results/cuberesume31_1657_20261123'
STEP1654 = ROOT/'results/cubefinish31_1654_20261123'
CAPS = dict(setup=600, exactness=2400, pilot=120, finnish=2700, shuffle=1800, cubes=1200)
LIMIT = 6*GIB
RESERVE = 120


def clock():
    start = read(OUT/'START.json')
    origin = start['start_awake']-start['pre_start_awake_charge_seconds']
    return origin, origin+start['hard_awake_seconds']


def checkpoint(name, status, **data):
    now = awake()
    origin, end = clock()
    record = dict(utc=utc(), elapsed_awake_seconds=now-origin,
                  remaining_awake_seconds=end-now, status=status, **data)
    write(OUT/(name+'.json'), record)
    print(name, status, f'{now-origin:.3f} s', flush=True)
    return record


def begin(name, seconds=None):
    now = awake()
    _, end = clock()
    deadline = end-RESERVE if seconds is None else min(now+seconds, end-RESERVE)
    if now >= deadline:
        raise TimeoutError(f'Measured awake limit before {name}')
    checkpoint(name+'_START', 'RUNNING', deadline_awake=deadline,
               free_disk_bytes=shutil.disk_usage(WORK).free)
    return deadline


def validate_frontier(current, reconstructed, receipt):
    ordered, root, depths = audit(current)
    original, old_root, old_depths = audit(reconstructed)
    assert all(current[k] == receipt[k] for k in ('sat', 'root', 'partition_depths', 'status'))
    assert root == old_root == receipt['root'] == dict(refuted=1017, solved=0, open=7)
    assert len(ordered) == 63 and len(original) == 123
    assert len({gid for gid, _ in ordered}) == 7
    assert len({path for _, path in ordered}) == 63
    assert all(current['groups'][gid]['depth'] == 1 for gid, _ in ordered)
    assert current['initial_cnf'] == reconstructed['initial_cnf']
    assert current['active_letters'] == reconstructed['active_letters'] == sum(CUTS) == 899
    for depth, row in depths.items():
        assert all(value == receipt['partition_depths'][str(depth)][k] for k, value in row.items())
    assert len(current['groups']) == len(reconstructed['groups'])
    for new, old in zip(current['groups'], reconstructed['groups'], strict=True):
        assert {k: v for k, v in new.items() if k not in ('refuted', 'refuted_prefixes')} == {
            k: v for k, v in old.items() if k not in ('refuted', 'refuted_prefixes')}
    prefix = len(reconstructed['closed_assignments'])
    assert current['closed_assignments'][:prefix] == reconstructed['closed_assignments']
    added = current['closed_assignments'][prefix:]
    assert len(added) == 60 and all(r['method'] == 'conflicts' and r['budget'] == 2048 for r in added)
    removed = {(row['group'], tuple(row['path'])) for row in added}
    assert removed <= set(original) and [row for row in original if row not in removed] == ordered
    assert not current['certificate'] and not current['witness_assignments']
    return dict(open_leaves=len(ordered), open_roots=root['open'], open_split_depth=1,
                depth_counts=depths, reconstructed_depth_counts=old_depths,
                removed_from_reconstruction=len(removed), complete_partition=True,
                coverage_gaps=0, overlapping_assignments=0, stationary_first=True)


def freeze():
    _, cells = panels()
    if (OUT/'FREEZE.json').exists():
        plan = read(OUT/'FREEZE.json')
        for spec in plan['new_sources']:
            verify(spec)
        return plan, cells
    start = read(OUT/'START.json')
    inputs = {k: verify(spec) for k, spec in start['inputs'].items()}
    previous = read(PREV/'FREEZE.json')
    resume_receipt = read(PREV/'STAGE2.json')
    assert inputs['finnish_frontier'] == resume_receipt['prefix_worker']['output']
    assert inputs['english_shuffle_crop_certificate'] == previous['historical_en_prefix']
    current = read(ROOT/inputs['finnish_frontier']['path'])
    reconstructed = read(ROOT/inputs['finnish_reconstruction']['path'])
    audit_receipt = validate_frontier(current, reconstructed, resume_receipt['prefix'])
    assert replay(read(cells['en'][1]['crop']),
                  read(ROOT/inputs['english_shuffle_crop_certificate']['path'])['certificate'], 'W4') == 9
    true_crop = verify(next(p for p in read(PREV/'RETENTION.json')['ignored_outputs']
                            if p['path'].endswith('/en_true_crop.json')))
    assets = {lang: [verify(p) for p in rows] for lang, rows in previous['assets'].items()}
    stock_sources = [verify(p) for p in previous['inherited_dependencies']+previous['files']]
    assert awake() < clock()[0]+CAPS['setup']
    plan = checkpoint(
        'FREEZE', 'FROZEN', caps_awake_seconds=CAPS, workers=1, width=4, cards=31,
        readers='floor(31*x/27), x=0..26', supplied_letters=sum(CUTS), cuts=CUTS,
        memory_ceiling_bytes=LIMIT, disk_floor_bytes=LIMIT,
        inputs={lang: cell[2] for lang, cell in cells.items()}, retained_inputs=inputs,
        inherited_1657=pin(PREV/'FREEZE.json'), inherited_1654=pin(STEP1654/'FREEZE.json'),
        prior_resume_receipt=pin(PREV/'STAGE2.json'), english_true_crop=true_crop, assets=assets,
        answer_commitments=previous['answer_commitments'], inherited_sources=stock_sources,
        new_sources=[pin(ROOT/'scripts'/f'ef1662_{name}.py')
                     for name in ('checks', 'ending', 'prefix', 'run')],
        finnish_resume=dict(frontier=audit_receipt, start_conflict_budget=2048,
                            conflict_ladder=CONFLICT_LEVELS, repartition=previous['repartition'],
                            order='Stationary-first; only previously open leaves on a fresh solver.',
                            ending='Pinned stock ending and C1. Warm-up, prefix and ending share 2700 s.'),
        eager_ending='Call pinned stock initialization, install every pending edge using its own exact copy_edge in insertion order, register bits, then start stock bounded SAT calls. The prior is phase-only except for the already physically legal stock seed. Preserve stock physical replay, text blocking and C1.',
        checks='All four step 1657 tiny cases and two fixed tail permutations versus stock and literal key and text sets. Require an empty shuffle and a nonempty shuffle. Check the opened English true key in eager SAT and require the same ending under C1. Then give a fresh English eager shuffle power pilot 120 seconds; stop for over 6 GiB or zero progress. Pilot is never the scored shuffle.',
        exploratory=dict(depth=CUBE_DEPTH, cubes=1 << CUBE_DEPTH,
                         rule='Only after English eager cap. Build stock lazy ending and use the top four crop letters by frequency. Rank supports by two-polarity propagation product, tie-break by frequency, letter, then site, max three per letter. Round-robin stationary-first with the same stock bounded solve, lazy refinement, global text blocking and C1. Exhausted cubes alone leave the queue.'),
        pass_rule='Reach 31 only with both sealed plants passing (English 1654; Finnish this run) and both fresh matched shuffles exhausted without a C1 pick. An exhausted abstention with legal endings is recorded as silent. Any cap remains unresolved and leaves the frontier at 29.',
        grade_rule='Seal the crop and Finnish selected ending before opening its committed evaluator answer. Require 98% character accuracy, exact legal replay of all nine, and equivalence for every residual. Keep the answer closed without a C1 selection.',
        scope='Synthetic practice inputs only. No Eye input, no owner recovery-gate credit. Packets 1609 and gp1581 stay closed.')
    checkpoint('STAGE0', 'PASS', frontier=audit_receipt, freeze=pin(OUT/'FREEZE.json'))
    return plan, cells


def child(tag, script, stop, *args):
    output = WORK/'outputs'/(tag+'.json')
    check = OUT/('RUN_'+tag+'.json')
    if check.exists():
        return read(check), read(output) if output.exists() else {}, output
    log = WORK/'logs'/(tag+'.log')
    disk = shutil.disk_usage(WORK).free
    stop = min(stop, clock()[1]-RESERVE)
    began, stamp = awake(), utc()
    if disk < LIMIT or began >= stop-.55:
        reason = 'DISK_FLOOR' if disk < LIMIT else 'TIME_CAP'
        return checkpoint('RUN_'+tag, reason, launched=False, awake_seconds=0, cpu_seconds=0,
                          free_disk_bytes=disk), {}, output
    assert not output.exists() and not log.exists()
    env = environment()
    env.update({key: str(WORK/'tmp') for key in ('TMPDIR', 'TMP', 'TEMP')})
    env.update({key: str(WORK/'cache') for key in ('XDG_CACHE_HOME', 'PYTHONPYCACHEPREFIX',
                                                 'CLANG_MODULE_CACHE_PATH')})
    cmd = [PYTHON, '-B', ROOT/'scripts'/script, output, stop, *args]
    print('Launching', tag, stamp, flush=True)
    with log.open('x') as stream:
        proc = subprocess.Popen(list(map(str, cmd)), cwd=ROOT, env=env, stdout=stream,
                                stderr=subprocess.STDOUT)
    usage, watchdog, peak = None, None, 0
    try:
        while True:
            pid, state, usage = os.wait4(proc.pid, os.WNOHANG)
            if pid:
                break
            peak = max(peak, resident(proc.pid))
            now = awake()
            if now >= stop or peak > LIMIT:
                watchdog = 'MEMORY_CAP' if peak > LIMIT else 'TIME_CAP'
                proc.kill()
                _, state, usage = os.wait4(proc.pid, 0)
                break
            sleep(min(.25, max(.01, stop-now)))
    finally:
        if usage is None:
            proc.kill()
            _, state, usage = os.wait4(proc.pid, 0)
        proc.returncode = os.waitstatus_to_exitcode(state)
    elapsed = awake()-began
    row = read(output) if output.exists() else {}
    peak = max(peak, usage.ru_maxrss)
    status = ('MEMORY_CAP' if peak > LIMIT else watchdog
              or ('ERROR' if proc.returncode else row.get('status', 'ERROR')))
    if status == 'ERROR':
        print(log.read_text()[-4000:], file=sys.stderr, flush=True)
    receipt = checkpoint('RUN_'+tag, status, launched=True, reaped=True, exit=proc.returncode,
                         script=script, started_utc=stamp, deadline_awake=stop,
                         awake_seconds=elapsed, cpu_seconds=usage.ru_utime+usage.ru_stime,
                         peak_rss_bytes=peak, free_disk_bytes=disk, argv=list(map(str, cmd[3:])),
                         output=pin(output) if output.exists() else None)
    return receipt, row, output


def ending(tag, stop, paths, prior, language, mode='eager'):
    assert replay(read(paths['crop']), read(prior)['certificate'], 'W4') == 9
    metric_path = WORK/'outputs'/(tag+'_metrics.json')
    script = 'cr1657_ending.py' if mode == 'stock' else 'ef1662_ending.py'
    args = (metric_path,) if mode == 'stock' else (mode, metric_path)
    worker, row, output = child(tag, script, stop, paths['full'], prior, ASSETS, language, *args)
    summary = {k: row[k] for k in ('status', 'seed_legal', 'first_seconds', 'endings_found',
                                   'exhausted', 'rule') if k in row}
    metrics = read(metric_path) if metric_path.exists() else {}
    summary.update(worker=worker, metrics=metrics, crop_certificate=pin(prior),
                   metrics_pin=pin(metric_path) if metrics else None)
    seconds = metrics.get('search_awake_seconds', 0)
    if seconds:
        summary['conflicts_per_search_awake_second'] = metrics['sat']['conflicts']/seconds
    return summary, row, output


def exactness(plan, cells):
    if (OUT/'STAGE1.json').exists():
        return read(OUT/'STAGE1.json')
    stop = begin('STAGE1', CAPS['exactness'])
    worker, tiny, _ = child('tiny', 'ef1662_checks.py', stop-CAPS['pilot'])
    if worker['status'] != 'PASS':
        return checkpoint('STAGE1', 'STOPPED', failed_at='tiny', tiny_worker=worker)
    checkpoint('TINY', 'PASS', cases=tiny['cases'],
               witnesses=pin(WORK/'outputs/tiny_witnesses.json'))
    en_plant, en_shuffle, _ = cells['en']
    # 1654 already opened this English practice answer. Its Finnish peer stays sealed.
    answer = read(ROOT/verify(plan['answer_commitments']['en'])['path'])
    true_crop = ROOT/verify(plan['english_true_crop'])['path']
    key = read(true_crop)['certificate']
    assert key['q'] == answer['q'] and key['T'] == answer['T']
    assert key_replay(read(en_plant['public']), answer['plaintext'], answer)['exact']
    summary, opened, _ = ending('en_opened', stop-CAPS['pilot'], en_plant,
                                true_crop, 'en', 'opened')
    selected = opened.get('certificate')
    passed = (summary['worker']['status'] == 'C1_PICK' and selected is not None
              and summary['metrics'].get('opened_seed_verified_by_eager_sat')
              and all(selected[k] == answer[k] for k in ('q', 'T', 'plaintext')))
    checkpoint('EN_OPENED', 'PASS' if passed else 'FAIL', result=summary, planted_key_match=bool(passed))
    if not passed:
        return checkpoint('STAGE1', 'STOPPED', failed_at='english_opened')
    prior = ROOT/plan['retained_inputs']['english_shuffle_crop_certificate']['path']
    pilot, _, _ = ending('en_pilot', min(stop, awake()+CAPS['pilot']), en_shuffle, prior, 'en')
    metrics = pilot['metrics']
    progress = (pilot['worker']['status'] in ('UNSAT', 'C1_PICK')
                or metrics.get('sat', {}).get('conflicts', 0) > 0
                or metrics.get('sat', {}).get('decisions', 0) > 0)
    passed = (pilot['worker']['status'] in ('UNSAT', 'C1_PICK', 'TIME_CAP')
              and progress and metrics.get('initial_pending_edges') == 0
              and metrics.get('original_deferred_edges') == 164)
    inference = ('A pilot conclusion shows this configuration can finish within the longer budget.'
                 if pilot['worker']['status'] in ('UNSAT', 'C1_PICK') else
                 'Formula size, observed conflicts and live clauses measure capacity and rate. '
                 'They give no bound on the conflicts needed to settle within 1800 seconds.')
    checkpoint('EN_PILOT', 'PASS' if passed else 'FAIL', result=pilot,
               inference=inference, scored_shuffle=False)
    return checkpoint('STAGE1', 'PASS' if passed else 'STOPPED',
                      failed_at=None if passed else 'english_power_pilot',
                      tiny_cases=len(tiny['cases']), shuffled_tiny_cases=2,
                      literal_keys_enumerated=sum(row['legal_keys_enumerated'] for row in tiny['cases'].values()),
                      english_opened_exact=True, pilot_progress=progress)


def refresh_proposal(frontier, snapshot, paths):
    leaves = sum(row['open'] for row in snapshot['partition_depths'].values())
    net = 63-leaves
    projection = snapshot['elapsed_seconds']*leaves/net if net > 0 else None
    return checkpoint('LONGJOB_PROPOSAL', 'PROPOSED_NOT_SUBMITTED',
                      refresh_of=pin(PREV/'LONGJOB_PROPOSAL.json'), worker_limit=1,
                      memory_ceiling_bytes=LIMIT, disk_floor_bytes=LIMIT, open_leaves=leaves,
                      open_roots=snapshot['root']['open'], open_depths={
                          depth: row['open'] for depth, row in snapshot['partition_depths'].items()},
                      net_leaf_reduction=net, projected_remaining_awake_seconds=projection,
                      projection_rule='Linear net leaf closure since 63-leaf restart; fresh learned state and splits may change the rate.',
                      frontier=pin(frontier), input=pin(paths['crop']),
                      next_worker=pin(ROOT/'scripts/ef1662_prefix.py'),
                      completion='Resume the retained open assignments at their recorded rungs. Replay any crop key, finish with the stock ending, seal, and only then grade a C1 selection.')


def finnish(plan, paths):
    if (OUT/'STAGE2.json').exists():
        return read(OUT/'STAGE2.json')
    began = awake()
    stop = begin('STAGE2', CAPS['finnish'])
    saved = ROOT/plan['retained_inputs']['finnish_frontier']['path']
    worker, snapshot, frontier = child('fi_prefix', 'ef1662_prefix.py', stop, paths['crop'], saved)
    if snapshot.get('groups'):
        ordered, root, _ = audit(snapshot)
        assert root == snapshot['root']
        assert len(ordered) == sum(row['open'] for row in snapshot['partition_depths'].values())
    prefix = {k: snapshot[k] for k in ('status', 'root', 'partition_depths', 'sat', 'levels',
                                       'elapsed_seconds', 'verified_at_awake', 'phases') if k in snapshot}
    status = worker['status']
    suffix, grade, crop_pin, raw = None, None, None, None
    if status == 'TIME_CAP' and snapshot.get('groups'):
        refresh_proposal(frontier, snapshot, paths)
    if status == 'SAT':
        key = snapshot['certificate']
        assert replay(read(paths['crop']), key, 'W4') == 9
        crop = WORK/'outputs/fi_crop_certificate.json'
        write(crop, dict(certificate=key))
        crop_pin = pin(crop)
        suffix, data, raw = ending('fi_ending', stop, paths, crop, 'fi', 'stock')
        status = suffix['worker']['status']
    seal = checkpoint('FI_SEAL', 'SEALED', prefix=worker['output'], crop_certificate=crop_pin,
                      ending=suffix['worker']['output'] if suffix else None)
    if status == 'C1_PICK' and suffix and data.get('certificate'):
        assert seal['ending'] == verify(seal['ending']) and raw is not None
        answer = read(ROOT/verify(plan['answer_commitments']['fi'])['path'])
        key = read(raw)['certificate']
        grade = grade_plant(read(paths['public']), answer, key, key['plaintext'], 899)
        status = 'READ' if grade['passed'] else 'GRADE_FAILED'
    seconds = worker['awake_seconds']+(suffix['worker']['awake_seconds'] if suffix else 0)
    return checkpoint('STAGE2', status, prefix=prefix, prefix_worker=worker, ending=suffix,
                      search_awake_seconds=seconds, stage_awake_seconds=awake()-began,
                      cap_awake_seconds=CAPS['finnish'], grade=grade, answer_opened=grade is not None)


def classify(summary, row):
    if row.get('certificate') is not None:
        assert row['rule'] != 'abstain'
        return 'FALSE_READ'
    if summary['worker']['status'] == 'UNSAT' and row.get('exhausted'):
        return 'SILENT_C1_REJECTED' if row['endings_found'] else 'SILENT_ZERO_ENDINGS'
    return 'UNRESOLVED'


def shuffles(plan, cells, fi):
    if (OUT/'STAGE3.json').exists():
        return read(OUT/'STAGE3.json')
    begin('STAGE3')
    prior = ROOT/plan['retained_inputs']['english_shuffle_crop_certificate']['path']
    en_shuffle = cells['en'][1]
    en, data, _ = ending('en_shuffle', awake()+CAPS['shuffle'], en_shuffle, prior, 'en')
    en_status = classify(en, data)
    checkpoint('EN_SHUFFLE', en_status, result=en)
    fi_status, fi_result = 'UNATTEMPTED_FINNISH_DID_NOT_READ', None
    if fi['status'] == 'READ':
        crop = ROOT/read(OUT/'FI_SEAL.json')['crop_certificate']['path']
        fi_result, data, _ = ending('fi_shuffle', awake()+CAPS['shuffle'], cells['fi'][1], crop, 'fi')
        fi_status = classify(fi_result, data)
    checkpoint('FI_SHUFFLE', fi_status, result=fi_result)
    if en['worker']['status'] in ('TIME_CAP', 'MEMORY_CAP') and en['worker']['launched']:
        exploratory, data, _ = ending('en_cubes', awake()+CAPS['cubes'], en_shuffle, prior,
                                      'en', 'stock-cubes')
        checkpoint('EN_CUBES', classify(exploratory, data), result=exploratory, exploratory=True)
    else:
        checkpoint('EN_CUBES', 'UNATTEMPTED_ENGLISH_EAGER_DID_NOT_CAP', exploratory=True)
    past = read(STEP1654/'GRADE_EN31.json')
    assert past['status'] == 'READ' and past['score']['passed']
    passed = fi['status'] == 'READ' and all(s.startswith('SILENT_') for s in (en_status, fi_status))
    return checkpoint('STAGE3', 'PASS' if passed else 'FRONTIER_UNCHANGED',
                      english_shuffle=en_status, finnish_shuffle=fi_status,
                      sealed_panel_reads=1+int(fi['status'] == 'READ'),
                      frontier_cards=31 if passed else 29)


def main():
    os.umask(0o077)
    resource.setrlimit(resource.RLIMIT_CORE, (0, 0))

    def terminate(signum, _frame):
        raise SystemExit(128+signum)

    for sig in (signal.SIGTERM, signal.SIGINT):
        signal.signal(sig, terminate)
    try:
        if not (OUT/'FREEZE.json').exists():
            begin('STAGE0', clock()[0]+CAPS['setup']-awake())
        plan, cells = freeze()
    except (AssertionError, OSError, TimeoutError) as error:
        checkpoint('STAGE0', 'STOPPED', error=repr(error))
        raise
    if len(sys.argv) > 1 and sys.argv[1] == 'freeze':
        return
    if exactness(plan, cells)['status'] == 'PASS':
        result = finnish(plan, cells['fi'][0])
        shuffles(plan, cells, result)


if __name__ == '__main__':
    main()
