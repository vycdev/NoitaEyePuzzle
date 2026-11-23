"""Freeze, meter, seal, and checkpoint the single-worker 31-card practice run."""
import os
from pathlib import Path
import resource
import shutil
import signal
import subprocess
import sys
from time import sleep

from cb1654_run import ASSETS, CUTS, EN, EN_INPUTS, FI, OLD, validated_panel, verify
from cb1654_worker import MARGIN
from cr1657_checks import PROBE_CAP, STRATA
from cr1657_frontier import audit
from fm1577_common import GIB, PYTHON, ROOT, awake, read, replay, utc, write
from gp1581_grade import grade_plant, key_replay
from gp1581_runtime import pin, same_bytes
from lg1603_runtime import environment
from wd1579_run import resident

OUT = ROOT/'results/cuberesume31_1657_20261123'
WORK = ROOT/'generated/cuberesume31_1657'
PREV = ROOT/'results/cubefinish31_1654_20261123'
FI_INPUTS = ROOT/'generated/cube1654/inputs'
CAPS = dict(tiny=90, reconstruct=2300, spot=880, finnish=2400, pilot=60, shuffle=1500)
DISPATCH = 5400
DISK_FLOOR = 6*GIB
CLOSEOUT = 180


def end():
    start = read(OUT/'START.json')
    return start.get('continuation_deadline_awake', start['start_awake']+start['hard_awake_seconds'])


def checkpoint(tag, status, **fields):
    now = awake()
    start = read(OUT/'START.json')
    row = dict(utc=utc(), elapsed_awake_seconds=now-start['start_awake'],
               remaining_awake_seconds=end()-now, status=status, **fields)
    write(OUT/(tag+'.json'), row)
    print(tag, status, round(row['elapsed_awake_seconds'], 3), flush=True)
    return row


def before(tag, **fields):
    if awake() >= end()-CLOSEOUT:
        raise TimeoutError('Measured awake limit reached before '+tag)
    return checkpoint(tag+'_START', 'RUNNING', free_disk_bytes=shutil.disk_usage(WORK).free, **fields)


def runs():
    return [read(p) for p in sorted(OUT.glob('RUN_*.json'))]


def spent():
    return sum(row['awake_seconds'] for row in runs())


def child(tag, script, stop, *args):
    output = WORK/'outputs'/(tag+'.json')
    receipt = OUT/('RUN_'+tag+'.json')
    if receipt.exists():
        return read(receipt), read(output) if output.exists() else {}, output
    stage = 'RUN_'+tag
    disk, began = shutil.disk_usage(WORK).free, awake()
    stop = min(stop, end()-CLOSEOUT, began+max(0, DISPATCH-spent()))
    if disk < DISK_FLOOR or began >= stop-MARGIN:
        reason = 'DISK_FLOOR' if disk < DISK_FLOOR else 'DISPATCH_CAP'
        return checkpoint(stage, reason, launched=False, awake_seconds=0, cpu_seconds=0,
                          free_disk_bytes=disk), {}, output
    log = WORK/'logs'/(tag+'.log')
    assert not output.exists() and not log.exists()
    env = environment()
    env.update({key: str(WORK/'tmp') for key in ('TMPDIR', 'TMP', 'TEMP')})
    env.update({key: str(WORK/'cache') for key in ('XDG_CACHE_HOME', 'PYTHONPYCACHEPREFIX',
                                                 'CLANG_MODULE_CACHE_PATH')})
    launched = utc()
    start = awake()
    cmd = [PYTHON, '-B', ROOT/'scripts'/script, output, stop, *args]
    with log.open('x') as stream:
        proc = subprocess.Popen(list(map(str, cmd)), cwd=ROOT, env=env, stdout=stream,
                                stderr=subprocess.STDOUT)
    usage = None
    watchdog = None
    peak = 0
    try:
        while True:
            pid, state, usage = os.wait4(proc.pid, os.WNOHANG)
            if pid:
                break
            peak = max(peak, resident(proc.pid))
            now = awake()
            if now >= stop or peak >= 6*GIB:
                watchdog = 'MEMORY_CAP' if peak >= 6*GIB else 'TIME_CAP'
                proc.kill()
                _, state, usage = os.wait4(proc.pid, 0)
                break
            sleep(min(.25, max(.01, stop-now)))
    finally:
        if usage is None:
            proc.kill()
            _, state, usage = os.wait4(proc.pid, 0)
        proc.returncode = os.waitstatus_to_exitcode(state)
    elapsed = awake()-start
    row = read(output) if output.exists() else {}
    status = watchdog or ('ERROR' if proc.returncode else row.get('status', 'ERROR'))
    if status == 'ERROR':
        print(log.read_text()[-2500:], file=sys.stderr, flush=True)
    run = checkpoint(stage, status, launched=True, reaped=True, script=script, exit=proc.returncode,
                     started_utc=launched, deadline_awake=stop, awake_seconds=elapsed,
                     cpu_seconds=usage.ru_utime+usage.ru_stime, free_disk_bytes=disk,
                     peak_rss_bytes=max(peak, usage.ru_maxrss),
                     output=pin(output) if output.exists() else None)
    return run, row, output


def panels():
    sources = {lang: read(path)['details'] for lang, path in
               [('en', OLD/'GENERATION.json'), ('fi', PREV/'FI_GENERATION.json')]}
    panels = {'en': validated_panel(EN, EN_INPUTS, sources['en']),
              'fi': validated_panel(FI, FI_INPUTS, sources['fi'])}
    return sources, panels


def freeze():
    if (OUT/'FREEZE.json').exists():
        return read(OUT/'FREEZE.json')
    before('FREEZE')
    historical = read(PREV/'FREEZE.json')
    sources, cells = panels()
    en = read(PREV/'EN31_SEAL.json')['runs']['plant']['prefix_run']
    fi = read(PREV/'FI31_SEAL.json')['runs']['plant']['prefix_run']
    verify(en)
    verify(fi)
    old_receipt = read(PREV/'FI31.json')
    old_snapshot = read(ROOT/fi['path'])
    assert all(old_snapshot[k] == old_receipt['prefix'][k]
               for k in ('groups', 'levels', 'partition_depths', 'root', 'sat', 'initial_cnf'))
    inherited = [verify(p) for p in historical['files']]
    asset_pins = {language: [verify(p) for p in specs] for language, specs in historical['assets'].items()}
    return checkpoint('FREEZE', 'FROZEN', cards=31, known_letters=899, cuts=CUTS, workers=1,
                      caps_awake_seconds=CAPS, dispatch_ceiling_awake_seconds=DISPATCH,
                      child_disk_min_bytes=DISK_FLOOR, hard_awake_seconds=10800,
                      budget_rule='All dispatched solver work counts, including reconstruction and Glucose. Reserve up to 60 seconds for the English pilot and a full 1500 seconds for the English shuffle. Finnish resume gets up to 2400 seconds including ending. After a Finnish read, its shuffle receives up to 1500 seconds from remaining dispatch.',
                      frozen_1654=pin(PREV/'FREEZE.json'), restart_source=fi,
                      root_order=old_snapshot['groups'][0]['split_variables'],
                      all_existing_split_plans=[g['split_variables'] for g in old_snapshot['groups']],
                      reconstruction='Do not infer assignments from counts. Replay the recorded root and recursive lookaheads and stationary-first calls, reproducing each round and final native SAT counters. Expand and count every local cube assignment. Stop on any divergence.',
                      repartition=historical['repartition'], resume='Start all retained open sub-cubes at 8 conflicts on a new eager formula, in stationary-first order. Discard all reconstructed learned clauses before dispatch.',
                      probes=dict(count=sum(STRATA.values()), cap=PROBE_CAP,
                                  stratification=[dict(depth=d, method=m, count=n) for (d, m), n in STRATA.items()],
                                  selection='Evenly spaced indices in reconstructed event order; SAT stops, timeouts recorded.'),
                      plant_rule=historical['grade'], shuffle_rule='Reapply the pinned stock search with the same byte-identical crop certificate. Silent requires exhaustion plus zero legal endings and no C1 pick.',
                      pilot_rule='Run the same stock ending search on the previously graded English plant with a true crop certificate derived from its already opened planted key. Require the exact planted ending within 60 seconds.',
                      historical_en_prefix=en, inputs={lang: cell[2] for lang, cell in cells.items()},
                      assets=asset_pins, inherited_dependencies=inherited,
                      answer_commitments={lang: d['answer_commitment'] for lang, d in sources.items()},
                      files=[pin(ROOT/'scripts'/('cr1657_'+s+'.py'))
                             for s in ('checks', 'ending', 'frontier', 'run', 'worker')], gate_credit=0)


def exactness(plan, packet):
    if (OUT/'STAGE1.json').exists():
        return read(OUT/'STAGE1.json')
    before('STAGE1')
    for item in plan['files']:
        verify(item)
    details = {}
    for mode, args in [('tiny', ()), ('reconstruct', (packet, ROOT/plan['restart_source']['path'])),
                       ('spot', (packet, WORK/'outputs/reconstruct.json'))]:
        run, result, _ = child(mode, 'cr1657_checks.py', awake()+CAPS[mode], mode, *args)
        details[mode] = run
        if run['status'] != 'PASS':
            fields = {k: result[k] for k in ('round', 'tried_in_round', 'probes') if k in result}
            return checkpoint('STAGE1', 'STOPPED', failed_at=mode, runs=details, partial=fields,
                              dispatch_awake_seconds=spent())
        if mode == 'tiny':
            details['tiny_cases'] = result['cases']
        elif mode == 'reconstruct':
            details['assignment_audit'] = result['reconstruction']
        else:
            details['independent_probes'] = result
    return checkpoint('STAGE1', 'PASS', exactness=details, dispatch_awake_seconds=spent())


def ending(tag, stop, paths, prior, language):
    assert replay(read(paths['crop']), read(prior)['certificate'], 'W4') == 9
    metrics = WORK/'outputs'/(tag+'_metrics.json')
    run, result, output = child(tag, 'cr1657_ending.py', stop, paths['full'], prior, ASSETS,
                                language, metrics)
    summary = {k: result[k] for k in ('status', 'seed_legal', 'first_seconds', 'endings_found',
                                      'exhausted', 'rule') if k in result}
    summary.update(worker=run, metrics=read(metrics) if metrics.exists() else None,
                   metrics_pin=pin(metrics) if metrics.exists() else None, crop_certificate=pin(prior))
    return summary, result, output


def projection(snapshot):
    open_depths = {depth: row['open'] for depth, row in snapshot['partition_depths'].items()}
    shares = [dict(round=r['round'], depth=r['depth'], tried=r['tried'],
                   conflict_budget=r['conflict_budget'], refuted=r['refuted'],
                   refuted_share=r['refuted']/r['tried'] if r['tried'] else None)
              for r in snapshot['levels']]
    horizon = snapshot['elapsed_seconds']
    remaining = sum(open_depths.values())
    # Count changes to the number of open leaves, including the cost and
    # additional work created by recursively expanding a parent leaf.
    net_closed = 123-remaining
    estimate = remaining*horizon/net_closed if net_closed > 0 else None
    return dict(open_depths=open_depths, rounds=shares, net_open_leaf_reduction=net_closed,
                snapshot_awake_seconds=horizon, projected_remaining_awake_seconds=estimate,
                projection_rule='Constant observed net open-leaf reduction per awake second. No finite estimate when re-splitting offsets closures. Search costs and witness discovery may depart from this rate.')


def finnish(plan, paths):
    if (OUT/'STAGE2.json').exists():
        return read(OUT/'STAGE2.json')
    before('STAGE2', nominal_cap_awake_seconds=CAPS['finnish'])
    began = awake()
    allowance = min(CAPS['finnish'], DISPATCH-spent()-CAPS['pilot']-CAPS['shuffle']-2)
    stop = began+max(0, allowance)
    prefix, snapshot, prior = child('fi_prefix', 'cr1657_worker.py', stop, paths['crop'],
                                    WORK/'outputs/reconstruct.json')
    if snapshot.get('groups'):
        explicit, _, _ = audit(snapshot)
        assert len(explicit) == sum(row['open'] for row in snapshot['partition_depths'].values())
    suffix, result, output = {}, {}, None
    if prefix['status'] == 'SAT' and awake() < stop-MARGIN:
        suffix, result, output = ending('fi_ending', stop, paths, prior, 'fi')
    seal = checkpoint('FI_SEAL', 'SEALED', prefix=prefix['output'],
                      ending=suffix.get('worker', {}).get('output'))
    grade = None
    if suffix.get('worker', {}).get('status') == 'C1_PICK' and result.get('certificate') and awake() <= stop:
        verify(seal['ending'])
        answer = read(ROOT/verify(plan['answer_commitments']['fi'])['path'])
        certificate = result['certificate']
        grade = grade_plant(read(paths['public']), answer, certificate, certificate['plaintext'], 899)
    prefix_data = {k: snapshot[k] for k in ('root', 'partition_depths', 'sat', 'verified_at_awake',
                                            'elapsed_seconds', 'status') if k in snapshot}
    if prefix['status'] == 'TIME_CAP' and prefix_data:
        estimate = projection(snapshot)
        prefix_data['projection'] = estimate
        original = read(PREV/'LONGJOB_PROPOSAL.json')
        checkpoint('LONGJOB_PROPOSAL', 'PROPOSED_NOT_SUBMITTED',
                   refresh_of=pin(PREV/'LONGJOB_PROPOSAL.json'), worker_limit=1,
                   disk_floor_bytes=DISK_FLOOR, previous_jobs=original['jobs'],
                   finnish_frontier=pin(prior), finnish_input=pin(paths['crop']),
                   restart_program=pin(ROOT/'scripts/cr1657_worker.py'), projection=estimate,
                   completion='Resume only unresolved assignments under the same conflict ladder. Verify any crop and run the unchanged ending search and C1.')
    status = 'READ' if grade and grade['passed'] else prefix['status']
    if prefix['status'] == 'SAT' and status != 'READ':
        status = 'GRADE_FAILED' if grade is not None else suffix.get('worker', {}).get('status', 'TIME_CAP')
    return checkpoint('STAGE2', status, nominal_cap_awake_seconds=CAPS['finnish'],
                      effective_cap_awake_seconds=max(0, allowance), awake_seconds=awake()-began,
                      prefix=prefix_data, ending=suffix, answer_opened=grade is not None,
                      prefix_worker=prefix, grade=grade, dispatch_awake_seconds=spent(), gate_credit=0)


def classify(summary, result):
    if (summary.get('exhausted') and summary.get('endings_found') == 0
            and summary.get('rule') == 'abstain' and result.get('certificate') is None):
        return 'COMPLETED_SILENT'
    if result.get('certificate') is not None:
        return 'C1_PICK'
    return 'UNRESOLVED' if summary['worker']['launched'] else summary['worker']['status']


def shuffles(plan, cells, fi_status):
    if (OUT/'STAGE3.json').exists():
        return read(OUT/'STAGE3.json')
    before('STAGE3')
    en_plant, en_shuffle, verified = cells['en']
    planted = read(ROOT/verify(plan['answer_commitments']['en'])['path'])
    public = read(en_plant['public'])
    assert key_replay(public, planted['plaintext'], planted)['exact']
    crop = read(en_plant['crop'])
    true_crop = dict(q=planted['q'], T=planted['T'], sites=crop['sites'], plaintext=crop['crib'])
    true_path = WORK/'outputs/en_true_crop.json'
    if not true_path.exists():
        write(true_path, dict(certificate=true_crop))
    assert read(true_path)['certificate'] == true_crop
    pilot, data, _ = ending('en_pilot', awake()+CAPS['pilot'], en_plant, true_path, 'en')
    hit = (pilot.get('first_seconds') is not None and pilot['first_seconds'] <= CAPS['pilot']
           and data.get('witness') and data['witness']['plaintext'] == planted['plaintext'])
    checkpoint('EN_PILOT', 'PASS' if hit else 'FAIL', **pilot)
    if not hit:
        return checkpoint('STAGE3', 'PILOT_FAILED', english_shuffle='UNATTEMPTED',
                          finnish_shuffle='UNATTEMPTED', dispatch_awake_seconds=spent())
    en_cert = ROOT/verify(plan['historical_en_prefix'])['path']
    assert same_bytes(verified['plant']['crop'], verified['shuffle']['crop'])
    en, data, _ = ending('en_shuffle', awake()+CAPS['shuffle'], en_shuffle, en_cert, 'en')
    en_status = classify(en, data)
    checkpoint('EN_SHUFFLE', en_status, result=en)
    fi, fi_shuffle_status = None, 'UNATTEMPTED_FINNISH_DID_NOT_READ'
    if fi_status == 'READ':
        _, fi_shuffle, verified = cells['fi']
        assert same_bytes(verified['plant']['crop'], verified['shuffle']['crop'])
        fi_stop = awake()+min(CAPS['shuffle'], max(0, DISPATCH-spent()))
        fi, data, _ = ending('fi_shuffle', fi_stop, fi_shuffle, WORK/'outputs/fi_prefix.json', 'fi')
        fi_shuffle_status = classify(fi, data)
    checkpoint('FI_SHUFFLE', fi_shuffle_status, result=fi)
    return checkpoint('STAGE3', 'MEASURED', english_shuffle=en_status,
                      finnish_shuffle=fi_shuffle_status, dispatch_awake_seconds=spent())


def main():
    os.umask(0o077)
    resource.setrlimit(resource.RLIMIT_CORE, (0, 0))

    def terminate(signum, _frame):
        raise SystemExit(128+signum)

    for signum in (signal.SIGTERM, signal.SIGINT):
        signal.signal(signum, terminate)
    mode, = sys.argv[1:]
    plan = freeze()
    if mode == 'freeze':
        return
    _, cells = panels()
    fi_plant = cells['fi'][0]
    checked = exactness(plan, fi_plant['crop'])
    if checked['status'] != 'PASS' or mode == 'exactness':
        return
    result = finnish(plan, fi_plant)
    shuffles(plan, cells, result['status'])


if __name__ == '__main__':
    main()
