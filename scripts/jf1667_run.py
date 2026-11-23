"""Freeze and meter the sealed 31-card practice continuation."""
from collections import Counter
import ctypes
from hashlib import sha256
import json
import os
from pathlib import Path
import resource
import shutil
import subprocess
import sys
from time import sleep

from cb1654_run import ASSETS, CUTS, verify
from cr1657_frontier import audit
from cu1651_worker import CONFLICT_LEVELS
from cf1583_worker import prefix_packet
from fm1577_common import GIB, PYTHON, ROOT, awake, read, replay, utc, write
from gp1581_grade import grade_plant, key_replay
from gp1581_runtime import pin
from lg1603_runtime import environment
from pf1474_select import GUARDS
from wd1579_run import resident

OUT = ROOT / 'results/jointfinish31_1667_20261123'
WORK = ROOT / 'generated/jointfinish31_1667'
PREV = ROOT / 'results/eagerfinish31_1662_20261123'
CAPS = dict(setup=600, exactness=2400, pilot_stage=1500, pilot_arm=450, main=4800, shuffle=1800)
LIMIT = 6 * GIB
RESERVE = 120
ARMS = ('stock', 'J-all', 'J-k')
EN_PREFIX = ROOT / 'generated/cube1654/outputs/en31_prefix.json'
SALT = 'jf1667-finnish-depth-two-v1'


def clock():
    start = read(OUT / 'START.json')
    origin = start['start_awake']
    return origin, origin + start['hard_awake_seconds']


def checkpoint(name, status, **data):
    now = awake()
    origin, end = clock()
    row = dict(utc=utc(), elapsed_awake_seconds=now-origin,
               remaining_awake_seconds=end-now, status=status, **data)
    write(OUT / (name + '.json'), row)
    print(name, status, f'{now-origin:.3f} s', flush=True)
    return row


def begin(name, seconds, anchor=None):
    now = awake()
    _, end = clock()
    stop = min((now if anchor is None else anchor)+seconds, end-RESERVE)
    if now >= stop:
        raise TimeoutError(f'Measured awake limit before {name}')
    checkpoint(name + '_START', 'RUNNING', deadline_awake=stop,
               free_disk_bytes=shutil.disk_usage(WORK).free)
    return stop


def leaf_hash(item):
    gid, path = item
    encoded = json.dumps([SALT, gid, path], separators=(',', ':')).encode()
    return sha256(encoded).hexdigest()


def audited_frontier(saved, receipt, proposal):
    ordered, root, depths = audit(saved)
    assert receipt['status'] == 'TIME_CAP' and proposal['status'] == 'PROPOSED_NOT_SUBMITTED'
    assert all(saved[k] == receipt['prefix'][k] for k in
               ('status', 'root', 'partition_depths', 'sat', 'levels', 'elapsed_seconds'))
    assert root == saved['root'] == dict(refuted=1017, solved=0, open=7)
    assert all(all(v == saved['partition_depths'][str(d)][k] for k, v in row.items())
               for d, row in depths.items())
    assert [depths[d]['open'] for d in range(3)] == [0, 0, 7941]
    assert proposal['open_depths'] == {str(d): row['open'] for d, row in depths.items()}
    assert len(ordered) == proposal['open_leaves'] == 7941
    assert len({path for _, path in ordered}) == len(ordered)
    root_groups = {saved['groups'][gid]['parent_group'] for gid, _ in ordered}
    assert len(root_groups) == proposal['open_roots'] == root['open']
    assert all(saved['groups'][gid]['depth'] == 2 for gid, _ in ordered)
    rungs = {tuple(row['path']): row['next_conflict_budget'] for row in saved['open_assignments']}
    assert Counter(rungs.values()) == {32: 727, 128: 7214}
    assert not saved['certificate'] and not saved['witness_assignments']
    return ordered, rungs, dict(open_leaves=len(ordered), open_roots=root['open'],
                                depths=depths, rungs=Counter(rungs.values()),
                                root=root, complete_partition=True, gaps=0, overlaps=0)


def freeze():
    if (OUT / 'FREEZE.json').exists():
        return read(OUT / 'FREEZE.json')
    stop = begin('STAGE0', CAPS['setup'], clock()[0])
    started = read(OUT / 'START.json')['inputs']
    old = read(PREV / 'FREEZE.json')
    receipt, proposal = (read(PREV / filename) for filename in ('STAGE2.json', 'LONGJOB_PROPOSAL.json'))
    assert started['frontier'] == receipt['prefix_worker']['output'] == proposal['frontier']
    assert started['finnish_crop'] == proposal['input'] == old['inputs']['fi']['plant']['crop']
    assert started['finnish_packet'] == old['inputs']['fi']['plant']['full']
    assert started['finnish_shuffle'] == old['inputs']['fi']['shuffle']['full']
    ordered, rungs, cover = audited_frontier(read(ROOT / started['frontier']['path']), receipt, proposal)
    inputs = old['inputs']
    for language in inputs.values():
        for packet_kind in language.values():
            for entry in packet_kind.values():
                verify(entry)
    crop, plant, shuffle = (read(ROOT / started[key]['path']) for key in
                            ('finnish_crop', 'finnish_packet', 'finnish_shuffle'))
    assert prefix_packet(plant) == prefix_packet(shuffle) == crop
    assert crop['n'] == 31 and crop['a'] == 27 and not (crop['names'] or crop['moves'])
    assert crop['sites'] == [31*x//27 for x in range(27)]
    assert list(map(len, crop['crib'])) == CUTS and sum(CUTS) == 899
    assert sum(body.count(None) for body in plant['crib']) == 128
    for cut, actual, null in zip(CUTS, plant['ciphertext'], shuffle['ciphertext'], strict=True):
        assert actual[cut:] != null[cut:] and Counter(actual[cut:]) == Counter(null[cut:])
    sample = [dict(group=gid, path=path, hash=leaf_hash((gid, path)), rung=rungs[path])
              for gid, path in sorted(ordered, key=leaf_hash)[:256]]
    assert len({row['hash'] for row in sample}) == 256
    for assets in old['assets'].values():
        for entry in assets:
            verify(entry)
    assert pin(EN_PREFIX) == old['retained_inputs']['english_shuffle_crop_certificate']
    verified_sources = {row['path']: verify(row) for row in old['inherited_sources'] + old['new_sources']}
    for filename in ('cb1654_worker.py', 'cr1657_frontier.py', 'cu1651_worker.py',
                     'wd1579_lazy.py', 'fm1577_encoding.py', 'gp1581_grade.py', 'pf1474_select.py'):
        path = ROOT / 'scripts' / filename
        verified_sources.setdefault(str(path.relative_to(ROOT)), pin(path))
    if awake() >= stop:
        raise TimeoutError('Setup cap')
    plan = checkpoint(
        'FREEZE', 'FROZEN', caps_awake_seconds=CAPS, workers=1, memory_ceiling_bytes=LIMIT,
        width=4, cards=31, readers='floor(31*x/27), x=0..26', supplied_letters=899, cuts=CUTS,
        retained_inputs=started, inputs=inputs, assets=old['assets'], guards=pin(Path(GUARDS)),
        answer_commitments=old['answer_commitments'], english_prefix=pin(EN_PREFIX),
        previous_stage=pin(PREV / 'STAGE2.json'), previous_proposal=pin(PREV / 'LONGJOB_PROPOSAL.json'),
        prior_english_shuffle=pin(PREV / 'EN_SHUFFLE.json'), inherited_sources=list(verified_sources.values()),
        formulas={
            'stock': 'Unmodified 1662 crop CNF on free W4 rows and reset permutation.',
            'J-all': 'Build the identical crop CNF first, retain its literal numbers, then attach each full ciphertext path to the same reset and rows. Preserve supplied letters. Leave each hidden emission free among physical readers. Install every bridge and ending transport using LazyMovePool.copy_edge, as in the 1662 eager ending.',
            'J-k': 'Same append and eager copy with at most the first eight hidden ciphertext emissions per message. Refutations are sound for the full ending. If main SAT fails full physical replay, block exactly that complete key and continue using the stock conflict ladder.'},
        pilot=dict(sample=sample, hash_salt=SALT, hash_rule='Ascending SHA256 of compact JSON [salt, group, signed path].',
                   arm_order=ARMS, budgets_include_build=True, cohort='Same 256 original leaves, in hash order, at recorded first rungs, with stock ladder and split rule. A split sampled leaf counts as refuted only when all descendants close.',
                   gate='Positive original-cohort closures per measured worker awake second and at least 1.5 times stock. Choose fastest qualifying joint variant. Exact ties prefer J-all.'),
        main=dict(start='Fresh winning solver on the entire original frontier, stationary-first.',
                  conflict_levels=CONFLICT_LEVELS, stall_seconds=60,
                  split='Step 1662 scheduler unchanged, using the joined solver for lookahead and propagation.',
                  end='Physically replay and seal crop certificate and ending selection. C1 uses existing eager ending with verified seed and remaining main budget. Grade only a sealed C1 selection.'),
        exactness='Four original 1662 tiny plants and both original tiny shuffles, plus variants of the four historical cases with up to eight final letters hidden, and a length-nine discriminator to verify the J-k cut. Enumerate full physical keys and compare keys and independently classified cubes. For both joins test the historical split-tree cell containing the opened English key under cube assumptions alone, using opened-key/physical phase hints for the control. C1 must select the plant. Verify J-all Finnish build under 6 GiB.',
        pass_rule='Two sealed practice reads at 31 cards/899 letters and two silently exhausted matched shuffles. Use 98% or higher accuracy, nine exact re-encryptions, and certify every residual by full legal replay. A cap is unresolved.',
        scope='Synthetic practice data. Packets 1609 and gp1581 closed. No Eye access and no owner recovery-gate credit.')
    checkpoint('STAGE0', 'PASS', cover=cover, sampled_rungs=Counter(row['rung'] for row in sample),
               freeze=pin(OUT / 'FREEZE.json'))
    return plan


def child(tag, script, stage_stop, *args, cap=None):
    output = WORK / 'outputs' / (tag + '.json')
    receipt = OUT / ('RUN_' + tag + '.json')
    log = WORK / 'logs' / (tag + '.log')
    if receipt.exists():
        return read(receipt), read(output) if output.exists() else {}, output
    began, stamp = awake(), utc()
    stop = stage_stop if cap is None else min(began+cap, stage_stop)
    if stop-began < 1 or shutil.disk_usage(WORK).free < LIMIT:
        raise TimeoutError(f'No available time or disk for {tag}')
    env = environment()
    env.update({v: str(WORK / 'tmp') for v in ('TMPDIR', 'TMP', 'TEMP')})
    env.update({v: str(WORK / 'cache') for v in ('XDG_CACHE_HOME', 'PYTHONPYCACHEPREFIX',
                                                'CLANG_MODULE_CACHE_PATH')})
    command = [PYTHON, '-B', ROOT / 'scripts' / script, output, stop, *args]
    print('Launching', tag, stamp, flush=True)
    with log.open('x') as stream:
        proc = subprocess.Popen(list(map(str, command)), cwd=ROOT, env=env, stdout=stream,
                                stderr=subprocess.STDOUT)
    usage, watchdog, peak = None, None, 0
    try:
        while True:
            pid, state, usage = os.wait4(proc.pid, os.WNOHANG)
            if pid:
                break
            peak = max(peak, resident(proc.pid))
            now = awake()
            if now >= stop or peak >= LIMIT:
                watchdog = 'MEMORY_CAP' if peak >= LIMIT else 'TIME_CAP'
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
    result = read(output) if output.exists() else {}
    peak = max(peak, usage.ru_maxrss)
    status = ('MEMORY_CAP' if peak >= LIMIT else watchdog
              or ('ERROR' if proc.returncode else result.get('status', 'ERROR')))
    if status == 'ERROR':
        print(log.read_text()[-5000:], file=sys.stderr, flush=True)
    run = checkpoint('RUN_' + tag, status, script=script, started_utc=stamp, deadline_awake=stop,
                     awake_seconds=elapsed, cpu_seconds=usage.ru_utime+usage.ru_stime,
                     peak_rss_bytes=peak, exit=proc.returncode, reaped=True,
                     argv=list(map(str, command[3:])), output=pin(output) if output.exists() else None)
    return run, result, output


def packet_path(plan, language, kind, form):
    return ROOT / plan['inputs'][language][kind][form]['path']


def exactness(plan):
    stop = begin('STAGE1', CAPS['exactness'])
    worker, tiny, _ = child('tiny', 'jf1667_checks.py', stop, 'tiny')
    if worker['status'] != 'PASS':
        return checkpoint('STAGE1', 'STOPPED', failed_at='tiny', worker=worker)
    cases = tiny['cases']
    counts = {variant: {field: sum(row['variants'][variant][field] for row in cases.values())
                        for field in ('keys', 'cubes', 'refuted_cubes')} for variant in ARMS[1:]}
    checkpoint('TINY', 'PASS', cases=cases, variants=counts,
               literal_keys_enumerated=sum(row['enumerated'] for row in cases.values()))
    en = plan['answer_commitments']['en']
    verify(en)
    answer = ROOT / en['path']
    full, crop = (packet_path(plan, 'en', 'plant', form) for form in ('full', 'crop'))
    english = {}
    for variant in ARMS[1:]:
        tag = 'en_' + variant
        worker, details, _ = child(tag, 'jf1667_checks.py', stop, 'english', variant, full, crop,
                                   answer, EN_PREFIX, ASSETS)
        if worker['status'] != 'PASS':
            return checkpoint('STAGE1', 'STOPPED', failed_at=tag, worker=worker)
        english[variant] = details
        checkpoint(tag.upper(), 'PASS', control=details)
    full, crop, frontier = search_inputs(plan)
    worker, built, _ = child('fi_build', 'jf1667_checks.py', stop, 'build', full, crop, frontier)
    if worker['status'] != 'PASS':
        return checkpoint('STAGE1', 'STOPPED', failed_at='fi_build', worker=worker)
    return checkpoint('STAGE1', 'PASS', tiny_cases=len(cases), original_cases=6,
                      literal_keys_enumerated=sum(row['enumerated'] for row in cases.values()),
                      variants=counts, english=english, finnish_build=built)


def search_inputs(plan):
    full = packet_path(plan, 'fi', 'plant', 'full')
    crop = packet_path(plan, 'fi', 'plant', 'crop')
    frontier = ROOT / plan['retained_inputs']['frontier']['path']
    return full, crop, frontier


def pilot(plan):
    stop = begin('STAGE2', CAPS['pilot_stage'])
    full, crop, frontier = search_inputs(plan)
    arms = {}
    for arm in ARMS:
        worker, summary, _ = child('pilot_' + arm, 'jf1667_search.py', stop, crop, full, frontier,
                                   arm, OUT / 'FREEZE.json', cap=CAPS['pilot_arm'])
        if worker['status'] not in ('SAT', 'UNSAT', 'TIME_CAP') or not summary:
            return checkpoint('STAGE2', 'STOPPED', failed_at=arm, worker=worker, arms=arms)
        refuted = len(summary['refuted_sample_paths'])
        assert refuted + summary['open_sample_leaves'] + summary['solved_sample_leaves'] == 256
        assert {tuple(p) for p in summary['refuted_sample_paths']} <= {
            tuple(row['path']) for row in plan['pilot']['sample']}
        arms[arm] = dict(refuted=refuted, awake_seconds=worker['awake_seconds'],
                         refutations_per_awake_second=refuted/worker['awake_seconds'],
                         sample_leaves_split=summary['sample_leaves_split'],
                         split_operations=summary['split_operations'],
                         open_sample_leaves=summary['open_sample_leaves'],
                         open_descendants=summary['open_descendants'],
                         solved_sample_leaves=summary['solved_sample_leaves'],
                         peak_rss_bytes=worker['peak_rss_bytes'], cpu_seconds=worker['cpu_seconds'],
                         stats=summary['sat'], joint_cnf=summary['joint_cnf'],
                         installed_edges=summary['installed_edges'], worker=worker['output'])
    rate = 'refutations_per_awake_second'
    baseline = arms['stock'][rate]
    qualifying = [arm for arm in ARMS[1:] if arms[arm][rate] > 0 and arms[arm][rate] >= 1.5*baseline]
    selected = max(qualifying, key=lambda arm: arms[arm][rate]) if qualifying else None
    return checkpoint('STAGE2', 'PASS' if selected else 'NO_POWER_GAIN', winning_variant=selected,
                      stock_rate=baseline, minimum_rate=1.5*baseline, arms=arms)


def ending(tag, stop, plan, certificate, kind):
    full = packet_path(plan, 'fi', kind, 'full')
    metrics = WORK / 'outputs' / (tag + '_metrics.json')
    worker, result, output = child(tag, 'ef1662_ending.py', stop, full, certificate, ASSETS,
                                   'fi', 'eager', metrics)
    summary = {field: result[field] for field in ('rule', 'exhausted', 'endings_found',
                                                 'seed_legal', 'first_seconds') if field in result}
    return dict(summary, worker=worker, metrics=read(metrics) if metrics.exists() else None), result, output


def proposal(plan, stage, snapshot, frontier):
    elapsed = stage.get('search_awake_seconds')
    found = stage.get('positive_refutations', 0)
    depths = {d: row['open'] for d, row in snapshot['partition_depths'].items()}
    initial = 7941
    leaves = sum(depths.values())
    net = initial - leaves
    return checkpoint(
        'LONGJOB_PROPOSAL', 'PROPOSED_NOT_SUBMITTED', refresh_of=plan['previous_proposal'],
        workers=1, memory_ceiling_bytes=LIMIT, retained_frontier=pin(frontier),
        open_leaves=leaves, open_roots=snapshot['root']['open'], open_depths=depths,
        main_variant=stage.get('variant'), prior_pilot_rates=read(OUT/'STAGE2.json').get('arms'),
        main_refutations_per_awake_second=found/elapsed if elapsed else None,
        net_open_leaf_reduction=net,
        projected_remaining_awake_seconds=elapsed*leaves/net if elapsed and net>0 else None,
        projection_note='A positive net reduction only permits a linear extrapolation for comparison. Recursive splitting and fresh solver state can change the rate.',
        next_experiment=('Continue with the winning joined solver at the retained rungs.'
                         if elapsed else 'Test a horizon-targeted suffix join on fresh synthetic practice controls before another Finnish continuation.'))


def main_search(plan, variant):
    stop = begin('STAGE3', CAPS['main'])
    full, crop, frontier = search_inputs(plan)
    worker, snapshot, path = child('fi_main', 'jf1667_search.py', stop, crop, full, frontier, variant, '-')
    if snapshot:
        leaves, _, _ = audit(snapshot)
        assert len(leaves) == sum(row['open'] for row in snapshot['partition_depths'].values())
    legal = snapshot.get('joined_ending')
    certificate = WORK/'outputs/fi_crop_certificate.json'
    score, selected, selected_path = None, {}, None
    if worker['status'] == 'SAT':
        assert replay(read(full), legal, 'W4') == replay(read(crop), snapshot['certificate'], 'W4') == 9
        write(certificate, dict(certificate=snapshot['certificate']))
        checkpoint('FI_CROP_SEAL', 'SEALED', crop_certificate=pin(certificate), joined_output=pin(path))
        if awake() < stop-1:
            score, selected, selected_path = ending('fi_ending', stop, plan, certificate, 'plant')
    seal = checkpoint('FI_SEAL', 'SEALED', solver_output=worker['output'],
                      crop_certificate=pin(certificate) if certificate.exists() else None,
                      selected=pin(selected_path) if selected.get('certificate') else None)
    grade = None
    if seal['selected']:
        verify(seal['selected'])
        verify(plan['answer_commitments']['fi'])
        answer = read(ROOT / plan['answer_commitments']['fi']['path'])
        key = selected['certificate']
        grade = grade_plant(read(packet_path(plan, 'fi', 'plant', 'public')), answer, key, key['plaintext'], 899)
    status = worker['status']
    if status == 'SAT':
        status = ('READ' if grade and grade['passed'] else 'GRADE_FAILED' if grade else
                  score['worker']['status'] if score else 'TIME_CAP')
        if status == 'UNSAT':
            status = 'C1_REJECTED_LEGAL_ENDING'
    added = snapshot.get('closed_assignments', [])[len(read(frontier)['closed_assignments']):]
    positive = sum(row['method'] != 'propagation' for row in added)
    result = checkpoint('STAGE3', status, variant=variant, worker=worker, ending=score, grade=grade,
                        answer_opened=grade is not None, search_awake_seconds=worker['awake_seconds'],
                        positive_refutations=positive, propagation_refuted_prefixes=len(added)-positive,
                        snapshot={k: snapshot[k] for k in ('root','partition_depths','levels') if k in snapshot})
    if status in ('TIME_CAP', 'MEMORY_CAP'):
        proposal(plan, result, snapshot or read(frontier), path if snapshot else frontier)
    return result, certificate


def finnish_shuffle(plan, certificate):
    stop = begin('STAGE4', CAPS['shuffle'])
    score, result, _ = ending('fi_shuffle', stop, plan, certificate, 'shuffle')
    status = score['worker']['status']
    if status == 'C1_PICK':
        assert key_replay(read(packet_path(plan, 'fi', 'shuffle', 'public')),
                          result['certificate']['plaintext'], result['certificate'])['exact']
        status = 'FALSE_READ'
    elif status == 'UNSAT':
        status = 'C1_REJECTED_LEGAL_ENDING' if score['endings_found'] else 'EXHAUSTED_SILENT'
    return checkpoint('STAGE4', status, result=score)


def run(plan):
    controller_began = resource.getrusage(resource.RUSAGE_SELF)
    first = exactness(plan)
    second, third, fourth = {}, {}, {}
    if first['status'] == 'PASS':
        second = pilot(plan)
    if second.get('winning_variant'):
        third, certificate = main_search(plan, second['winning_variant'])
    else:
        if second.get('status') == 'NO_POWER_GAIN':
            _, _, frontier = search_inputs(plan)
            proposal(plan, {}, read(frontier), frontier)
        third = checkpoint('STAGE3', 'UNATTEMPTED', reason='No joint variant passed both prerequisite stages.',
                           search_awake_seconds=0, answer_opened=False)
    if third['status'] == 'READ':
        fourth = finnish_shuffle(plan, certificate)
    else:
        fourth = checkpoint('STAGE4', 'UNATTEMPTED', reason='No graded Finnish read.', search_awake_seconds=0)
    usage = resource.getrusage(resource.RUSAGE_SELF)
    children = [read(path) for path in sorted(OUT.glob('RUN_*.json'))]
    checkpoint('RESOURCES', 'COMPLETE', worker_count=len(children), all_reaped=all(r['reaped'] for r in children),
               workers_awake_seconds=sum(r['awake_seconds'] for r in children),
               workers_cpu_seconds=sum(r['cpu_seconds'] for r in children),
               controller_cpu_seconds=(usage.ru_utime+usage.ru_stime
                                       -controller_began.ru_utime-controller_began.ru_stime),
               peak_worker_rss_bytes=max(r['peak_rss_bytes'] for r in children))
    read_count = 1 + (third['status'] == 'READ')
    silent_count = 1 + (fourth['status'] in ('EXHAUSTED_SILENT', 'C1_REJECTED_LEGAL_ENDING'))
    checkpoint('TRACKED_ROW', 'COMPLETE', date='2026-11-23', step=1667,
               solver='Recursive prefix cubes with eager hidden-ciphertext transport and C1',
               width=4, readers='floor(31*x/27), x=0..26', cards=31, supplied_letters=899,
               budget_awake_seconds=CAPS, finnish=third['status'], finnish_shuffle=fourth['status'],
               reads_this_step=int(read_count==2), panel_reads=read_count, panel_shuffles_silent=silent_count,
               panel_pass=read_count==silent_count==2, development_frontier_cards=31 if read_count==silent_count==2 else 29,
               owner_gate_credit=0)


if __name__ == '__main__':
    ctypes.CDLL(None).pthread_set_qos_class_self_np(9, 0)
    plan = freeze()
    if sys.argv[1:] == ['run']:
        files = [pin(ROOT/'scripts'/f'jf1667_{name}.py') for name in ('checks','joint','run','search')]
        assert awake() < clock()[0]+CAPS['setup']
        checkpoint('FROZEN_CODE', 'FROZEN', sources=files, plan=pin(OUT/'FREEZE.json'))
        run(plan)
