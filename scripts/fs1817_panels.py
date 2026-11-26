"""Prepare and evaluate the opened and sealed 840-letter practice panels."""
from collections import Counter
from hashlib import sha256
import secrets
import sys
from time import sleep
from unittest.mock import patch

from fs1817_run import OUT, RULE, WORK, checkpoint, configure, prior
from fs1817_stages import DEV, commit, frozen_rule, git, grade, push, run_reader
from ft1578_runtime import ROOT, awake, free_disk, pin, read, utc, verify, write

OPEN = ('opened-en0', 'opened-fi0', 'opened-en1', 'opened-fi1')
SEALED = ('sealed-en0', 'sealed-fi0', 'sealed-en1', 'sealed-fi1')
PHASES = {3: ('opened', OPEN), 5: ('sealed', SEALED)}
OLD = ROOT / 'results/freesite_1795_20261125'
COVERAGE = ROOT / 'results/freesite2_1805_20261126/COVERAGE.json'
VAULT = WORK / 'evaluator'


def freeze(h, fit):
    paths = [
        'scripts/fs1817_checks.py', 'scripts/fs1817_panels.py', 'scripts/fs1817_sources.py',
        'scripts/fs1817_reader.py', 'scripts/fs1817_run.py', 'scripts/fs1817_stages.py',
        'scripts/fs1817_worker.py', 'scripts/fs1811_bank.py', 'scripts/fs1811_repair.py',
        'scripts/fs1813_conflicts.py', 'scripts/fs1813_joint_worker.py', 'scripts/js1789_fit.py',
        'scripts/js1789_worker.py', 'scripts/jr1787_stage0.py', 'scripts/lr1776_data.py',
        'scripts/sp1788_stage1.py', 'scripts/ho1783_run.py', 'scripts/lv1779_worker.py',
        'scripts/s83_1739_calibrate.py', 'scripts/s83_1739_work.py', 'scripts/fs1795_reader.py',
        'scripts/sh1723_footprint.c', 'scripts/sh1723_guarded_worker.py',
    ]
    receipts = [pin(path) for path in (RULE, h.adapter.FREEZE, h.reader.SCHEDULE, h.plants.FRAME)]
    assets = [pin(WORK / (ROOT / spec['path']).relative_to(prior.WORK))
              for spec in read(OUT / 'STAGE0.json')['pins']['prior_native']]
    orders = read(h.adapter.FREEZE)['start_order'][:3]
    spec = checkpoint('PANEL_FREEZE', status='FROZEN_BEFORE_DRAW', rule=pin(RULE),
                      code=[pin(ROOT / path) for path in paths], dependencies=receipts, native_assets=assets,
                      model=dict(cards=83, alphabet=27, law='L1249', layout='no-adjacent',
                                 letters=1027, supplied=sum(h.CUTS), cuts=h.CUTS),
                      fitter=fit.RULE, bank_prefix_rule='first root-consistent bank among the top 64',
                      root_cpu_per_bank=60, root_banks=64, proposal_starts=orders,
                      proposal_rule='Pick the best three-start result by hits, loss and index. Re-score '
                                    'the retained banks with this move table. Make consensus sites releasable.',
                      preparation_fallback='If fitting, root selection, or rescoring supplies no proposal, '
                                           'seed all identity move rows and leave all sites unsettled. Use '
                                           'the rank-one bank when available and an even bank otherwise.',
                      shuffle='Independently permute the supplied letters within each message of the '
                              'first English plant while retaining their counts and all ciphertext.',
                      opened_order=[*OPEN, 'opened-shuffle'], sealed_order=[*SEALED, 'sealed-shuffle'],
                      reader_cpu_limit=1500, releases_limit=6,
                      success=dict(minimum_reads=3, correct_letters=1007, exact_replays=9,
                                   residuals='certified by a legal key for the same ciphertext',
                                   shuffle='proved keyless'),
                      limits=dict(workers=1, child_hard_memory_bytes=5 << 30, free_disk_bytes=6 << 30),
                      gate_credit=False)
    commit('Freeze the synthetic 840-letter reader and fresh panel rules',
           [OUT / 'PANEL_FREEZE.json', OUT / 'STAGE2.json', *(ROOT / p for p in paths[:3])])
    revision = push()
    assert git('show', f'{revision}:{pin(OUT / "PANEL_FREEZE.json")["path"]}').stdout.encode() == (
        OUT / 'PANEL_FREEZE.json').read_bytes()
    checkpoint('PANEL_PUBLISHED', status='PUSHED', revision=revision, freeze=pin(OUT / 'PANEL_FREEZE.json'))
    return spec


def verify_freeze(frozen):
    for spec in [frozen['rule'], *frozen['code'], *frozen['dependencies'], *frozen['native_assets']]:
        verify(spec)


def lock(path, data):
    assert not path.exists(), path
    write(path, data)
    spec = pin(path)
    path.chmod(0)
    return spec


def unlock(spec):
    path = ROOT / spec['path']
    assert path.parent == VAULT and path.stat().st_mode & 0o777 == 0
    path.chmod(0o400)
    try:
        return prior.checked(spec)
    finally:
        path.chmod(0)


def packet_draw(h, frozen, books, stage):
    from fs1795_checks import blind_packet
    from fs1795_reader import certify
    from sp1788_stage1 import shuffle

    label, cohort = PHASES[stage]
    tags = [*cohort, label + '-shuffle']
    h.require_time()
    VAULT.mkdir(mode=0o700, exist_ok=True)
    seeds = {tag: secrets.randbits(128) for tag in tags}
    seed_spec = lock(VAULT / f'{label}-seeds.json', seeds)
    checkpoint(f'{label.upper()}_SEEDS', status='LOCKED_BEFORE_DRAW', seed_commitment=seed_spec)
    if stage == 5:
        commit('Commit the locked seed hash for the follow-up practice panel',
               [OUT / 'SEALED_SEEDS.json'])
        push()
    practice, books = h.practice({tag: books[tag] for tag in cohort})
    packets, answers = {}, {}
    for tag in cohort:
        h.require_time()
        with patch.object(h.plants, 'seed', lambda purpose: int.from_bytes(
                sha256(f'fs1817/{seeds[tag]}/{purpose}'.encode()).digest()[:8], 'big')):
            full, key, info = h.plants.draw(practice, books[tag], 'L1249', 'no-adjacent', tag)
        key['sites'] = full['sites']
        masked = blind_packet(full, frozen['model']['cuts'])
        assert certify(masked, key)['letters'] == 1027
        answers[tag] = lock(VAULT / f'{tag}.answer.json', dict(packet=full, key=key, draw=info))
        dest = WORK / 'inputs' / f'{tag}.blind.json'
        write(dest, masked)
        packets[tag] = pin(dest)

    parent = cohort[0]
    donor = prior.checked(packets[parent])
    null = shuffle(donor, seeds[tags[-1]])
    assert null['ciphertext'] == donor['ciphertext']
    for old, new, cut in zip(donor['crib'], null['crib'], frozen['model']['cuts'], strict=True):
        assert old[:cut] != new[:cut] and Counter(old[:cut]) == Counter(new[:cut])
        assert old[cut:] == new[cut:] and set(new[cut:]) == {None}
    dest = WORK / 'inputs' / f'{tags[-1]}.blind.json'
    write(dest, null)
    packets[tags[-1]] = pin(dest)
    return dict(packets=packets, answers=answers, seed_commitment=seed_spec, order=tags,
                matched_shuffle={tags[-1]: parent}, searches=0, answers_opened=0,
                freeze=pin(OUT / 'PANEL_FREEZE.json'), sources=pin(OUT / 'BOOKS.json'))


def prepare(h, fit, frozen, tag, packet, rule, bank_spec=None):
    from fs1811_repair import prefix
    from ji1728_run import choose
    from jl1778_outer import reset_contradiction
    from js1789_audit import fill
    from s83_1739_calibrate import check_work, collect, started
    from s83_1739_work import proposal_inputs

    supplied = prefix(packet)
    n, alphabet = packet['n'], packet['a']
    evidence = {}

    def reader_input(sites, moves, anchor, settled):
        menus = [[0] if x == anchor else list(range(n)) for x in range(alphabet)]
        return dict(packet=packet, menus=menus, proposal=dict(T=moves, sites=sites), settled=settled)

    def fallback(status, ranked=None):
        if ranked is not None and ranked['status'] == 'RANKED':
            sites = fill(ranked['banks'][0][0], ranked['used'], alphabet)
            anchor = ranked['anchor']
        else:
            sites = [2 * x for x in range(alphabet)]
            anchor = 0
        evidence['preparation_fallback'] = status
        return reader_input(sites, [list(range(n)) for _ in range(alphabet)], anchor, []), evidence

    proof = reset_contradiction(supplied)
    if proof:
        evidence['reset_proof'] = proof
        data, _ = fallback('RESET_PROOF')
        del evidence['preparation_fallback']
        return data, evidence
    else:
        if bank_spec is None:
            path = WORK / 'inputs' / 'fitter-rule.json'
            if not path.exists():
                write(path, frozen['fitter'])
            fit_receipt = fit.caps(tag, supplied, path)
            prior.checked_timing(fit_receipt['timing'])
            evidence['fit'] = fit_receipt
            ranked = fit.result(fit_receipt)
        else:
            ranked = prior.checked(bank_spec)
            evidence['archived_banks'] = bank_spec
        if ranked['status'] != 'RANKED':
            return fallback(ranked['status'])
        roots = []
        evidence['roots'] = roots
        for rank, (bank, *_scores) in enumerate(ranked['banks'][:frozen['root_banks']], 1):
            h.require_time()
            sites = fill(bank, ranked['used'], alphabet)
            stem = f'{tag}-r{rank:02}'
            source = WORK / 'inputs' / f'{stem}.proposal.json'
            output = WORK / 'inputs' / f'{stem}.root.json'
            write(source, packet | {'sites': sites})
            timing = prior.checked_timing(h.simple_worker(stem, 'root', frozen['root_cpu_per_bank'],
                                                          source, output))
            roots.append(dict(rank=rank, packet=pin(source), timing=timing,
                              output=pin(output) if output.exists() else None))
            root = read(output) if timing['status'] == 'FINISHED' else None
            if root and root['root_complete'] and root['root_consistent']:
                pair = proposal_inputs((source, output), WORK / 'inputs' / f'{stem}.prefix.json')
                break
        else:
            return fallback('NO_CONSISTENT_ROOT', ranked)
        starts = []
        evidence['starts'] = starts
        schedule = read(h.reader.SCHEDULE)['starts']
        for index in frozen['proposal_starts']:
            h.require_time()
            job = started(stem, 'native-work', index, pair, starts, WORK / 'workers')
            child = job[0]
            try:
                while (row := collect(job, h.ACTIVE)) is None:
                    sleep(.5)
            finally:
                if child.child.returncode is None:
                    child.poll(True)
            prior.checked_timing(row['timing'])
            if row['timing']['status'] == 'SESSION_LIMIT':
                raise TimeoutError(f'{tag} proposal reached the awake deadline')
            check_work(row, schedule)
            starts.append(row)
        selected = choose(starts)
        evidence['selected_start'] = selected['index']
        moves = prior.checked(selected['proposal'])['T']
        source = WORK / 'inputs' / f'{tag}.rescore-input.json'
        output = WORK / 'workers' / f'{tag}.rescore.json'
        write(source, dict(supplied=supplied, ranked=ranked, moves=moves, rule=rule))
        timing = prior.checked_timing(h.simple_worker(tag + '-rescore', 'fixed-row-rescore',
                                                      rule['rescore_cpu_seconds'], source, output))
        evidence['rescore'] = dict(input=pin(source), output=pin(output) if output.exists() else None,
                                   timing=timing)
        if timing['status'] != 'FINISHED':
            return fallback(timing['status'], ranked)
        selection = read(output)
    return reader_input(selection['sites'], moves, selection['anchor'], selection['settled']), evidence


def decisions_for(h, fit, frozen, stage, rule, intake, banks=None):
    decisions, preparation = {}, {}
    for tag in intake['order']:
        checkpoint(f'STAGE{stage}_CASE', status='RUNNING', case=tag, packet=intake['packets'][tag])
        try:
            h.require_time()
            packet = prior.checked(intake['packets'][tag])
            data, prep = prepare(h, fit, frozen, tag, packet, rule,
                                 bank_spec=banks.get(tag) if banks else None)
            preparation[tag] = prep
            decisions[tag] = run_reader(h, stage, tag, data, rule)
        except TimeoutError as error:
            decisions[tag] = dict(status='AWAKE_LIMIT', witness=None, reason=str(error))
            break

    return dict(decisions=decisions, preparation=preparation,
                unstarted=[t for t in intake['order'] if t not in decisions])


def panel_grade(h, old, stage, intake, seal):
    from fs1808_diagnose import rotated_witness

    cases = {}
    for tag, decision in seal['decisions'].items():
        if 'input' not in decision:
            cases[tag] = dict(decision=decision, qualified=False)
            continue
        if tag in intake.get('matched_shuffle', {}):
            cases[tag] = grade(old, decision)
            continue
        data = prior.checked(decision['input'])
        (anchor,) = [i for i, menu in enumerate(data['menus']) if menu == [0]]
        if stage == 4:
            evaluator = intake['answers'][tag]
            answer = dict(packet=prior.checked(evaluator['packet']), key=prior.checked(evaluator['evaluator']))
        else:
            answer = unlock(intake['answers'][tag])
        truth = rotated_witness(data['packet'], answer, anchor)
        cases[tag] = grade(old, decision, truth)
    plants = [tag for tag in intake['order'] if tag in intake['answers']]
    nulls = intake.get('matched_shuffle', {})
    passed = sum(cases.get(tag, {}).get('qualified', False) for tag in plants)
    keyless = all(cases.get(tag, {}).get('qualified', False) for tag in nulls)
    complete = all(tag in cases and cases[tag]['decision']['status'] not in ('AWAKE_LIMIT', 'SESSION_LIMIT')
                   for tag in intake['order'])
    cpu = sum(d.get('timing', {}).get('cpu_seconds', 0) for d in seal['decisions'].values())
    outcome = ('AWAKE_LIMIT' if not complete else 'DEVELOPMENT' if stage == 4 else
               'PASS' if passed >= 3 and keyless else 'STOP')
    return checkpoint(f'STAGE{stage}', status=outcome, reader_cpu_seconds=cpu, qualified=passed,
                      shuffle_keyless=keyless if nulls else None, cases=cases,
                      seal_commit=seal['seal_commit'], gate_credit=False)


def seal_decisions(h, fit, frozen, stage, rule, intake, *, banks=None, publish=False):
    result = decisions_for(h, fit, frozen, stage, rule, intake, banks)
    path = OUT / f'STAGE{stage}_SEALED.json'
    row = checkpoint(f'STAGE{stage}_SEALED', status='SEALED_BEFORE_GRADING', **result,
                     intake=pin(OUT / {3: 'OPENED_INPUTS.json', 4: 'DEVELOPMENT_INPUTS.json',
                                       5: 'SEALED_INPUTS.json'}[stage]))
    revision = commit(f'Seal synthetic practice panel {stage} before grading', [path])
    if publish:
        revision = push()
    return row | dict(seal_commit=revision)


def register_followup(h, frozen, books, result, seal):
    label = 'SEALED_INPUTS'
    intake = packet_draw(h, frozen, books, 5)
    checkpoint(label, status='SEALED_BEFORE_SEARCH', **intake)
    commit('Publish the unread follow-up panel packet hashes',
           [OUT / f'{label}.json', OUT / 'STAGE3.json'])
    inputs_commit = push()
    prior_cost = sum(sum(entry['timing']['awake_seconds'] for entry in prep.get('roots', [])) +
                     sum(entry['timing']['awake_seconds'] for entry in prep.get('starts', [])) +
                     prep.get('fit', {}).get('timing', {}).get('awake_seconds', 0) +
                     prep.get('rescore', {}).get('timing', {}).get('awake_seconds', 0)
                     for prep in seal['preparation'].values())
    measured = prior_cost + sum(d['timing']['awake_seconds'] for d in seal['decisions'].values() if 'timing' in d)
    checkpoint('SEALED_JOB', status='READY_UNSUBMITTED', inputs_commit=inputs_commit,
               inputs=pin(OUT / f'{label}.json'), expected_awake_seconds=round(measured),
               budgeted_reader_cpu_seconds=5 * frozen['reader_cpu_limit'],
               recommended_awake_seconds=max(10800, round(measured * 1.5 + 300)),
               projection='Opened serial preparation and read times. The ceiling reserves five full '
                          'reader allowances, preparation, and closeout.',
               commands=dict(solve='python -B scripts/fs1817_panels.py solve-sealed',
                             grade='python -B scripts/fs1817_panels.py grade-sealed'),
               evaluator='Solver clone receives only the five pinned masked packets and frozen assets. '
                         'Leave the mode-000 seed and answer files in the originator clone. After the five '
                         'decision hashes reach origin, the evaluator verifies them and all certificates.',
               fresh_qualified=result['qualified'], job_submitted=False)
    commit('Document the sealed practice panel job and serial time estimate', [OUT / 'SEALED_JOB.json'])
    push()


def fresh(h, fit, old, rule):
    from fs1817_sources import audited_books

    frozen = freeze(h, fit)
    books = audited_books(h)
    intake = packet_draw(h, frozen, books, 3)
    checkpoint('OPENED_INPUTS', status='SEALED_BEFORE_SEARCH', **intake)
    commit('Commit the audited source roster and five opened packet hashes',
           [OUT / 'SOURCE_CANDIDATES.json', OUT / 'BOOKS.json',
            OUT / 'OPENED_SEEDS.json', OUT / 'OPENED_INPUTS.json'])
    push()
    seal = seal_decisions(h, fit, frozen, 3, rule, intake, publish=True)
    result = panel_grade(h, old, 3, intake, seal)
    if result['status'] == 'PASS':
        register_followup(h, frozen, books, result, seal)
    else:
        checkpoint('SEALED_JOB', status='GATED', reason='Fresh opened 3/4 or shuffle requirement failed',
                   packets_drawn=0, job_submitted=False)


def development(h, fit, old, rule):
    frozen = read(OUT / 'PANEL_FREEZE.json')
    if not frozen:
        frozen = freeze(h, fit)
    coverage = read(COVERAGE)['cases']
    replay = read(OLD / 'fs1795_replay_packets.json')['replays']
    intake = dict(order=DEV, packets={tag: coverage[tag]['masked'] for tag in DEV},
                  answers={tag: replay[tag] for tag in DEV}, evidence='development only')
    banks = {tag: coverage[tag]['bank']['output'] for tag in DEV}
    checkpoint('DEVELOPMENT_INPUTS', status='PINNED', **intake, archived_banks=banks)
    seal = seal_decisions(h, fit, frozen, 4, rule, intake, banks=banks)
    panel_grade(h, old, 4, intake, seal)


def sealed_entry(action):
    """Entry points for a later authorized solver lane and separate evaluator."""
    job = read(OUT / 'SEALED_JOB.json')
    assert job['status'] == 'READY_UNSUBMITTED'
    git('fetch', 'origin', 'main')
    git('merge-base', '--is-ancestor', job['inputs_commit'], 'origin/main')
    intake = prior.checked(job['inputs'])
    frozen = prior.checked(intake['freeze'])
    if action == 'solve-sealed':
        # Use the prepared native assets from the handoff directory without copying
        # the originator's evaluator or any earlier answer artefact.
        with patch.object(prior, 'WORK', WORK):
            h, fit, _ = configure(awake() + job['recommended_awake_seconds'])
        verify_freeze(frozen)
        with patch.object(sys.modules[__name__], 'checkpoint', write_sealed_grade):
            seal_decisions(h, fit, frozen, 5, frozen_rule(), intake, publish=True)
    else:
        from fs1795_run import inspect_grade  # Expose only the independent evaluator operation.

        row = read(OUT / 'STAGE5_SEALED.json')
        path = pin(OUT / 'STAGE5_SEALED.json')['path']
        assert git('show', f'origin/main:{path}').stdout.encode() == (ROOT / path).read_bytes()
        assert not row['unstarted'] and set(row['decisions']) == set(intake['order'])
        with patch.object(sys.modules[__name__], 'checkpoint', write_sealed_grade):
            from types import SimpleNamespace
            panel_grade(None, SimpleNamespace(inspect_grade=inspect_grade), 5, intake,
                        row | dict(seal_commit=git('rev-parse', 'origin/main').stdout.strip()))


def write_sealed_grade(name, **fields):
    row = dict(utc=utc(), **fields)
    write(OUT / f'{name}.json', row)
    return row


if __name__ == '__main__':
    assert sys.argv[1] in ('solve-sealed', 'grade-sealed')
    sealed_entry(sys.argv[1])
