"""Audit the compact practice receipts and record the revised timing proposal."""
from collections import Counter
from math import ceil
from pathlib import Path
import shutil

from cb1654_run import (CAPS, CROP33, DISPATCH_CAP, EN, EN_INPUTS, OLD, OUT, PREV, ROOT,
                        WORK, begin, checkpoint, verify)
from fm1577_common import awake, read
from gp1581_runtime import pin, same_bytes


def measure(name):
    path = OUT/f'{name.upper()}.json'
    if not path.exists():
        return None
    arm = read(path)
    prefix = arm.get('prefix', {})
    root = prefix.get('root')
    depths = prefix.get('partition_depths', {})
    counts = Counter()
    for depth, group in depths.items():
        assert group['leaves'] == sum(group[k] for k in ('refuted', 'solved', 'open', 'resplit'))
        counts.update(group)
    rounds = {}
    for row in prefix.get('levels', []):
        key = str(row['depth']), str(row['conflict_budget'])
        stat = rounds.setdefault(key, Counter())
        stat.update({k: row.get(k, 0) for k in
                     ('tried', 'refuted', 'solved', 'deferred', 'lookahead_refuted',
                      'no_fresh_indicator', 'awake_seconds', 'cpu_seconds', 'conflicts')})
        assert row['tried'] == sum(row[k] for k in ('refuted', 'solved', 'deferred'))
    groups = prefix.get('groups', [])
    for depth, total in depths.items():
        assert sum(g['unit_refuted'] for g in groups if g['depth'] == int(depth)) + sum(
            stat['refuted']+stat['lookahead_refuted'] for (level, _), stat in rounds.items() if level == depth
        ) == total['refuted']
    if root:
        assert sum(root.values()) == depths['0']['leaves']
    solved, refuted = counts['solved'], counts['refuted']
    parent_cpu = arm['prefix_run']['cpu_seconds'] if arm.get('prefix_run') else None
    root_closed = root['refuted']+root['solved'] if root else 0
    return dict(status=arm['status'], cap_seconds=arm['cap_seconds'],
                effective_cap_seconds=arm.get('effective_cap_seconds'), arm_awake_seconds=arm['awake_seconds'],
                arm_cpu_seconds=arm['cpu_seconds'], prefix_cpu_seconds=parent_cpu,
                prefix_status=prefix.get('status'), prefix_replayed=prefix.get('parent_replayed_crops'),
                root=root, depths=depths, terminal_counts={'solved': solved, 'refuted': refuted, 'open': counts['open']},
                prefix_cpu_per_closed_root=parent_cpu/root_closed if root_closed else None,
                prefix_cpu_per_closed_terminal=parent_cpu/(refuted+solved) if refuted+solved else None,
                first_split_seconds=min((g['split_at_seconds'] for g in groups[1:]), default=None),
                verified_prefix_seconds=prefix.get('time_to_verified_seconds'),
                rounds={depth: {budget: stat for (d, budget), stat in rounds.items() if d == depth}
                        for depth in depths},
                sat=prefix.get('sat'), last_closure_seconds=prefix.get('last_closure_seconds'),
                ending=arm.get('ending'))


def proposal(arms, engrade, timing):
    en = arms['en31']
    previous = read(PREV/'LONGJOB_PROPOSAL.json')
    old_stage = read(PREV/'STAGE4.json')['exhaustion']['projections']
    original = old_stage['31']['awake_seconds']
    recovered = en['verified_prefix_seconds']
    prefix_timed_out = recovered is None and en['status'] == 'TIME_CAP'
    measured = en['arm_awake_seconds'] if prefix_timed_out else recovered
    plan = previous['jobs']
    status31 = 'CENSORED_LOWER_BOUND' if prefix_timed_out else 'MEASURED_PREFIX_WITNESS' if recovered else en['status']
    bound = max(1200, 60*ceil(1.5*(measured or original)/60))
    if prefix_timed_out:
        bound = max(bound, 60*ceil(1.5*en['effective_cap_seconds']/60))
    plan[0].update(previous_projection_seconds=plan[0].pop('projected_awake_seconds'),
                   measured_seconds=measured, measured_status=status31,
                   tested_cap_awake_seconds=en['cap_seconds'], planning_cap_awake_seconds=bound,
                   repeat_retained_prefix_needed=recovered is None,
                   observed_root=en['root'], observed_depths=en['depths'])
    plan[1].update(previous_projection_seconds=plan[1].pop('projected_awake_seconds'),
                   measured_status=timing['status'] if timing else 'UNATTEMPTED',
                   measured_seconds=(timing['verified_prefix_seconds'] or timing['arm_awake_seconds'])
                   if timing else None)
    checkpoint('LONGJOB_PROPOSAL', 'PROPOSED_NOT_SUBMITTED',
               supersedes=pin(PREV/'LONGJOB_PROPOSAL.json'), worker_limit=1,
               min_free_disk_bytes=previous['minimum_free_disk_bytes'],
               runtime=previous['runtime'], program=pin(ROOT/'scripts/cb1654_worker.py'),
               cli='python -B scripts/cb1654_worker.py OUTPUT ABSOLUTE_AWAKE_DEADLINE INPUT [EXPECTED_ROOT]',
               english_expected_root=pin(WORK/'inputs/en31_root_order.json'), jobs=plan,
               input_33_regeneration=previous['input_33_regeneration'],
               matched_shuffle_observations={tag: dict(status=arm['status'],
                                                       tested_seconds=arm['arm_awake_seconds'],
                                                       endings_found=arm['ending']['endings_found'])
                                             for tag, arm in arms.items() if tag.endswith('shuffle')},
               budget_rule='The old 1.5-fold allowance, rounded up to a minute with a 1200 s floor, provides a proposed budget only. A censored measurement gives no completion estimate.',
               completion='Record the first legal independently replayed prefix or fully refute the recursive partition within the arm cap.',
               scope='Synthetic practice only. The 33-card extrapolation is historical and must be checked on the derived crop.',
               english_answer_already_graded=engrade['answer_opened'])


def retain():
    en = read(OLD/'GENERATION.json')['details']
    historic = en['worker_inputs']+en['public_packets']+[en['answer_commitment'], en['seed_commitment']]
    existing = [verify(p) for p in historic if '/answers/' not in p['path']]
    existing += [spec for spec in historic if '/answers/' in spec['path']]
    existing.append(verify(read(OUT/'FREEZE.json')['crop33']))

    # Preserve earlier evaluator commitments without reopening either answer here.
    files = sorted(path for name in ('inputs', 'outputs') for path in (WORK/name).iterdir()
                   if path.is_file())
    retained = [pin(path) for path in files]
    fi_generation = OUT/'FI_GENERATION.json'
    if fi_generation.exists():
        details = read(fi_generation)['details']
        retained.extend(details[key] for key in ('answer_commitment', 'seed_commitment') if key in details)
    retained.extend(pin(p) for p in (WORK/'logs').iterdir() if p.is_file() and p.stat().st_size)
    removed = 0
    for target in (WORK/'tmp', WORK/'cache'):
        if target.exists():
            removed += sum(p.stat().st_size for p in target.rglob('*') if p.is_file())
            shutil.rmtree(target)
    for log in (WORK/'logs').iterdir():
        if log.is_file() and not log.stat().st_size:
            log.unlink()
    if not any((WORK/'logs').iterdir()):
        (WORK/'logs').rmdir()
    checkpoint('RETENTION', 'RECORDED', kept_historical=existing, new_files=retained,
               kept_new_bytes=sum(p['bytes'] for p in retained), removed_owned_scratch_bytes=removed,
               retained_for='Keep practice inputs and seal commitments, replayable certificates or last recursive snapshots, and the independent finite-check receipt.',
               english_regeneration='Retained under step 1649. See its GENERATION receipt and scripts/ls1649_generate.py.',
               finnish_regeneration=(
                   'If generated, recreate working tmp/cache/logs, then use scripts/cb1654_generate.py '
                   'OUTPUT ABSOLUTE_AWAKE_DEADLINE results/cubefinish31_1654_20261123/FI_FREEZE.json --regenerate. '
                   'Uses the sealed local seed and writes under generated/cube1654/tmp/replay_fi.'),
               derived33_regeneration='See step 1651 LONGJOB_PROPOSAL.json and scripts/cu1651_exhaust.py --derive33.')


def close():
    begin('STAGE4')
    exact = read(OUT/'STAGE1.json')
    assert exact['status'] == 'PASS'
    stage3 = read(OUT/'STAGE3.json')
    engrade = read(OUT/'GRADE_EN31.json')
    fig = stage3['finnish'] if isinstance(stage3['finnish'], dict) else None
    arms = {tag: metric for tag in CAPS if (metric := measure(tag)) is not None}
    en, timing = arms['en31'], arms.get('en33')
    recorded = read(PREV/'STAGE4.json')['exhaustion']['projections']['31']
    reference = recorded['awake_seconds']
    observed = en['verified_prefix_seconds'] or en['arm_awake_seconds']
    spent = sum(arm['arm_awake_seconds'] for arm in arms.values())
    cpu = sum(arm['arm_cpu_seconds'] for arm in arms.values())
    assert abs(spent-stage3['timed_dispatch_seconds']) < .01
    assert awake() < read(OUT/'START.json')['start_awake']+10800
    run_receipts = [read(path) for path in OUT.glob('RUN_*.json')]
    assert all(row['reaped'] for row in run_receipts if row['launched'])
    assert all(row['free_disk_bytes'] >= 6*(1 << 30) for row in run_receipts if row['launched'])
    assert len(exact['results']['cases']) == 4
    checkpoint('STAGE4', 'MEASURED', arms=arms,
               observed_en_prefix_or_cap_seconds=observed, old_en_projection=recorded,
               observed_to_projected_ratio=observed/reference,
               observed_minus_projected_awake_seconds=observed-reference,
               comparison_basis='Prefix witness when present, otherwise an elapsed cap or earlier stop.',
               timed_recovery_dispatch_seconds=spent, timed_recovery_worker_cpu_seconds=cpu,
               dispatch_overrun_including_reaping_seconds=max(0, spent-DISPATCH_CAP),
               total_worker_cpu_seconds=sum(row['cpu_seconds'] for row in run_receipts),
               children_launched=sum(row['launched'] for row in run_receipts), all_own_children_reaped=True)
    reads = int(engrade['status'] == 'READ') + int(bool(fig and fig['status'] == 'READ'))
    both = bool(stage3.get('both_read_with_silent_shuffles'))
    checkpoint('TRACKED_ROW', 'RECORDED', date='2026-11-23', step=1654,
               solver='Recursive cube-and-conquer, width four, floor readers, stock ending and C1',
               cards=31, supplied_letters=899, reads=reads, plants_attempted=1+(fig is not None),
               budget_seconds=CAPS, opened=dict(english=engrade['answer_opened'],
                                                finnish=fig['answer_opened'] if fig else 'UNGENERATED'),
               shuffles=dict(english=engrade['shuffle_status'], finnish=fig['shuffle_status'] if fig else 'UNATTEMPTED'),
               timing33=stage3['timing33'], development_frontier_cards=31 if both else 29, owner_gate_credit=0)
    proposal(arms, engrade, timing)
    retain()


if __name__ == '__main__':
    close()
