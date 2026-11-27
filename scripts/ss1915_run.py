"""Meter, freeze and release step 1915's conditional deck test."""

import argparse
from datetime import datetime, timezone
import json
import os
import resource
import shutil
import signal
import subprocess
import sys
import time

for variable in ('OPENBLAS_NUM_THREADS', 'VECLIB_MAXIMUM_THREADS', 'OMP_NUM_THREADS',
                 'MKL_NUM_THREADS', 'NUMEXPR_NUM_THREADS', 'BLIS_NUM_THREADS'):
    os.environ[variable] = '1'

import z3

from es1884_load import ROOT, digest, pin, read
from ss1915_checks import run as check_toys
from ss1915_practice import (ARMS, BACKBONE, CONTRACT, FRAME, LANGUAGES, OUT, PANEL, PREMISES,
                             PRIOR, RECIPE, RELEASE, SUPPLY, books_after_1911, geometry, panel,
                             replay_reservations, selected, stage0, union_hash)

WORK = OUT / 'generated'
CLOCK = OUT / 'ss1915_CLOCK.jsonl'
LADDER = (10, 60, 300)
STATUSES = ('ACCEPTED', 'REFUTED', 'CAPPED')
MIN_FREE = 6 * 1024**3
CPU_RESERVE = 240
FOOTPRINT = 5 * 1024**3
NATIVE_SOURCE = ROOT / 'scripts/sh1723_footprint.c'
LAUNCHER = WORK / 'ss1915_footprint'
LIBRARY = WORK / 'ss1915_footprint.dylib'
WORKER = ROOT / 'scripts/ss1915_worker.py'


def artifact(name):
    return OUT / f'ss1915_{name}.json'


START = read(artifact('START'))
FIRST_UTC = datetime.fromisoformat(START['first_utc_observation'])
CLOCK_UTC = datetime.fromisoformat(START['clock_sample_utc'])
AWAKE_ORIGIN = START['clock_sample_awake'] - (CLOCK_UTC - FIRST_UTC).total_seconds()
PREVIOUS = [json.loads(line) for line in CLOCK.read_text().splitlines()] if CLOCK.exists() else []
PRIOR_CPU = sum(r.get('command_cpu_seconds', 0) for r in PREVIOUS)


def awake():
    return time.clock_gettime(time.CLOCK_UPTIME_RAW) - AWAKE_ORIGIN


def cpu():
    usage = [resource.getrusage(who) for who in (resource.RUSAGE_SELF, resource.RUSAGE_CHILDREN)]
    return sum(r.ru_utime + r.ru_stime for r in usage)


def remaining():
    return START['cpu_cap_seconds'] - CPU_RESERVE - PRIOR_CPU - cpu()


def check(*, disk=False):
    if awake() >= START['awake_cap_seconds'] or remaining() <= 0:
        raise TimeoutError('Step-wide awake or CPU limit reached')
    if disk and shutil.disk_usage(ROOT).free < MIN_FREE:
        raise RuntimeError('Free disk below 6 GiB')


def git(*args):
    return subprocess.check_output(['git', *args], cwd=ROOT, text=True, timeout=45).strip()


def save(path, data):
    temp = WORK / (path.name + '.tmp')
    temp.write_text(json.dumps(data, indent=2, sort_keys=True, allow_nan=False) + '\n')
    temp.replace(path)


def event(action, end=False, **info):
    row = dict(action=action, utc=datetime.now(timezone.utc).isoformat(), awake_seconds=round(awake(), 3),
               metered_cpu_seconds=round(PRIOR_CPU + cpu(), 6), **info)
    if end:
        row['command_cpu_seconds'] = round(cpu(), 6)
    with CLOCK.open('a') as out:
        print(json.dumps(row, sort_keys=True), file=out)
    print(json.dumps(row, sort_keys=True), flush=True)


def intake():
    shape = geometry()
    books, audit = books_after_1911(shape[0], check)
    receipt = stage0(shape, books, audit, check)
    receipt['ledger'] = [pin(p) for p in ('notes/IDEAS.md', 'data/research-map.json')]
    receipt['ledger_commit'] = git('rev-parse', 'HEAD')
    receipt['ledger_candidates'] = dict(closest='1908 Distinct strides, marked UNTESTED',
        closest_executed='1854 common-advance signed-offset cycles, statistical pilot unpowered',
        other_executed=[1761, 1804, 1863, 1865, 1866], exact_duplicate=False)
    save(artifact('STAGE0'), receipt)


def freeze():
    intake = read(artifact('STAGE0'))
    assert intake['roundtrip_messages'] >= 200
    toys = check_toys(check)
    assert toys['packets'] >= 2000
    intake_sources = intake['source_audit']
    source_pins = [book['source'] for phase in ('inherited_sources', 'new_sources')
                   for book in intake_sources[phase].values()]
    files = ('ss1915_model', 'ss1915_practice', 'ss1915_exact', 'ss1915_checks', 'ss1915_run',
             'gr1911_model', 'gr1911_practice', 'es1884_load', 'es1884_build', 'cr1768_geometry',
             'ce1888_score', 'ce1888_practice', 'fm1577_common', 'fx1903_run', 'ab1904_run',
             'as1905_intake', 'fs1883_geometry', 'fs1883_sources', 'es1884_practice', 'nj1775_model')
    pins = [pin(ROOT / 'scripts' / (name + '.py')) for name in files]
    pins += [pin(path) for path in (FRAME, RELEASE, RECIPE, artifact('START'), artifact('STAGE0'),
                                  OUT / 'ss1915_PROTOCOL.md')]
    pins += [*intake_sources['parent_receipts'], intake_sources['arc_guard'], *source_pins]
    save(artifact('FREEZE'), dict(inputs=pins, toys=toys, z3=z3.get_version_string(),
        eye_reads=0, eyes_pin_normalized_by_1886=read(RECIPE)['repaired_bundle'],
        unopened_glyph_pin=read(PRIOR / 'gr1911_FREEZE.json')['unopened_glyph_pin'],
        unopened_contract_path=str(CONTRACT.relative_to(ROOT)), coordinates=geometry_receipt(),
        budget_cpu_seconds=LADDER, case_count_per_cell=PANEL, worker_count=1))


def geometry_receipt():
    pairs, windows, _, release = geometry()
    return dict(opening_forks=pairs, windows=windows, backbone=BACKBONE, release=sorted(release))


def published(path):
    relative = str(path.relative_to(ROOT))
    commit = git('log', '-1', '--format=%H', '--', relative)
    assert git('rev-parse', f'{commit}:{relative}') == git('hash-object', relative)
    git('merge-base', '--is-ancestor', commit, 'origin/main')
    return commit


def check_freeze():
    path = artifact('FREEZE')
    receipt = read(path)
    commit = published(path)
    assert receipt['z3'] == z3.get_version_string()
    amended_runner = 'scripts/ss1915_run.py'
    for row in receipt['inputs']:
        if row['path'] == amended_runner:
            original = subprocess.check_output(['git', 'show', f'{commit}:{amended_runner}'], cwd=ROOT)
            assert pin(amended_runner, original) == row
        else:
            assert pin(row['path']) == row
    amendment_path = artifact('RUNTIME')
    amendment = read(amendment_path)
    assert amendment['source_freeze'] == commit
    runtime_commit = published(amendment_path)
    for row in amendment['inputs']:
        original = subprocess.check_output(['git', 'show', f'{runtime_commit}:{row["path"]}'], cwd=ROOT)
        assert pin(row['path'], original) == row
    builder_path = artifact('BUILDER')
    builder = read(builder_path)
    assert builder['source_freeze'] == commit and builder['runtime_commit'] == runtime_commit
    assert all(pin(row['path']) == row for row in builder['inputs'])
    return commit, runtime_commit, published(builder_path), receipt


def worker_command(budget):
    return [str(LAUNCHER), str(FOOTPRINT), str(budget), sys.executable, str(WORKER),
            str(LIBRARY), str(FOOTPRINT)]


def build_launcher():
    check(disk=True)
    env = dict(os.environ, TMPDIR=str(WORK), CLANG_MODULE_CACHE_PATH=str(WORK / 'clang_cache'))
    for flags, target in (([], LAUNCHER), (['-DSH1723_LIBRARY', '-dynamiclib'], LIBRARY)):
        subprocess.run(['clang', '-O2', *flags, str(NATIVE_SOURCE), '-o', str(target)],
                       env=env, check=True, timeout=45)
    check(disk=True)
    probe = subprocess.check_output([*worker_command(3), '--probe'], text=True, timeout=10).strip()
    assert probe == f'FOOTPRINT_ACTIVE {FOOTPRINT}'
    event('launcher_confirmed', footprint_limit_bytes=FOOTPRINT)


def metered_decision(packet, openings, windows, budget, label, *, eye=False):
    check(disk=True)
    response = WORK / 'decision.json'
    request = WORK / 'decision_input.json'
    response.unlink(missing_ok=True)
    save(request, dict(packet=packet, openings=openings, windows=windows, eye=eye))
    finish = dict(utc=datetime.now(timezone.utc).isoformat())
    deadline = str(AWAKE_ORIGIN + START['awake_cap_seconds'])
    command = [*worker_command(budget), str(request), str(response), deadline]
    # The native launcher execs the worker in the same process after applying the cap.
    with (WORK / 'worker_stderr.log').open('wb') as logs:
        child = os.posix_spawn(command[0], command, os.environ,
                               file_actions=[(os.POSIX_SPAWN_DUP2, logs.fileno(), 2)])
    try:
        _, outcome, usage = os.wait4(child, 0)
    except BaseException:
        os.kill(child, signal.SIGTERM)
        os.waitpid(child, 0)
        raise
    child_cpu = usage.ru_utime + usage.ru_stime
    status = os.waitstatus_to_exitcode(outcome)
    caps = {-signal.SIGPROF: 'cpu_limit', -signal.SIGXCPU: 'cpu_limit',
            -signal.SIGALRM: 'awake_limit', -signal.SIGKILL: 'worker_killed'}
    if status not in (0, *caps):
        detail = (WORK / 'worker_stderr.log').read_text()
        raise RuntimeError(f'Solver worker exited {status} for {label}: {detail}')
    result = read(response) if response.exists() else {}
    if status:
        assert 'footprint_limit_bytes' in result
        result = dict(status='CAPPED', reason=caps[status], checkpoint=result)
    request.unlink()
    response.unlink(missing_ok=True)
    return dict(label=label, cpu_seconds=round(child_cpu, 6), budget_cpu_seconds=budget,
                peak_rss_bytes=usage.ru_maxrss, **finish, **result)


def order_cases():
    for index in range(PANEL):
        for lane in range(2):
            for a, arm in enumerate(ARMS):
                for l, language in enumerate(LANGUAGES):
                    premise = PREMISES[(index + lane + a + l) % 2]
                    yield language, arm, index, premise


def summary(latest):
    counts = {p: {lang: {a: {**dict.fromkeys(STATUSES, 0), 'UNDISPATCHED': PANEL} for a in ARMS}
                   for lang in LANGUAGES} for p in PREMISES}
    for (lang, arm, _, p), result in latest.items():
        counts[p][lang][arm][result['status']] += 1
        counts[p][lang][arm]['UNDISPATCHED'] -= 1
    return counts


def dispatched_power(counts):
    return all(c['ACCEPTED'] == PANEL if arm == ARMS[0] else c['REFUTED'] >= 8
               for groups in counts.values() for group in groups.values() for arm, c in group.items())


def pilot():
    commit, amendment, builder, _ = check_freeze()
    build_launcher()
    shape = geometry()
    pairs, raw, *_ = shape
    books, _ = books_after_1911(pairs, check)
    stage0 = read(artifact('STAGE0'))
    replay_reservations(books, pairs, stage0['records'], check)
    assert union_hash(books) == stage0['final_union_sha256']
    source_draws = []
    packets = panel(books, shape, check, source_draws)
    event('panel_admitted', packets=len(packets), draws=len(source_draws))
    interrupted = read(artifact('BUILD_CHECKPOINT'))
    assert digest(interrupted['source_draws']) == digest(source_draws)
    orders = list(order_cases())
    results = interrupted['results']
    latest = {tuple(r['label']): r for r in results}
    rungs = []
    receipt = dict(freeze_commit=commit, runtime_commit=amendment, builder_commit=builder,
                   source_draws=source_draws, eye_reads=0, results=results,
                   final_union_sha256=union_hash(books), ordered_cases=len(orders), rungs=rungs)
    windows = {p: selected(raw, p) for p in PREMISES}
    enough = False
    for rung in LADDER:
        check()
        event(f'rung_{rung}_start', cpu_remaining=round(remaining(), 2))
        candidates = [key for key in orders if key[:3] in packets and
                      (key not in latest or (latest[key]['status'] == 'CAPPED'
                                             and latest[key]['budget_cpu_seconds'] < rung))]
        if rung == 300:
            # First spend the two deep slots on opposite-language, opposite-premise plants.
            priority = [('English', ARMS[0], 0, PREMISES[0]), ('Finnish', ARMS[0], 0, PREMISES[1])]
            candidates = [key for key in priority if key in candidates] + [key for key in candidates if key not in priority]
        retain = 0
        if rung == LADDER[1]:
            retain = (2 if remaining() > 2*LADDER[-1] + 4*rung + 16 else 1)*LADDER[-1]
        attempted = [r for r in results if r['budget_cpu_seconds'] == rung]
        for key in candidates:
            if remaining() < rung + retain + 8:
                break
            lang, arm, index, premise = key
            result = metered_decision(packets[key[:3]], pairs, windows[premise], rung, list(key))
            results.append(result)
            attempted.append(result)
            latest[key] = result
            save(WORK / 'pilot_progress.json', receipt)
            if arm == ARMS[0] and result['status'] == 'REFUTED':
                receipt.update(stop='a legal planted deck was refuted', powered=False, cells=summary(latest))
                save(artifact('PILOT'), receipt)
                raise AssertionError('True plant refuted')
            if len(attempted) % 16 == 0:
                event('case_checkpoint', rung=rung, attempted=len(attempted))
                save(WORK / 'pilot_progress.json', receipt)
        counts = summary(latest)
        decided = sum(r['status'] != 'CAPPED' for r in latest.values())
        enough = decided * 10 >= 9*len(orders)
        rungs.append(dict(budget=rung, scheduled=len(attempted), eligible=len(candidates),
                          accepted=sum(r['status'] == 'ACCEPTED' for r in attempted),
                          refuted=sum(r['status'] == 'REFUTED' for r in attempted),
                          capped=sum(r['status'] == 'CAPPED' for r in attempted), cumulative_decided=decided,
                          solver_cpu_seconds=round(sum(r['cpu_seconds'] for r in attempted), 6), cells=counts))
        event(f'rung_{rung}_checkpoint', scheduled=len(attempted), cumulative_decided=decided)
        save(WORK / 'pilot_progress.json', receipt)
        if enough:
            break
    powered = enough and dispatched_power(counts)
    stop = ('practice power passed' if powered else 'practice power missed at 90% decided'
            if enough else '90% decided not reached within the case and aggregate CPU budgets')
    evidence = len(rungs) == 3 and all(r['accepted'] + r['refuted'] > 0 for r in rungs[1:])
    receipt.update(powered=powered, cells=counts, stop=stop,
                   evidence_caps_resolving_at_higher_budgets=evidence,
                   packet_count=len(packets), solver_cpu_seconds=round(sum(r['cpu_seconds'] for r in results), 6))
    save(artifact('PILOT'), receipt)


def eye():
    from es1884_build import committed_rows

    commit, amendment, builder, frozen = check_freeze()
    build_launcher()
    trial = read(artifact('PILOT'))
    assert trial['powered']
    budget = trial['rungs'][-1]['budget']
    assert not (WORK / 'EYE_OPENED').exists()
    pairs, windows, _, release = geometry()
    assert remaining() >= 2*budget+8
    with (WORK / 'EYE_OPENED').open('x') as out:
        out.write(commit + '\n')
    bundle_bytes = SUPPLY.read_bytes()
    assert pin(SUPPLY, bundle_bytes) == frozen['eyes_pin_normalized_by_1886']
    bundle = json.loads(bundle_bytes)
    assert bundle['windows'] == windows and [tuple(row) for row in bundle['header']['opening_pairs']] == pairs
    assert set(map(tuple, bundle['header']['chart_release']['released_record']['cells'])) == release
    assert tuple(read(CONTRACT)['selections']['S3']['literal_compatible_backbone']) == BACKBONE
    expected = frozen['unopened_glyph_pin']
    raw = (ROOT / expected['path']).read_bytes()
    assert pin(expected['path'], raw) == expected
    assert bundle['header']['receipts']['glyphs'] == expected
    _, packet = committed_rows(raw)
    results = {}
    for premise in PREMISES:
        results[premise] = metered_decision(packet, pairs, selected(windows, premise),
                                             budget, premise, eye=True)
        save(artifact('EYE'), dict(freeze_commit=commit, runtime_commit=amendment, builder_commit=builder,
                                  glyphs=expected, input_reads=1,
                                  packet_sha256=digest(packet), results=results))


def main():
    commands = dict(stage0=intake, stage1=freeze, stage2=pilot, stage3=eye)
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage', choices=commands)
    stage = parser.parse_args().stage
    check(disk=True)
    event(stage + '_start')
    completed = False
    try:
        commands[stage]()
        completed = True
    finally:
        event(stage + '_checkpoint', end=True, complete=completed)


if __name__ == '__main__':
    main()
