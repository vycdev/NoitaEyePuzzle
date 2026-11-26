"""Check, cost, freeze and run the joint release on synthetic puzzle decks."""

from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
from random import Random
import sys
from time import process_time

from el1774_model import proposal
from fm1577_common import encrypt
from ft1578_runtime import ROOT, awake, pin, read, verify, write
from jr1880_joint import enumerate_group, native_root, rank_groups, toy
from jr1880_run import (ASSETS, CPU_LIMIT, OUT, READER_CPU, RESERVE, WORK, archive, begin,
                        check_clock, checkpoint, configure_reader, cpu, menus, record,
                        remaining, run_reader, setup)
from rc1879_moves import bans, equivalent_row, key_grade, prefix_messages, row_legal
from se1731_panel import checked, confirm_pushed
from wr1784_repair import masks_for, menus as reader_menus

DECKS = ('en0', 'en1', 'shuffle')
GROUP_CAP = 90
STAGE2_CPU = 2350
READER_RESERVE = 4 * READER_CPU
QUALIFYING = ('exact key', 'equivalence-class key')


def work_file(name):
    return WORK / f'jr1880_{name}.json'


def phase_guard(limit):
    start = process_time()
    until = awake() + remaining() - RESERVE

    def check():
        if process_time() - start >= limit:
            raise TimeoutError('Stage 2 CPU reserve for the reader')
        if awake() >= until:
            raise TimeoutError('Awake closeout reserve reached')

    return check


def fresh_native():
    return native_root(ASSETS / 'sound-root.dylib', WORK / 'jr1880_joint_native')


def cases():
    _, prepared, starts, packets, keys = archive.intake()
    return {tag: dict(packet=packets[tag], key=keys.get(tag), item=prepared[tag],
                      selection=menus(starts, tag)[0], paths=menus(starts, tag)[1],
                      root=read(checked(prepared[tag]['domains']))) for tag in (*DECKS, 'fi0')}


def controlled_errors(packet, truth, rng, size):
    usage = Counter(x for message in prefix_messages(packet) for x, _ in message[:-1])
    eligible = sorted(x for x, count in usage.items() if x and count >= 9)
    letters = tuple(sorted(rng.sample(eligible, size)))
    rows = truth['T'].copy()
    forbidden = bans(packet['crib'], packet['ciphertext'], packet['a'])
    for x in letters:
        for _ in range(128):
            row = proposal('L1249', x, rng)
            if (row != rows[x] and row_legal(row, x, packet['sites'], packet['n'], forbidden[x])
                    and not equivalent_row(packet, truth, x, row, forbidden[x])):
                rows[x] = row
                break
        else:
            raise AssertionError(f'Unable to draw a wrong legal row for {x}')
    return rows, letters


def positive(tag, case, index, native, check):
    started = process_time()
    seed = 18801000 + index
    size = 2 + index % 2
    packet, truth = case['packet'], case['key']
    rows, corrupted = controlled_errors(packet, truth, Random(seed), size)
    ranked, evidence = rank_groups(packet, case['root'], rows)
    visited = []
    survivors = [(group, missed) for group, missed in ranked if not missed]
    control_rank = next(i for i, (group, missed) in enumerate(survivors, 1) if group == corrupted)
    recovered = None
    for group, missed in survivors:
        check()
        schedules, status = enumerate_group(packet, case['root'], rows, group, missed, native,
                                           GROUP_CAP, check)
        visited.append(status)
        # A simultaneous replacement must replay the entire planted text and
        # reset. Scoring is separate from selection and enumeration.
        if set(corrupted) <= set(group):
            planted_group = tuple(tuple(truth['T'][x]) for x in group)
            if planted_group in schedules:
                replay = key_grade(packet, truth, truth)
                assert replay['status'] == 'exact key'
                recovered = dict(group=group, replay=replay['replay'], how='planted schedule')
            else:
                for replacement in schedules:
                    repaired = rows.copy()
                    for x, row in zip(group, replacement, strict=True):
                        repaired[x] = list(row)
                    candidate = key_grade(packet, truth, truth | {'T': repaired})
                    if candidate['status'] in QUALIFYING:
                        recovered = dict(group=group, replay=candidate['replay'], how='replay-equivalent schedule')
                        break
        if recovered or group == corrupted or status['status'] == 'CAPPED':
            break
    return dict(deck=tag, seed=seed, wrong_rows=corrupted, true_group_rank=control_rank,
                core_survivors=evidence['core_survivors'], visited=visited, restored=recovered,
                cpu_seconds=round(process_time() - started, 6))


def controls():
    begin('controls')
    assert read(record('stage1_fi0'))['status'] != 'reader error'
    check = phase_guard(600)
    native = fresh_native()
    tiny = []
    for index in range(20):
        check()
        tiny.append(toy(18800101 + index, 9 + index % 5, 2 + index % 2, native))
    data = cases()
    full = []
    for index in range(10):
        tag = ('en0', 'fi0')[index // 5]
        print('positive control', index, tag, flush=True)
        full.append(positive(tag, data[tag], index, native, check))
    successes = sum(row['restored'] is not None for row in full)
    checkpoint('controls', status='PASS' if successes >= 8 else 'CONTROL_MISS', toys=tiny, positives=full,
               toy_agreements=len(tiny), positives_restored=successes, positive_threshold=8,
               cpu_seconds=cpu())


def retrieve_ranked(case):
    proposal = read(checked(case['selection']['proposal']))
    groups, evidence = rank_groups(case['packet'], case['root'], proposal['T'])
    return proposal, groups, evidence


def pilot_groups(groups):
    pairs = [g for g in groups if len(g[0]) == 2]
    triples = [g for g in groups if len(g[0]) == 3]
    third = pairs[1] if pairs[1][1] == 0 and triples[1][1] else triples[1]
    return [pairs[0], triples[0], third]


def pilot():
    begin('pilot')
    control = read(record('controls'))
    assert control['status'] == 'PASS'
    check = phase_guard(len(DECKS) * 3 * GROUP_CAP + 30)
    native = fresh_native()
    data = cases()
    trials = {}
    for tag in DECKS:
        check()
        start = process_time()
        case = data[tag]
        proposal, groups, evidence = retrieve_ranked(case)
        rank_cpu = process_time() - start
        samples = []
        for group, missed in pilot_groups(groups):
            check()
            _, stats = enumerate_group(case['packet'], case['root'], proposal['T'], group, missed,
                                       native, GROUP_CAP, check)
            # The cost pilot records counts and times only. Its candidates are discarded.
            samples.append({k: v for k, v in stats.items() if k != 'solutions'})
        survivor_total = sum(evidence['core_survivors'].values())
        survivor_max = max((s['cpu_seconds'] for s in samples if s['missed_cores'] == 0), default=0)
        rejected_max = max((s['cpu_seconds'] for s in samples if s['missed_cores']), default=0.00001)
        rough = rank_cpu + 2 * (survivor_total * survivor_max + (len(groups) - survivor_total) * rejected_max)
        worst = rank_cpu + survivor_total * GROUP_CAP + max(0.05, 2 * len(groups) * rejected_max)
        trials[tag] = dict(timed_groups=samples, ranking_cpu_seconds=round(rank_cpu, 6),
                           groups=len(groups), core_survivors=evidence['core_survivors'],
                           projected_cpu_seconds=round(rough, 6), cap_based_cpu_seconds=round(worst, 6))
        print(tag, evidence['core_survivors'], [s['cpu_seconds'] for s in samples], flush=True)
    prior = sum(read(record(name))['cpu_seconds'] for name in ('stage0', 'launch_error_stage1', 'controls'))
    stage1 = read(record('stage1'))
    if stage1 is not None:
        prior += stage1['cpu_seconds']
    else:
        prior += read(record('stage1_fi0'))['timing']['cpu_seconds'] + READER_CPU + 20
    spent = cpu()
    available_cpu = min(STAGE2_CPU - control['cpu_seconds'] - spent, CPU_LIMIT - prior - spent - READER_RESERVE)
    available_awake = remaining() - RESERVE - READER_RESERVE
    projected = sum(row['projected_cpu_seconds'] for row in trials.values())
    worst = sum(row['cap_based_cpu_seconds'] for row in trials.values())
    can_run = projected <= min(available_cpu, available_awake) and all(
        row['status'] != 'CAPPED' for case in trials.values() for row in case['timed_groups'])
    checkpoint('pilot', status='FIT' if can_run else 'COST_STOP', decks=trials,
               projection='Twice the slowest observed CPU for each core-survival status, plus rank time. '
                          'The cap-based total is a separate upper-budget diagnostic.',
               projected_total_cpu_seconds=round(projected, 6), cap_based_total_cpu_seconds=round(worst, 6),
               reader_cpu_reserved=READER_RESERVE, cpu_available=round(available_cpu, 6),
               awake_available=round(available_awake, 6), cpu_seconds=spent)


def freeze2():
    begin('freeze2')
    prior = read(record('pilot'))
    assert prior['status'] in ('FIT', 'COST_STOP')
    script = Path(__file__).resolve()
    checkpoint('freeze2', status='FROZEN_BEFORE_JOINT_RELEASE',
               dependencies=[pin(script), pin(script.with_name('jr1880_joint.py')),
                             pin(script.with_name('jr1880_run.py')), pin(script.with_name('rc1879_moves.py')),
                             pin(script.with_name('rr1702_solver.py')), pin(script.with_name('eh1708_solver.py')),
                             pin(archive.OUT / 'rc1879_stage1.json'), pin(record('freeze1')),
                             pin(record('stage1_fi0')), pin(record('controls')), pin(record('pilot'))],
               deck_order=DECKS, group_sizes=(2, 3), group_cpu_cap=GROUP_CAP,
               group_stage_cpu_cap=STAGE2_CPU, total_cpu_cap=CPU_LIMIT,
               pilot_decision=prior['status'],
               ranking='Take the archived winning schedule. Use inclusion-minimal prefix path '
                       'conflicts in both directions. Rank all pairs before all triples. Within a size, '
                       'sort by fewer missed conflict sets, higher sum of reciprocal core-size row weights, '
                       'higher count of row applications preceding each message’s first free-reset conflict, '
                       'then lexicographic row tuple. A missed core proves the group has no replacement.',
               enumeration='Keep all other rows fixed. Intersect prefix-only root and exact segment '
                           'constraints with W4 native propagation when it finishes. Enumerate L1249 supports '
                           'and cycles and validate every surviving joint schedule against all 600 observations '
                           'with the reset deck free. Union projected rows after all archived lists.',
               cases={tag: dict(winner=case['selection']['proposal'], packet=case['item']['packet'],
                                root=case['item']['domains'], lists=[pin(p) for p in case['paths']])
                      for tag, case in cases().items() if tag in DECKS},
               scoring='Use Step 1879 replay-scored recall and key grading. A shuffle has no planted score.',
               augment=prior['status'] == 'FIT', reader=archive.READER, stage3_recall_percent=98,
               stage3_reader_cpu_cap=READER_CPU, stage3_reuse_unchanged_fi0=True,
               stage3_rule='Read EN0 and EN1 at 98% recall or above and always run the matched shuffle '
                           'after a completed Stage 2. Use Stage 1 FI0 once because it has no Stage 2 augmentation.',
               bar='Two qualifying plants of three with at least 98% text agreement and legal nine-message '
                   'replay, and both shuffle runs proved keyless. A cap remains unresolved.',
               fresh_rule='One fresh audited public-source L1249 deck at 600 only if the bar passes '
                          'and at least 40 awake minutes remain within the total CPU cap.')


def read_freeze():
    frozen = read(record('freeze2'))
    revision = confirm_pushed(record('freeze2'))
    for spec in frozen['dependencies']:
        verify(spec)
    assert frozen['group_sizes'] == [2, 3] and frozen['group_cpu_cap'] == GROUP_CAP
    assert frozen['deck_order'] == list(DECKS) and frozen['stage3_reader_cpu_cap'] == READER_CPU
    return frozen, revision


def digest(value):
    return sha256(json.dumps(value, separators=(',', ':'), sort_keys=True).encode()).hexdigest()


def stage2():
    begin('stage2')
    frozen, revision = read_freeze()
    if not frozen['augment']:
        old = read(archive.OUT / 'rc1879_stage1.json')['repairs']
        return checkpoint('stage2', status='COST_STOP', freeze_commit=revision,
                          cases={tag: dict(status='not run', prior_recall=old[tag]['original_recall'],
                                           additions=0) if tag in old else dict(status='not run', additions=0)
                                 for tag in DECKS}, cpu_seconds=cpu())
    check = phase_guard(STAGE2_CPU - sum(read(record(name))['cpu_seconds'] for name in ('controls', 'pilot')))
    native = fresh_native()
    data = cases()
    reports = {}
    for tag in DECKS:
        check()
        start = process_time()
        case = data[tag]
        inputs = frozen['cases'][tag]
        assert case['selection']['proposal'] == inputs['winner'] and case['item']['packet'] == inputs['packet']
        assert case['item']['domains'] == inputs['root'] and [pin(p) for p in case['paths']] == inputs['lists']
        proposal, groups, evidence = retrieve_ranked(case)
        pools = [dict.fromkeys(menu) for menu in reader_menus(case['paths'], proposal)]
        truth, packet = case['key'], case['packet']
        before = archive.pool_grade(packet, truth, pools) if truth else None
        old_size = sum(map(len, pools))
        if truth:
            old = read(archive.OUT / 'rc1879_stage1.json')['repairs'][tag]
            assert before == old['original_recall'] and old_size == sum(old['original_sizes'])
        additions = [dict() for _ in pools]
        trials, tallies = [], Counter()
        costs, first_core_rejects = [], []
        for group, missed in groups:
            check()
            solutions, group_receipt = enumerate_group(packet, case['root'], proposal['T'], group, missed,
                                                        native, GROUP_CAP, check)
            tallies[group_receipt['status']] += 1
            costs.append(group_receipt['cpu_seconds'])
            if not missed:
                trials.append(group_receipt)
            elif len(first_core_rejects) < 3:
                first_core_rejects.append(group_receipt)
            for schedule in solutions:
                for x, row in zip(group, schedule, strict=True):
                    if row not in pools[x]:
                        additions[x][row] = None
                        pools[x][row] = None
        after = archive.pool_grade(packet, truth, pools) if truth else None
        new_count = sum(map(len, additions))
        augmented = {'rankings': [list(rows) for rows in additions]}
        destination = work_file(f'augmented_{tag}')
        write(destination, augmented)
        reports[tag] = checkpoint(f'stage2_{tag}', status='PARTIAL_GROUP_CAP' if tallies['CAPPED'] else 'COMPLETE',
                                  case=tag, rank=evidence, groups_seen=len(groups), counts=dict(tallies),
                                  viable_group_trials=trials, example_core_rejects=first_core_rejects,
                                  prior_recall=before, repaired_recall=after,
                                  prior_menu_size=old_size, candidates_added=new_count,
                                  additions_by_row=list(map(len, additions)), additions=pin(destination),
                                  additions_content_sha256=digest(augmented), cost_per_group_cpu_seconds={
                                      'mean': sum(costs) / len(costs), 'max': max(costs), 'total': sum(costs)},
                                  cpu_seconds=round(process_time() - start, 6))
    assert reports['en0']['additions_content_sha256'] == reports['shuffle']['additions_content_sha256']
    checkpoint('stage2', status='COMPLETE' if all(row['status'] == 'COMPLETE' for row in reports.values())
               else 'PARTIAL_GROUP_CAP', freeze_commit=revision, cases={tag: pin(record(f'stage2_{tag}')) for tag in DECKS},
               shuffle_prefix_and_additions_match_en0=True,
               qualified=[tag for tag in ('en0', 'en1') if
                          reports[tag]['repaired_recall']['correct'] * 100 >=
                          98 * reports[tag]['repaired_recall']['total']], cpu_seconds=cpu())


def partial_replay(label, tag, case):
    """Reconstruct saved reader guesses; the reader logs no best transient key."""
    result = read(record(f'{label}_{tag}'))
    if result['status'] != 'capped':
        return None
    from ml1870_arm import install

    initial = read(checked(case['selection']['proposal']))
    packet = case['packet']
    raw = result['progress']['primary']
    fallback = result['progress']['fallback']
    p = prefix_messages(packet)
    text, ciphertext = [[x for x, _ in row] for row in p], [[g for _, g in row] for row in p]
    moves = initial['T'].copy()

    def score():
        guessed = encrypt(text, initial['q'], moves, packet['sites'])
        pairs = [list(zip(a, b, strict=True)) for a, b in zip(ciphertext, guessed, strict=True)]
        return dict(matches=sum(a == b for body in pairs for a, b in body), supplied=sum(map(len, pairs)),
                    matching_run_from_reset=[next((i for i, (a, b) in enumerate(row) if a != b), len(row))
                                             for row in pairs])

    original = score()
    forced = raw.get('forced_rows', [])
    if forced:
        import wr1784_repair

        with install():
            for x in forced:
                values = wr1784_repair.options(masks_for(case['root'], x, packet['n']), packet['n'])
                assert len(values) == 1, x
                moves[x], = values
    revised = score()
    model = fallback.get('formula', {})
    return dict(original=original, after_prefix_forced_rows=revised,
                best_saved=max((original, revised), key=lambda row: row['matches']),
                prefix_forced_rows=forced, last_primary_event=(raw.get('events') or [None])[-1],
                last_fallback_event=(fallback.get('events') or [None])[-1],
                fallback_proved_at_least_rows_changed=fallback.get('lower_bound'),
                fallback_formal_candidate_keys=model.get('candidate_keys'),
                fallback_failed_positions=model.get('failed_positions'),
                scope='Best replay among the saved guesses. Transient rejected keys are not recorded.')


def stage3():
    begin('stage3')
    frozen, revision = read_freeze()
    stage = read(record('stage2'))
    data = cases()
    stage1 = read(record('stage1'))
    stage1_partial = {tag: partial_replay('stage1', tag, data[tag]) for tag in ('fi0', 'shuffle')}
    if stage['status'] == 'COST_STOP':
        fi0 = stage1['outcomes']['fi0']
        return checkpoint('stage3', status='COST_STOP', bar='NOT_MET', fresh='not run',
                          plants=dict(fi0=fi0, en0='not run', en1='not run'),
                          qualifying_plants=int(fi0 in QUALIFYING),
                          shuffle=[stage1['outcomes']['shuffle'], 'not run'], reader_cpu_seconds=0,
                          stage1_cap_progress=stage1_partial, cpu_seconds=cpu())
    runner, _ = configure_reader()
    results = {}
    order = (*stage['qualified'], 'shuffle')
    for tag in order:
        check_clock()
        case = data[tag]
        source = read(record(f'stage2_{tag}'))
        augmented = checked(source['additions'])
        results[tag] = read(record(f'stage3_{tag}')) or run_reader(
            'stage3', tag, case['item'], case['selection'], [*case['paths'], augmented],
            case['packet'], case['key'], runner)
    plants = dict(fi0=stage1['outcomes']['fi0'])
    plants.update({tag: results[tag]['status'] if tag in results else 'below recall bar' for tag in ('en0', 'en1')})
    shuffle = [stage1['outcomes']['shuffle'], results['shuffle']['status']]
    wins = sum(value in QUALIFYING for value in plants.values())
    bar = wins >= 2 and shuffle == ['keyless', 'keyless']
    return checkpoint('stage3', status='COMPLETE', freeze_commit=revision, bar='PASS' if bar else 'NOT_MET',
                      results={tag: pin(record(f'stage3_{tag}')) for tag in results}, qualifying_plants=wins,
                      plants=plants, shuffle=shuffle, stage1_cap_progress=stage1_partial,
                      stage3_cap_progress={tag: partial_replay('stage3', tag, data[tag]) for tag in results},
                      reader_cpu_seconds=sum(row['timing']['cpu_seconds'] for row in results.values()),
                      fresh='conditional' if bar else 'not run', cpu_seconds=cpu())


if __name__ == '__main__':
    setup()
    {step.__name__: step for step in (controls, pilot, freeze2, stage2, stage3)}[sys.argv[1]]()
