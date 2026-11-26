"""Clock and controls for the synthetic W4 reader-site trial."""

from datetime import datetime, timezone
from subprocess import check_output
from sys import argv

from ft1578_runtime import ROOT, awake, environment, free_disk, pin, read, utc, verify, write

WORK = ROOT / 'generated/sitesw4_1853'
OUT = ROOT / 'results/sitesw4_1853_20261126'
START_UTC = '2026-11-26T15:41:17+00:00'
HARD_SECONDS = 12600
W4_REV = '5abe84da8baecad047673c88c349cb37cb382535'
L1249_REV = 'c97c7f58c8373ddcaeb4f0fc37cfcad976255fa9'
PRACTICE = ROOT / 'results/freesite7_1817_20261126'
REGRESSION = 'hold-en-3'


def setup():
    environment(WORK / 'tmp')
    for folder in (OUT, WORK / 'sources', WORK / 'packets', WORK / 'workers'):
        folder.mkdir(parents=True, exist_ok=True)
    if not (OUT / 'START.json').exists():
        elapsed = (datetime.now(timezone.utc) - datetime.fromisoformat(START_UTC)).total_seconds()
        write(OUT / 'START.json', dict(start_utc=START_UTC, start_awake=awake() - elapsed,
                                      clock='CLOCK_UPTIME_RAW, initial UTC anchor on the always-awake Mac',
                                      target_workers=1, worker_limit=2, hard_awake_seconds=HARD_SECONDS,
                                      disk_floor_bytes=6 << 30, free_bytes=free_disk()))


def checkpoint(name, **fields):
    elapsed = awake() - read(OUT / 'START.json')['start_awake']
    row = dict(utc=utc(), awake_seconds=round(elapsed, 3),
               remaining_awake_seconds=round(HARD_SECONDS - elapsed, 3), **fields)
    write(OUT / f'{name}.json', row)
    print(name, fields.get('status'), row['awake_seconds'], flush=True)
    return row


def begin(stage):
    end = read(OUT / 'START.json')['start_awake'] + HARD_SECONDS - 120
    if awake() >= end:
        raise TimeoutError('Reached the awake closeout allowance')
    label = f'STAGE{stage}_START'
    if not (OUT / f'{label}.json').exists():
        checkpoint(label, status='RUNNING', free_bytes=free_disk(), deadline_awake=end)
    return end


def frozen(path, revision):
    content = check_output(['git', 'show', f'{revision}:{path}'], cwd=ROOT)
    assert (ROOT / path).read_bytes() == content, path
    return pin(ROOT / path)


def checked(spec, roots=(ROOT,)):
    for root in roots:
        path = root / spec['path']
        if path.is_file():
            verify(spec, path)
            return read(path)
    raise FileNotFoundError(spec['path'])


def stage0_pins():
    from fs1795_reader import certify
    from lw1780_layout import physical
    from sw1853_audit import ledger

    begin(0)
    revisions = {
        'W4': (W4_REV, ('scripts/wr1784_rule.py', 'scripts/wr1784_run.py',
                        'scripts/wr1784_repair.py', 'scripts/wr1784_worker.py',
                        'scripts/lw1780_layout.py',
                        'results/w4repair_1784_20261125/FREEZE.json')),
        'L1249': (L1249_REV, ('scripts/fs1817_reader.py', 'scripts/fs1817_worker.py',
                              'scripts/fs1817_panels.py', 'scripts/fs1811_repair.py',
                              'scripts/fs1813_conflicts.py', 'scripts/fs1795_reader.py',
                              'results/freesite7_1817_20261126/PANEL_FREEZE.json')),
    }
    pins = {law: dict(commit=revision, files=[frozen(path, revision) for path in paths])
            for law, (revision, paths) in revisions.items()}
    # These synthetic answers have already been opened by their original runs.
    w4 = read(ROOT / 'results/w4repair_1784_20261125/DECISION_en-B.json')
    roots = (ROOT, ROOT.parent / 'NoitaEyePuzzle')
    w4_replay = physical(checked(w4['packet'], roots), checked(w4['witness'], roots), frozen_law=False)
    old = read(PRACTICE / 'STAGE0.json')['cases']['1815-certificate']['input']
    l1249 = checked(old)
    l1249_replay = certify(l1249['packet'], l1249['key'])
    for replay in (w4_replay, l1249_replay):
        assert replay['messages'] == 9 and replay['letters'] == 1027
        assert replay['forward'] and replay['reverse']
    duplicate = ledger()
    assert not duplicate['exact_duplicate'], duplicate
    checkpoint('STAGE0_PINS', status='PASS', pins=pins, duplicate_review=duplicate,
               w4=dict(packet=w4['packet'], witness=w4['witness'], replay=w4_replay),
               l1249=dict(archive=old, replay=l1249_replay))


def stage0():
    from sw1853_audit import sources

    stage0_pins()
    if not (OUT / 'BOOKS.json').exists():
        sources()
    checkpoint('STAGE0', status='PASS', audit=pin(OUT / 'BOOKS.json'), pins=pin(OUT / 'STAGE0_PINS.json'))


def regression():
    from time import process_time

    from fs1817_reader import search
    from fs1795_reader import certify
    from sw1853_reader import certify as certify_w4

    end = begin(1)
    decision = read(PRACTICE / f'STAGE2_DECISION_{REGRESSION}.json')['decision']
    data = checked(decision['input'])
    assert 'sites' not in data['packet'] and sum(x is not None for row in data['packet']['crib'] for x in row) == 840
    old_bridge = ROOT / 'generated/freesite7_1817/assets/deadline.dylib'
    spec = next(row for row in read(PRACTICE / 'PANEL_FREEZE.json')['native_assets']
                if row['path'] == str(old_bridge.relative_to(ROOT)))
    verify(spec, old_bridge)
    bridge = WORK / 'deadline.dylib'
    bridge.write_bytes(old_bridge.read_bytes())
    verify(spec, bridge)
    result_path = WORK / 'workers/regression.json'
    began = process_time()
    search(data, result_path, end, 1496, bridge)
    result = read(result_path)
    cpu = process_time() - began
    assert result['status'] == 'LEGAL_KEY', {k: v for k, v in result.items() if k != 'key'}
    replay = certify(data['packet'], result['key'])
    assert certify_w4(data['packet'], result['key']) == replay
    old_key = checked(decision['witness'])
    assert certify(data['packet'], old_key) == replay
    correct = sum(x == y for left, right in zip(old_key['plaintext'], result['key']['plaintext'], strict=True)
                  for x, y in zip(left, right, strict=True))
    checkpoint('STAGE1_REGRESSION', status='PASS', engine=L1249_REV, case=REGRESSION,
               supplied_letters=840, cpu_seconds=round(cpu, 6), match_archived=correct,
               archived_input=decision['input'], output=pin(result_path), replay=replay, key=result['key'])


if __name__ == '__main__':
    setup()
    {'stage0': stage0, 'regression': regression}[argv[1]]()
