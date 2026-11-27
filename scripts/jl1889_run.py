"""Run the frozen 600-letter release and retiming on Noita practice puzzles."""

from collections import Counter
from pathlib import Path
from random import Random
from resource import RUSAGE_CHILDREN, getrusage
import sys
from time import process_time, sleep

from ft1578_runtime import ROOT, awake, environment, free_disk, pin, read, utc, verify, write
from jl1889_intake import ASSETS, OUT, PRIOR, READER, WORK, load_case, run_checks, stage_inputs
from jr1880_joint import enumerate_group, native_root, rank_groups
from jr1880_stages import digest
from rc1879_moves import bans, equivalent_row, key_grade
from rc1879_run import pool_grade
from se1731_panel import confirm_pushed
from wr1784_repair import menus

RESERVE = 180
DECK_CAP = READER_CAP = 1500
TRIPLE_CAP, SAMPLE_CAP = 1200, 300
PROJECTION_LIMIT = 250000
SAMPLE_SEED = 1889
QUALIFYING = ('exact key', 'equivalence-class key')


def receipt(label):
    return OUT / f'jl1889_{label}.json'


def remaining():
    start = read(receipt('start'))
    return start['start_awake'] + start['hard_awake_seconds'] - awake()


def control_cpu():
    usage = getrusage(RUSAGE_CHILDREN)
    return process_time() + usage.ru_utime + usage.ru_stime


def require_awake():
    if remaining() <= RESERVE:
        raise TimeoutError('Reached the closeout reserve of the three-hour awake clock')


def checkpoint(label, **fields):
    left = remaining()
    row = dict(utc=utc(), awake_seconds=round(10800 - left, 3), remaining_awake_seconds=round(left, 3), **fields)
    write(receipt(label), row)
    print(label, fields.get('status'), row['awake_seconds'], flush=True)
    return row


def begin(label):
    require_awake()
    checkpoint(label + '_start', status='RUNNING', free_bytes=free_disk())


def intake():
    begin('stage0')
    notes = [ROOT / 'notes' / f'{stem}_20261126.md' for stem in ('JOINTREL', 'RECALL', 'IDFLOOR')]
    ledger = ROOT / 'notes/IDEAS.md'
    research = ROOT / 'data/research-map.json'
    finding = ('1880 stopped before either English joint release. The other 600-letter studies ran the '
               'reader or held most moves fixed. Step 1830 used 720 letters and withheld sites.')
    manifest = stage_inputs(require_awake)
    checks = run_checks(manifest, require_awake)
    checkpoint('stage0', status='PASS', ledger_check=finding, references=[pin(p) for p in [ledger, research, *notes]],
               inputs=pin(receipt('inputs')), cpu_seconds=round(control_cpu(), 6), **checks)


def ranked(case):
    proposal = read(ROOT / case['selection']['proposal']['path'])
    groups, evidence = rank_groups(case['packet'], case['root'], proposal['T'])
    return proposal, groups, evidence


def freeze():
    begin('freeze')
    assert read(receipt('stage0'))['status'] == 'PASS'
    _, groups, evidence = ranked(load_case(read(receipt('inputs')), 'en1'))
    old = read(PRIOR / 'jr1880_pilot.json')['decks']['en1']
    assert evidence['core_survivors'] == {int(k): v for k, v in old['core_survivors'].items()}
    assert len(groups) == old['groups']
    lookup = dict(groups)
    triples = [tuple(r['rows']) for r in old['timed_groups'] if r['status'] == 'CAPPED']
    assert len(triples) == 2 and all(len(group) == 3 and lookup[group] == 0 for group in triples)
    sampled = Random(SAMPLE_SEED).sample([group for group, _ in groups if group not in triples], 4)
    timing = [dict(rows=g, missed_cores=lookup[g], cap=TRIPLE_CAP if g in triples else SAMPLE_CAP)
              for g in (*triples, *sampled)]
    prior = read(PRIOR / 'jr1880_freeze2.json')
    paths = [Path(__file__), ROOT / 'scripts/jl1889_intake.py',
             ROOT / 'scripts/ml1870_arm.py', ROOT / 'scripts/wr1784_repair.py',
             ROOT / 'scripts/wr1784_worker.py', ROOT / 'scripts/wr1784_runtime.py',
             ROOT / 'scripts/sw1791_panel.py', ROOT / 'scripts/rc1879_run.py', ROOT / 'scripts/if1878_floor.py',
             ROOT / 'scripts/lw1780_layout.py', ROOT / 'scripts/sh1723_footprint.c']
    checkpoint('protocol', status='FROZEN_BEFORE_ENUMERATION', practice_only=True,
               model='L1249 on 83 cards with all 27 sites supplied', supplied_letters=600,
               reader=READER, stage0=pin(receipt('stage0')), inputs=pin(receipt('inputs')),
               code=[pin(p) for p in paths], inherited=prior['dependencies'],
               ranking=prior['ranking'], enumeration=prior['enumeration'],
               stage1=dict(deck_order=['en0', 'shuffle'], deck_enumeration_cap=DECK_CAP, reader_cap=READER_CAP,
                           cap_rule='Give each group the remaining deck CPU time. Use verified schedules from a '
                           'capped group and report any unvisited groups. Read both decks regardless of recall.',
                           grading='Legal key, exact nine-message replay and at least 98% of planted letters. '
                           'Certify all residual positions by Step 1878 physical replay. Score added rows with '
                           'planted reset, text and other rows held. The shuffle passes on a keyless proof only.'),
               stage2=dict(seed=SAMPLE_SEED, samples=timing, group_count=len(groups),
                           sampling='Sample four distinct groups uniformly from the entire ranked list '
                           'excluding the two pinned triples, before any retiming. Time triples first.',
                           projection='The mean of all six charged times multiplied by 2925. Charge a capped '
                           'group its cap. With censored times this is a lower bound on the sample-based projection.'),
               stage3=dict(gate_a='EN0 reads or gains at least one replay-correct candidate',
                           gate_b='At least one pinned triple finishes before its cap and projected CPU is at most 250000',
                           long_job='jointlong_1889', max_hours=44, workers=2),
               cpu_seconds=round(control_cpu(), 6))


def frozen_protocol():
    protocol = read(receipt('protocol'))
    revision = confirm_pushed(receipt('protocol'))
    for spec in [protocol['inputs'], protocol['stage0'], *protocol['code'], *protocol['inherited']]:
        verify(spec)
    manifest = read(receipt('inputs'))
    for spec in manifest['assets']:
        verify(spec)
    for case in manifest['cases'].values():
        for spec in (case['packet'], case['root'], case['prefix'],
                     *(row[k] for row in case['lists'] for k in ('proposal', 'soft'))):
            verify(spec)
    return protocol, revision, manifest


def make_native(label):
    return native_root(ASSETS / 'sound-root.dylib', WORK / f'jl1889_{label}_native')


def release(tag, case):
    started = process_time()
    proposal, groups, evidence = ranked(case)
    pools = [dict.fromkeys(menu) for menu in menus(case['paths'], proposal)]
    packet, truth = case['packet'], case['key']
    before = pool_grade(packet, truth, pools) if truth else None
    old_size = sum(map(len, pools))
    if truth:
        old = read(ROOT / 'results/recall_1879_20261126/rc1879_stage1.json')['repairs'][tag]
        assert before == old['original_recall'] and old_size == sum(old['original_sizes'])
    additions = [dict() for _ in pools]
    tallies, samples = Counter(), []
    native = make_native(tag)
    for group, missed in groups:
        require_awake()
        left = DECK_CAP - (process_time() - started)
        if left <= 0:
            break
        solutions, stats = enumerate_group(packet, case['root'], proposal['T'], group, missed, native, left,
                                           require_awake)
        tallies[stats['status']] += 1
        if stats['status'] == 'CAPPED' or stats['solutions']:
            samples.append(stats)
        for schedule in solutions:
            for x, row in zip(group, schedule, strict=True):
                if row not in pools[x]:
                    pools[x][row] = additions[x][row] = None
        if stats['status'] == 'CAPPED':
            break
    enumerated = round(process_time() - started, 6)
    augmented = {'rankings': [list(rows) for rows in additions]}
    destination = WORK / f'jl1889_augmented_{tag}.json'
    write(destination, augmented)
    after = pool_grade(packet, truth, pools) if truth else None
    correct_by_row = None
    if truth:
        observed = bans(packet['crib'], packet['ciphertext'], packet['a'])
        correct_by_row = [sum(equivalent_row(packet, truth, x, row, observed[x]) for row in rows)
                          for x, rows in enumerate(additions)]
    seen = sum(tallies.values())
    return checkpoint(f'stage1_{tag}_release', status='COMPLETE' if seen == len(groups) and not tallies['CAPPED'] else 'CAPPED',
                      case=tag, groups=len(groups), groups_seen=seen, counts=dict(tallies),
                      capped_or_solution_groups=samples, ranking_sha256=digest(groups), ranking=evidence,
                      prior_menu_size=old_size, prior_recall=before, augmented_recall=after,
                      candidates_added=sum(map(len, additions)), additions_by_row=list(map(len, additions)),
                      correct_candidates_added=sum(correct_by_row) if truth else None,
                      correct_additions_by_row=correct_by_row, additions=pin(destination),
                      additions_content_sha256=digest(augmented), enumeration_cpu_seconds=enumerated,
                      release_cpu_seconds=round(process_time() - started, 6))


def configure_reader(awake_remaining, work=WORK):
    import sw1791_panel

    sw1791_panel.WORK, sw1791_panel.OUT = work, OUT
    sw1791_panel.remaining = awake_remaining
    runner, runtime = sw1791_panel.configure()
    runtime.ASSETS = ASSETS
    original = runtime.stock.frozen.command

    def local(phase, cap, *args):
        argv = original(phase, cap, *args)
        entry = argv.index(str(ROOT / 'scripts/sw1791_panel.py'))
        argv[entry:entry + 2] = [str(Path(__file__).resolve()), 'worker', str(work)]
        return argv

    runtime.stock.frozen.command = local
    runner.RESERVE = runtime.RESERVE = runtime.stock.RESERVE = 0
    return runner


def worker(work, *args):
    import ml1870_arm
    import wr1784_rule as rule
    import wr1784_worker

    rule.WORK = Path(work)
    rule.ASSETS = ASSETS
    rule.SOUND_ROOT = ASSETS / 'sound-root.dylib'
    with ml1870_arm.install():
        wr1784_worker.main(*args)


def run_reader(tag, case, additions, runner):
    spec = case['item']
    job, output = runner.reader_job(f'jl1889_{tag}', ROOT / spec['packet']['path'], ROOT / spec['domains']['path'],
                                    case['selection'], [*case['paths'], ROOT / additions['path']], READER_CAP)
    try:
        while (timing := job.poll()) is None:
            sleep(0.5)
    finally:
        if job.child.returncode is None:
            job.poll(True)
    fallback = output.with_suffix('.fallback.json')
    states = [read(path) or {} for path in (output, fallback)]
    key = next((state['key'] for state in states if state.get('key')), None)
    grade = key_grade(case['packet'], case['key'], key) if key else None
    if key:
        status = grade['status'] if case['key'] else 'key on shuffle'
    elif any(state.get('status') == 'PROVED_KEYLESS' for state in states):
        status = 'keyless'
    elif timing['status'] == 'ERROR':
        status = 'reader error'
    else:
        status = 'capped'
    return dict(status=status, grade=grade, timing=timing, reader_states=[state.get('status') for state in states],
                generated=[pin(path) for path in (output, fallback) if path.exists()])


def stage1():
    begin('stage1')
    started = control_cpu()
    protocol, revision, manifest = frozen_protocol()
    assert protocol['stage1']['deck_enumeration_cap'] == DECK_CAP
    assert protocol['stage1']['reader_cap'] == READER_CAP
    runner = configure_reader(lambda: remaining() - RESERVE)
    results = {}
    for tag in protocol['stage1']['deck_order']:
        require_awake()
        spec = manifest['cases'][tag]
        if 'answer' in spec:
            verify(spec['answer'])
        case = load_case(manifest, tag, grade=True)
        expanded = release(tag, case)
        require_awake()
        reader = run_reader(tag, case, expanded['additions'], runner)
        checkpoint(f'stage1_{tag}_reader', case=tag, **reader)
        results[tag] = dict(release=pin(receipt(f'stage1_{tag}_release')), reader=pin(receipt(f'stage1_{tag}_reader')))
    plant = read(receipt('stage1_en0_release'))
    control = read(receipt('stage1_shuffle_release'))
    same_additions = plant['additions_content_sha256'] == control['additions_content_sha256']
    if plant['status'] == control['status'] == 'COMPLETE':
        assert same_additions
    checkpoint('stage1', status='COMPLETE', freeze_commit=revision, decks=results,
               same_additions=same_additions, cpu_seconds=round(control_cpu() - started, 6))


def stage2():
    begin('stage2')
    assert read(receipt('stage1'))['status'] == 'COMPLETE'
    started = control_cpu()
    protocol, revision, manifest = frozen_protocol()
    case = load_case(manifest, 'en1')
    proposal, groups, _ = ranked(case)
    ranked_index = {group: (i, missed) for i, (group, missed) in enumerate(groups, 1)}
    plan = protocol['stage2']
    assert len(groups) == plan['group_count']
    native = make_native('en1_timing')
    trials = []
    for index, sample in enumerate(plan['samples']):
        require_awake()
        group = tuple(sample['rows'])
        rank, missed = ranked_index[group]
        cap = sample['cap']
        assert missed == sample['missed_cores']
        _, stats = enumerate_group(case['packet'], case['root'], proposal['T'], group, missed, native, cap,
                                   require_awake)
        charged = cap if stats['status'] == 'CAPPED' else stats['cpu_seconds']
        trials.append(dict(stats, group_rank=rank, cap_cpu_seconds=cap, charged_cpu_seconds=charged,
                           pinned_triple=index < 2))
        checkpoint(f'stage2_group{index + 1}', status=stats['status'], trial=trials[-1])
    projection = sum(row['charged_cpu_seconds'] for row in trials) * len(groups) / len(trials)
    checkpoint('stage2', status='COMPLETE', freeze_commit=revision, trials=trials, groups=len(groups),
               projection_cpu_seconds=round(projection, 6),
               censored_projection=any(row['status'] == 'CAPPED' for row in trials),
               pinned_triples_finished=sum(row['status'] != 'CAPPED' and row['cpu_seconds'] < row['cap_cpu_seconds']
                                           for row in trials[:2]), cpu_seconds=round(control_cpu() - started, 6))


def stage3():
    begin('stage3')
    metrics = read(receipt('stage2'))
    en0 = read(receipt('stage1_en0_reader'))
    releases = read(receipt('stage1_en0_release'))
    gate_a = en0['status'] in QUALIFYING or releases['correct_candidates_added'] > 0
    gate_b = (metrics['pinned_triples_finished'] > 0 and metrics['projection_cpu_seconds'] <= PROJECTION_LIMIT)
    checkpoint('stage3', status='WRAPPER_REQUIRED' if gate_a and gate_b else 'GATES_NOT_MET',
               en0_reader=en0['status'], en0_correct_candidates_added=releases['correct_candidates_added'],
               projection_cpu_seconds=metrics['projection_cpu_seconds'],
               pinned_triples_finished=metrics['pinned_triples_finished'], gate_a=gate_a, gate_b=gate_b,
               projection_limit_cpu_seconds=PROJECTION_LIMIT, job_requested=False)


if __name__ == '__main__':
    action, *args = sys.argv[1:]
    if action == 'worker':
        worker(*args)
    else:
        environment(WORK / 'jl1889_tmp')
        try:
            {'intake': intake, 'freeze': freeze, 'stage1': stage1, 'stage2': stage2, 'stage3': stage3}[action]()
        except Exception as error:
            checkpoint(f'{action}_error', status='STOPPED', error=f'{type(error).__name__}: {error}')
            raise
