"""Run the sites-withheld synthetic release comparisons for step 1830."""
from datetime import datetime, timezone
from pathlib import Path
import os
from shutil import copy2, disk_usage
import stat
import subprocess
import sys
from unittest.mock import patch

from ft1578_runtime import ROOT, awake, environment, free_disk, pin, read, utc, verify, write

WORK = ROOT / 'generated/freesite9_1830'
OUT = ROOT / 'results/freesite9_1830_20261126'
OLD = ROOT / 'results/freesite7_1817_20261126'
RECENT = ROOT / 'results/freesite8_1822_20261126'
RECENT_WORK = ROOT / 'generated/freesite8_1822'
HANDOFF = ROOT / 'results/sealpanel_1820_20261126/VAULT_HANDOFF.json'
LANE3 = ROOT.parent / 'NoitaEyePuzzle-lane3'
FREEZE_REV = 'c97c7f58c'
PANEL_REV = 'c57174835'
RECENT_REV = '2cdea71f0'
START_UTC = '2026-11-26T10:31:08+00:00'
LIMIT = 12600
CLOSEOUT = 180
STAGE_LIMITS = (2100, 3300, 4800)


def start():
    OUT.mkdir(exist_ok=True)
    WORK.mkdir(parents=True, exist_ok=True)
    path = OUT / 'START.json'
    if not path.exists():
        start_utc = os.environ.get('FS1830_START_UTC', START_UTC)
        elapsed = (datetime.now(timezone.utc) - datetime.fromisoformat(start_utc)).total_seconds()
        write(path, dict(start_utc=start_utc, start_awake=awake() - elapsed,
                         clock='CLOCK_UPTIME_RAW', hard_awake_seconds=LIMIT, worker_limit=1,
                         initial_df_available='116 GiB', measured_free_bytes=disk_usage(ROOT).free,
                         free_disk_floor=6 << 30, pre_exec_footprint_ceiling=5 << 30))
    return read(path)


def remaining():
    return start()['start_awake'] + LIMIT - awake()


def checkpoint(name, **fields):
    row = dict(utc=utc(), awake_seconds=round(LIMIT - remaining(), 3),
               remaining_awake_seconds=round(remaining(), 3), **fields)
    write(OUT / f'{name}.json', row)
    print(name, row.get('status'), row['awake_seconds'], flush=True)
    return row


def begin(stage):
    name = f'STAGE{stage}_START'
    row = read(OUT / f'{name}.json')
    now = awake()
    end = min(now + remaining() - CLOSEOUT,
              (start()['start_awake'] if stage == 0 else now) +
              (STAGE_LIMITS[stage] if stage < 3 else LIMIT))
    if row:
        end = row['deadline_awake']
    if end <= now:
        raise TimeoutError(f'Stage {stage} awake deadline reached')
    if not row:
        checkpoint(name, status='RUNNING', free_bytes=free_disk(), deadline_awake=end)
    return end


def git(*args, check=True):
    return subprocess.run(['git', *map(str, args)], cwd=ROOT, capture_output=True,
                          check=check, timeout=60).stdout


def track(path, revision):
    assert git('show', f'{revision}:{path.relative_to(ROOT)}') == path.read_bytes(), path
    return read(path)


def publish(message, paths):
    from fs1817_stages import commit, push

    commit(message, paths)
    revision = push()
    for path in paths:
        assert git('show', f'{revision}:{path.relative_to(ROOT)}') == path.read_bytes(), path
    return revision


def checked(spec, path=None):
    return read(ROOT / verify(spec, path)['path'])


def configure(end):
    import fs1808_run as base

    with patch.multiple(base, WORK=WORK, OUT=OUT, PRIOR_WORK=WORK):
        h, fit, old = base.configure(end)
    h.adapter.WORKER = ROOT / 'scripts/fs1830_worker.py'
    return h, fit, old


def ledger():
    import re

    pattern = re.compile(r'randomi[sz]ed.{0,35}releas|joint.{0,20}release|release portfolio|random.{0,25}scope', re.I)
    paths = [ROOT / name for name in ('notes/IDEAS.md', 'data/research-map.json', 'research-map.html')]
    paths += sorted((ROOT / 'notes/pending').glob('*.md'))
    evidence = []
    for path in paths:
        hits = [number for number, line in enumerate(path.read_text().splitlines(), 1) if pattern.search(line)]
        evidence.append(pin(path) | {'hits': hits})
    return dict(pattern=pattern.pattern, files=evidence,
                finding='No earlier randomized or joint release portfolio for the 1817 reader was found')


def precheck(end):
    from fs1795_reader import certify

    git('merge-base', '--is-ancestor', FREEZE_REV, 'origin/main')
    git('merge-base', '--is-ancestor', RECENT_REV, 'origin/main')
    freeze = track(OLD / 'PANEL_FREEZE.json', FREEZE_REV)
    for spec in (freeze['rule'], *freeze['code'], *freeze['dependencies']):
        path = ROOT / spec['path']
        verify(spec)
        assert git('show', f'{FREEZE_REV}:{spec["path"]}') == path.read_bytes(), path
    native = []
    stage0_pins = track(RECENT / 'STAGE0_PINS.json', RECENT_REV)
    native_1822 = {Path(spec['path']).relative_to(RECENT_WORK.relative_to(ROOT)): spec
                   for spec in stage0_pins['native_assets']}
    for spec in freeze['native_assets']:
        tail = (ROOT / spec['path']).relative_to(ROOT / 'generated/freesite7_1817')
        actual = ROOT / verify(spec, ROOT / native_1822[tail]['path'])['path']
        assert native_1822[tail]['sha256'] == spec['sha256']
        dest = WORK / tail
        dest.parent.mkdir(parents=True, exist_ok=True)
        copy2(actual, dest)
        native.append(verify(spec, dest))
    evidence = []
    for stage, intake_name in ((2, 'PILOT_INPUTS'), (3, 'FRESH_INPUTS')):
        intake = track(RECENT / f'{intake_name}.json', RECENT_REV)
        sealed = track(RECENT / f'STAGE{stage}_SEALED.json', RECENT_REV)
        scored = track(RECENT / f'STAGE{stage}.json', RECENT_REV)
        for tag, spec in intake['packets'].items():
            evidence.append(verify(spec))
            if tag in sealed['decisions']:
                decision = sealed['decisions'][tag]
                assert decision == scored['cases'][tag]['decision']
                for field in ('input', 'output', 'witness'):
                    if decision.get(field):
                        evidence.append(verify(decision[field]))
                data = checked(decision['input'])
                assert data['packet'] == checked(spec), tag
    known_spec = track(RECENT / 'STAGE0.json', RECENT_REV)['known']['input']
    known = checked(known_spec)
    roundtrip = certify(known['packet'], known['key'])
    assert roundtrip == dict(messages=9, letters=1027, forward=True, reverse=True)
    assert awake() < end
    return checkpoint('STAGE0_PINS', status='VERIFIED', reader_revision=FREEZE_REV,
                      rule=verify(freeze['rule']), freeze=pin(OLD / 'PANEL_FREEZE.json'),
                      native=native, stage1822=evidence, roundtrip=roundtrip,
                      known_key_input=known_spec, ledger=ledger())


def grade_1820():
    import fs1817_panels as frozen
    import fs1795_run as prior_grade

    git('fetch', 'origin', 'main')
    origin = git('rev-parse', 'origin/main').decode().strip()
    git('merge-base', '--is-ancestor', PANEL_REV, origin)
    seal_path = OLD / 'STAGE5_SEALED.json'
    seal = track(seal_path, origin)
    assert seal == track(seal_path, PANEL_REV)
    intake = checked(seal['intake'])
    assert not seal['unstarted'] and set(seal['decisions']) == set(intake['order'])
    decision_files = []
    for tag in intake['order']:
        path = OLD / f'STAGE5_DECISION_{tag}.json'
        assert track(path, origin) == track(path, PANEL_REV)
        assert read(path)['decision'] == seal['decisions'][tag], tag
        decision_files.append(pin(path))
    handoff = track(HANDOFF, PANEL_REV)
    copied = {}
    assert {spec['path']: spec for spec in handoff['grader_inputs']} == {
        row[field]['path']: row[field] for row in seal['decisions'].values()
        for field in ('input', 'output', 'witness') if row.get(field)}
    for spec in handoff['grader_inputs']:
        rel = Path(spec['path'])
        origin_file = LANE3 / rel
        if (ROOT / rel).exists():
            origin_file = ROOT / rel
        dest = WORK / 'grade1820' / rel.relative_to('generated/freesite7_1817')
        dest.parent.mkdir(parents=True, exist_ok=True)
        verify(spec, origin_file)
        copy2(origin_file, dest)
        copied[spec['path']] = verify(spec, dest)
    vault = [*intake['answers'].values(), intake['seed_commitment']]
    assert set(handoff['source_modes']) == {spec['path'] for spec in vault}
    assert intake['seed_commitment'] == track(OLD / 'SEALED_SEEDS.json', origin)['seed_commitment']
    vault_paths = [ROOT / spec['path'] for spec in vault]
    assert all(path.parent == frozen.VAULT and not path.is_symlink() and
               stat.S_IMODE(path.stat().st_mode) == 0 for path in vault_paths)
    lifted = []
    try:
        for path in vault_paths:
            path.chmod(stat.S_IRUSR)
            lifted.append(path)
        vault_pins = [verify(spec) for spec in vault]
    finally:
        for path in lifted:
            path.chmod(0)
    # Leave mode 000 so the frozen evaluator applies and restores its own answer lift.
    frozen_checked = frozen.prior.checked
    frozen_inspect = prior_grade.inspect_grade

    def redirected(spec):
        return frozen_checked(copied.get(spec['path'], spec))

    def inspect(packet, planted, decision):
        witness = decision.get('witness')
        adjusted = decision | {'witness': copied[witness['path']]} if witness else decision
        return frozen_inspect(packet, planted, adjusted)

    def receipt(name, **fields):
        assert name == 'STAGE5'
        return checkpoint('GRADE1820', **fields, origin_verified=origin, origin_seal=pin(seal_path),
                          decision_files=decision_files, copied_grader_inputs=copied,
                          five_vault_digests_verified=vault_pins, modes_restored='000')

    # Invoke the original entry point, redirecting only copied reads and the receipt write.
    with patch.object(frozen.prior, 'checked', redirected), \
         patch.object(prior_grade, 'inspect_grade', inspect), \
         patch.object(frozen, 'write_sealed_grade', receipt):
        frozen.sealed_entry('grade-sealed')
    assert all(stat.S_IMODE(path.stat().st_mode) == 0 for path in vault_paths)
    return read(OUT / 'GRADE1820.json')


def stage0():
    end = begin(0)
    precheck(end)
    try:
        grade_1820()
    except (OSError, ValueError, AssertionError, subprocess.SubprocessError) as error:
        checkpoint('GRADE1820', status='UNAVAILABLE', error=repr(error),
                   disposition='Digest mismatches void the panel; no scientific substitute grade')
    revision = publish('Grade the sealed step 1820 practice panel', [OUT / 'GRADE1820.json'])
    checkpoint('STAGE0', status='COMPLETE', grade_revision=revision, grade=pin(OUT / 'GRADE1820.json'))



def reader_attempt(h, name, data, ceiling, units):
    from fs1795_reader import certify
    from fs1815_run import checked_timing

    packet, menus = data['packet'], data['menus']
    assert 'sites' not in packet
    (anchor,) = [i for i, menu in enumerate(menus) if menu == [0]]
    assert all(menu == list(range(packet['n'])) for i, menu in enumerate(menus) if i != anchor)
    source = WORK / 'inputs' / f'{name}.json'
    output = WORK / 'workers' / f'{name}.json'
    assert not output.exists(), output
    write(source, data | {'release_units': units})
    # Match the pinned reader launcher cushions while counting total child CPU.
    timing = checked_timing(h.simple_worker(name, 'release-scope', ceiling - 4,
                                            source, output, h.ACTIVE, ceiling - 9))
    assert timing['cpu_seconds'] <= ceiling, timing
    result = read(output) or {}
    status = result.get('status') if timing['status'] == 'FINISHED' else timing['status']
    if result.get('candidates'):
        attempt, = result['candidates']
        assert attempt['units'] == units
    replay, witness = None, None
    if result.get('status') == 'LEGAL_KEY':
        key = result['key']
        assert all(site in menu for site, menu in zip(key['sites'], menus, strict=True))
        replay = certify(packet, key)
        assert replay == dict(messages=9, letters=1027, forward=True, reverse=True)
        path = output.with_suffix('.witness.json')
        write(path, key)
        witness = pin(path)
        status = 'LEGAL_KEY'
    return dict(status=status, input=pin(source), output=pin(output) if output.exists() else None,
                witness=witness, replay=replay, timing=timing, units=units, ceiling=ceiling,
                candidates=result.get('candidates', []), proof=result.get('proof'),
                reader_cpu_seconds=result.get('cpu_seconds'))


def stage1():
    from random import Random

    assert read(OUT / 'STAGE0.json')['status'] == 'COMPLETE'
    end = begin(1)
    h, _, _ = configure(end)
    baseline = track(RECENT / 'STAGE3.json', RECENT_REV)
    cases = {}
    for tag in ('fresh-en0', 'fresh-en1'):
        case = baseline['cases'][tag]
        data = checked(case['decision']['input'])
        trace = checked(case['decision']['output'])
        wrong = {row['id'] for row in case['wrong_pins']}
        groups = {row['id'] for row in trace['groups']}
        assert len(wrong) == 2 and wrong <= groups
        record = dict(input=case['decision']['input'], wrong=case['wrong_pins'],
                      wrong_ids=sorted(wrong), correct_ids=sorted(groups - wrong), trials={})
        cases[tag] = record
        checkpoint('STAGE1_CURRENT', status='RUNNING', case=tag, extra_holds=0)
        record['trials'][0] = reader_attempt(h, f'oracle-{tag}-k0', data, 1200,
                                             [[group] for group in sorted(wrong)])
        checkpoint('STAGE1_PROGRESS', status='RUNNING', cases=cases)

    oracle_passes = [tag for tag, case in cases.items() if case['trials'][0]['witness']]
    seed = 1830
    rng = Random(seed)
    for tag in oracle_passes:
        case = cases[tag]
        extras = rng.sample(case['correct_ids'], 8)
        for k in (4, 8):
            if awake() >= end - 30:
                case['trials'][k] = dict(status='STAGE_AWAKE_LIMIT')
                continue
            release = sorted(case['wrong_ids'] + extras[:k])
            checkpoint('STAGE1_CURRENT', status='RUNNING', case=tag, extra_holds=k)
            case['trials'][k] = reader_attempt(h, f'oracle-{tag}-k{k}', checked(case['input']),
                                                900, [[group] for group in release])
            checkpoint('STAGE1_PROGRESS', status='RUNNING', cases=cases)
    checkpoint('STAGE1', status='ORACLE_POWERED' if oracle_passes else 'SEARCH_SIZE_WALL',
               evaluator_guided=True, extra_release_seed=seed, cases=cases, oracle_passes=oracle_passes,
               reader_cpu_seconds=sum(trial.get('timing', {}).get('cpu_seconds', 0)
                                      for case in cases.values() for trial in case['trials'].values()))


if __name__ == '__main__':
    start()
    environment(WORK / 'tmp')
    {'0': stage0, '1': stage1}[sys.argv[1]]()
