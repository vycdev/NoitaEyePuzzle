"""Bounded continuation of the opened Step 1870 synthetic puzzle trials."""

from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from resource import RUSAGE_CHILDREN, getrusage
import sys
from time import process_time, sleep

import rc1879_run as archive
from ft1578_runtime import ROOT, awake, environment, free_disk, pin, read, utc, verify, write
from rc1879_moves import key_grade
from se1731_panel import checked, confirm_pushed

OUT = ROOT / 'results/jointrel_1880_20261126'
WORK = OUT / 'generated'
ASSETS = archive.ARCHIVE / 'generated/assets'
START_UTC = '2026-11-26T23:18:28+00:00'
AWAKE_LIMIT = 10800
CPU_LIMIT = 10000
READER_CPU = 1500
RESERVE = 180
ORDER = ('fi0', 'shuffle')


def record(tag):
    return OUT / f'jr1880_{tag}.json'


def cpu():
    children = getrusage(RUSAGE_CHILDREN)
    return round(process_time() + children.ru_utime + children.ru_stime, 6)


def remaining():
    return read(record('start'))['start_awake'] + AWAKE_LIMIT - awake()


def check_clock():
    if remaining() <= RESERVE:
        raise TimeoutError('Awake closeout reserve reached')


def checkpoint(tag, **details):
    left = remaining()
    row = dict(utc=utc(), awake_seconds=round(AWAKE_LIMIT - left, 3),
               remaining_awake_seconds=round(left, 3), **details)
    write(record(tag), row)
    print(tag, details.get('status'), row['awake_seconds'], flush=True)
    return row


def begin(tag):
    check_clock()
    checkpoint(f'{tag}_start', status='RUNNING', free_bytes=free_disk())


def setup():
    free_disk()
    OUT.mkdir(parents=True, exist_ok=True)
    if not record('start').exists():
        elapsed = (datetime.now(timezone.utc) - datetime.fromisoformat(START_UTC)).total_seconds()
        write(record('start'), dict(utc=START_UTC, start_awake=awake() - elapsed,
                                    hard_awake_seconds=AWAKE_LIMIT, total_cpu_budget=CPU_LIMIT,
                                    clock='CLOCK_UPTIME_RAW anchored to the initial UTC disk check'))
    environment(WORK / 'jr1880_tmp')


def ledger_check():
    ledger = ROOT / 'notes/IDEAS.md'
    research = ROOT / 'data/research-map.json'
    ledger_lines = ledger.read_text().splitlines()
    matches = [line for line in ledger_lines if 'jointrel_1880_' in line or 'BEGIN_JOINTREL_1880' in line]
    nodes = [node['id'] for node in read(research)['nodes'] if 'jointrel-1880' in node['id'] or
             any('jointrel_1880_' in row['path'] for row in node.get('evidence', []))]
    return dict(ledger=pin(ledger), research_map=pin(research), matching_rows=matches, matching_nodes=nodes,
                manual_review='Checked joint release and FI0/L1249 reader references. Step 1830 was at '
                              '720 with sites withheld. Steps 1870 and 1879 explicitly left FI0 unread.')


def stage0():
    begin('stage0')
    ledger = ledger_check()
    if ledger['matching_rows'] or ledger['matching_nodes']:
        return checkpoint('stage0', status='ALREADY_RAN', ledger=ledger, cpu_seconds=cpu())
    prior = read(archive.OUT / 'rc1879_stage0.json')
    assert prior['status'] == 'PASS'
    for spec in prior['historical'] + [prior['reader_freeze']]:
        verify(spec)
    frozen = read(archive.ARCHIVE / 'FREEZE.json')
    assert confirm_pushed(ROOT / prior['reader_freeze']['path']) == frozen['reader'] == archive.READER
    specs = {spec['path']: spec for spec in frozen['code'] + frozen['generators'] + frozen['assets']}
    for name in ('baseline', 'framing', 'sources'):
        specs[frozen[name]['path']] = frozen[name]
    for spec in read(archive.ARCHIVE / 'STAGE0.json')['generators']:
        specs.setdefault(spec['path'], spec)
    for spec in specs.values():
        verify(spec)
    assert len(specs) == prior['pinned_dependencies']
    source, prepared, starts, packets, keys = archive.intake()
    assert source['supplied'] == 600 and len(packets) == prior['packets_verified']
    assert len(keys) == prior['keys_verified']
    assert source['freeze_commit'] == confirm_pushed(archive.ARCHIVE / 'FREEZE.json')
    for tag, item in prepared.items():
        assert item['packet'] == source['cases'][tag]['packet']
        assert [sum(x is not None for x in line) for line in packets[tag]['crib']] == archive.archived_check.cuts(600)
        verify(item['domains'])
        verify(item['prefix'])
    count = 0
    for name, rows in starts.items():
        selected = archive.choose(rows.values())
        assert selected['proposal'] == archive.archived_check.proposals()[name]['selected_menu']
        for item in rows.values():
            verify(item['proposal'])
            verify(item['soft'])
            count += 1
    assert count == prior['proposal_hashes_verified'] == prior['soft_hashes_verified']
    key = keys['en0']
    replay = key_grade(packets['en0'], key, key)
    assert replay['status'] == 'exact key' and replay['replay'] == prior['round_trip']
    en0, shuffle = packets['en0'], packets['shuffle']
    assert shuffle['crib'] == en0['crib'] and shuffle['sites'] == en0['sites']
    for a, b, cut in zip(en0['ciphertext'], shuffle['ciphertext'], archive.archived_check.cuts(600), strict=True):
        assert a[:cut] == b[:cut] and Counter(a) == Counter(b)
    return checkpoint('stage0', status='PASS', packets_verified=len(packets), keys_verified=len(keys),
                      proposal_hashes_verified=count, score_hashes_verified=count,
                      dependency_hashes_verified=len(specs), round_trip=replay['replay'], ledger=ledger,
                      intake_pins=[pin(archive.OUT / 'rc1879_stage0.json'), *prior['historical']],
                      reader_freeze=prior['reader_freeze'], matched_shuffle=True, cpu_seconds=cpu())


def menus(starts, tag):
    source = 'en0' if tag == 'shuffle' else tag
    rows = starts[archive.label('l1249', source)]
    frozen = read(archive.ARCHIVE / 'FREEZE.json')
    return archive.choose(rows.values()), [checked(rows[str(i)]['proposal']) for i in frozen['starting_schedule']]


def freeze1():
    begin('freeze1')
    assert read(record('stage0'))['status'] == 'PASS'
    _, prepared, starts, _, _ = archive.intake()
    checkpoint('freeze1', status='FROZEN_BEFORE_READER', reader=archive.READER, cap_cpu_seconds=READER_CPU,
               supplied_letters=600, supplied_sites=27, order=ORDER, stage0=pin(record('stage0')),
               code=[pin(Path(__file__)), pin(ROOT / 'scripts/rc1879_moves.py')],
               cases={tag: dict(packet=prepared[tag]['packet'], domains=prepared[tag]['domains'],
                               winner=menus(starts, tag)[0]['proposal'],
                               shortlist_files=[pin(path) for path in menus(starts, tag)[1]]) for tag in ORDER},
               shortlist_rule='All 19 unmodified archived L1249 lists in original start order. '
                              'The matched shuffle uses the EN0 selection and lists, as in Step 1870.',
               verdicts={'exact key': 'Original key, physical replay of all nine messages and 98% agreement',
                         'equivalence-class key': 'Different legal key, nine-message physical replay and '
                                                  'at least 98% agreement, with differences certified by replay',
                         'wrong key': 'A returned key fails the plant criterion, or any key on a shuffle',
                         'keyless': 'Reader proof of keylessness',
                         'capped': 'Reader allowances exhausted or interrupted, unresolved'})


def configure_reader():
    import sw1791_panel

    sw1791_panel.WORK, sw1791_panel.OUT = WORK, OUT
    sw1791_panel.remaining = lambda: remaining() - RESERVE
    runner, runtime = sw1791_panel.configure()
    runtime.ASSETS = ASSETS
    original = runtime.stock.frozen.command

    def local(phase, cap, *args):
        argv = original(phase, cap, *args)
        entry = argv.index(str(ROOT / 'scripts/sw1791_panel.py'))
        argv[entry] = str(Path(__file__).resolve())
        return argv

    runtime.stock.frozen.command = local
    runner.RESERVE = runtime.RESERVE = runtime.stock.RESERVE = 0
    return runner, runtime


def worker(*args):
    import ml1870_arm
    import wr1784_rule as rule
    import wr1784_worker

    rule.WORK = WORK
    rule.ASSETS = ASSETS
    rule.SOUND_ROOT = ASSETS / 'sound-root.dylib'
    with ml1870_arm.install():
        wr1784_worker.main(*args)


def run_reader(stage, tag, item, selection, paths, packet, truth, runner):
    check_clock()
    job, output = runner.reader_job(f'jr1880_{stage}_{tag}', checked(item['packet']),
                                    checked(item['domains']), selection, paths, READER_CPU)
    try:
        while (timing := job.poll()) is None:
            sleep(0.5)
    finally:
        if job.child.returncode is None:
            job.poll(True)
    raw = read(output) or {}
    fallback_path = output.with_suffix('.fallback.json')
    fallback = read(fallback_path) or {}
    key = raw.get('key') or fallback.get('key')
    if key:
        grade = key_grade(packet, truth, key)
        status = grade['status'] if truth is not None else 'wrong key'
    elif 'PROVED_KEYLESS' in (raw.get('status'), fallback.get('status')):
        status, grade = 'keyless', None
    elif timing['status'] == 'ERROR':
        status, grade = 'reader error', None
    else:
        status, grade = 'capped', None
    return checkpoint(f'{stage}_{tag}', status=status, case=tag, grade=grade, timing=timing,
                      progress={'primary': {k: v for k, v in raw.items() if k != 'key'},
                                'fallback': {k: v for k, v in fallback.items() if k != 'key'}},
                      generated=[pin(path) for path in (output, fallback_path) if path.exists()])


def stage1():
    begin('stage1')
    frozen = read(record('freeze1'))
    revision = confirm_pushed(record('freeze1'))
    for spec in frozen['code'] + [frozen['stage0']]:
        verify(spec)
    assert frozen['order'] == list(ORDER) and frozen['cap_cpu_seconds'] == READER_CPU
    _, prepared, starts, packets, keys = archive.intake()
    runner, _ = configure_reader()
    results = {}
    for tag in ORDER:
        selection, paths = menus(starts, tag)
        inputs = frozen['cases'][tag]
        assert [pin(path) for path in paths] == inputs['shortlist_files']
        assert selection['proposal'] == inputs['winner'] and prepared[tag]['packet'] == inputs['packet']
        assert prepared[tag]['domains'] == inputs['domains']
        results[tag] = read(record(f'stage1_{tag}')) or run_reader(
            'stage1', tag, prepared[tag], selection, paths, packets[tag], keys.get(tag), runner)
    checkpoint('stage1', status='COMPLETE', freeze_commit=revision,
               cases={tag: pin(record(f'stage1_{tag}')) for tag in results},
               outcomes={tag: result['status'] for tag, result in results.items()},
               reader_cpu_seconds=sum(row['timing']['cpu_seconds'] for row in results.values()),
               cpu_seconds=cpu())


if __name__ == '__main__':
    if sys.argv[1] == 'worker':
        worker(*sys.argv[2:])
    else:
        setup()
        {'stage0': stage0, 'freeze1': freeze1, 'stage1': stage1}[sys.argv[1]]()
