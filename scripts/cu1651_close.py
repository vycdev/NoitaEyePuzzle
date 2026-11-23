"""Summarize censored cube throughput and record the local handoff."""
from math import ceil
from pathlib import Path
import shutil
from time import process_time

from cu1651_run import CAPS, EN, INPUTS, OUT, WORK, begin, checkpoint
from fm1577_common import GIB, ROOT, awake, read, write
from gp1581_runtime import pin


def metric(arm):
    prefix = arm['prefix']
    if prefix.get('full_cube_count') is None:
        return None
    refuted, solved = prefix['refuted'], prefix['solved']
    cpu = arm['prefix_run']['cpu_seconds']
    distinct = prefix['refuted_prefixes']+solved
    return dict(full_cubes=prefix['full_cube_count'], refuted=refuted, solved=solved,
                open=prefix['open'], prefix_cpu_seconds=cpu,
                mean_cpu_seconds_per_closed_cube=cpu/(refuted+solved) if refuted+solved else None,
                distinct_closed_branches=distinct,
                mean_cpu_seconds_per_distinct_closed_branch=cpu/distinct if distinct else None)


def forecast(arm, cards):
    prefix = arm['prefix']
    levels = [lvl for lvl in prefix.get('levels', []) if lvl['tried']]
    if not levels:
        return None
    # Budget 512 and beyond measures harder survivors. If the run ended
    # earlier, use the highest reached level and disclose that basis.
    late = [row for row in levels if row['conflict_budget'] >= 512] or levels[-1:]
    early = levels[:len(levels)-len(late)]
    hard_cubes = late[0]['entering']
    late_closed = sum(row['refuted']+row['solved'] for row in late)
    last_closure = max((i for i, row in enumerate(late) if row['refuted'] or row['solved']), default=-1)
    assert hard_cubes-late_closed == prefix['open']
    costs = {}
    for clock in ('cpu_seconds', 'awake_seconds'):
        prep = sum(row[clock] for row in prefix['phases'].values())+sum(row[clock] for row in early)
        exposure = sum(row[clock] for row in late)
        stalled = sum(row[clock] for row in late[last_closure+1:])
        # The watchdog can reap a worker in the middle of its last native call.
        unaccounted = max(0, arm['prefix_run'][clock]-prep-exposure)
        exposure += unaccounted
        stalled += unaccounted if prefix['open'] else 0
        remaining_cost = max(exposure/max(1, late_closed), stalled)
        costs[clock] = dict(prepare_and_early=prep, late_exposure=exposure,
                            unaccounted_worker_exposure=unaccounted,
                            trailing_exposure_without_closures=stalled,
                            estimated_per_remaining_cube=remaining_cost,
                            source_deck_projection=prep+exposure+prefix['open']*remaining_cost)
    return dict(source_cards=cards, hard_cubes=hard_cubes, observed_hard_closures=late_closed,
                late_conflict_levels=sorted({row['conflict_budget'] for row in late}), costs=costs,
                method='One SAT witness or UNSAT closes a cube. Charge all observed work, then add each remaining cube at the slower of the late measured throughput and one closure per trailing window without closures. Hold the cube count fixed and scale by the square of the card-count ratio, a direct deck-copy clause-count proxy.',
                censoring='One hypothetical closure per full late exposure when none closed. This scenario supplies no measured closure rate or upper bound.' if not late_closed
                else 'Measured throughput includes time spent on open cubes. The remaining cubes can take longer than the extrapolation.',
                projections={str(n): {clock: cost['source_deck_projection']*(n/cards)**2
                                       for clock, cost in costs.items()} for n in (31, 33)})


def existing(name):
    path = OUT/(name+'.json')
    return read(path) if path.exists() else None


def propose(estimates, exact):
    if not estimates or estimates['projections']['33']['awake_seconds'] > 48*3600:
        return
    from cu1651_checks import cases
    from cu1651_exhaust import SCALE_SEED, classify, derive

    begin('LONGJOB_PREFLIGHT')
    start, cpu = awake(), process_time()
    stop = start+30
    toy_results = {}
    for name, query in cases():
        destination = WORK/'tmp'/f'longjob-{name}.json'
        classify(query, stop, destination)
        result = read(destination)
        expected = exact['details']['cases'][name]['nonempty_cubes']
        assert result['status'] == 'EXHAUSTED' and result['solved'] == expected
        toy_results[name] = {key: result[key] for key in ('cubes', 'refuted', 'solved', 'open')}
    source = INPUTS/(EN+'-prefix.json')
    derived = WORK/'outputs'/'W4-33-EN1651-derived-floor-prefix.json'
    write(derived, derive(read(source), stop))
    checkpoint('LONGJOB_PREFLIGHT', status='PASS', tiny_cubes=toy_results, derived=pin(derived),
               awake_seconds=awake()-start, cpu_seconds=process_time()-cpu)

    program = ROOT/'scripts/cu1651_exhaust.py'
    cap = {n: min(48*3600, max(1200, ceil(1.5*estimate['awake_seconds']/60)*60))
           for n, estimate in estimates['projections'].items()}
    checkpoint('LONGJOB_PROPOSAL', status='PROPOSED_NOT_SUBMITTED', lane=3,
               program=pin(program), depends_on=pin(ROOT/'scripts/cu1651_worker.py'),
               runtime='Python 3.12 with the pinned CaDiCaL 3.0.0 extension',
               cli='python -B scripts/cu1651_exhaust.py OUTPUT ABSOLUTE_AWAKE_DEADLINE INPUT',
               input_33_regeneration=dict(arguments=['OUTPUT', 'ABSOLUTE_AWAKE_DEADLINE',
                                                   str(source.relative_to(ROOT)), '--derive33'],
                                          public_seed=SCALE_SEED, cap_awake_seconds=30,
                                          source='Repeat-free W4 draw on 33 cards with 27 floor readers, using the retained 899 known English letters.'),
               jobs=[dict(cards=n, input=pin(path), known_letters=899, cap_awake_seconds=cap[str(n)],
                          projected_awake_seconds=estimates['projections'][str(n)]['awake_seconds'])
                     for n, path in ((31, source), (33, derived))],
               worker_limit=1, minimum_free_disk_bytes=6*GIB, max_worker_rss_bytes=6*GIB,
               budget_rule='Run sequentially. Allow 1.5 times the extrapolation, rounded up to a minute, between 1200 seconds and 48 hours per case. Meter and reap each owned child. Treat open cubes at either cap as unresolved.',
               completion='Classify every cube as UNSAT or SAT with independent replay of its nine known crops. Seal each output. No ending or recovery gate is part of the proposed exhaust run.',
               scope='Synthetic practice only. Hold the existing English evaluator answer sealed.')


def close():
    begin('STAGE4')
    exact, pilot, english = [existing(f'STAGE{i}') for i in (1, 2, 3)]
    fi, en, eager, shuffle = map(existing, ('FI29_CUBE', 'EN31_CUBE', 'EN31_EAGER', 'SHUFFLE31_CUBE'))
    estimates = (forecast(en, 31) if en and en.get('prefix') else None) or (forecast(fi, 29) if fi else None)
    arms = [a for a in (fi, en, eager, shuffle) if a]
    recovery_cpu = sum(a.get('cpu_seconds', 0) for a in arms)
    recovery_awake = sum(a.get('awake_seconds', 0) for a in arms)
    checkpoint('STAGE4', status='MEASURED', pilot_cubes=metric(fi) if fi else None,
               en31_cubes=metric(en) if en else None, exhaustion=estimates,
               timed_recovery_awake_seconds=recovery_awake, timed_recovery_worker_cpu_seconds=recovery_cpu,
               total_worker_cpu_seconds=recovery_cpu+exact['worker']['cpu_seconds'],
               all_launched_children_reaped=exact['worker']['reaped'] and all(
                   worker['reaped'] for arm in arms
                   for tag in ('prefix_run', 'ending_run')
                   if (worker := arm.get(tag)) and worker.get('launched')))

    solver = 'Cube-and-conquer, width four, floor readers, pinned stock ending and C1'
    row = dict(date='2026-11-23', step=1651, solver=solver, supplied_letters=899, awarded_gate_credit=0)
    scores = english.get('scores', {})
    checkpoint('TRACKED_ROW', status='RECORDED', rows=[
        row | dict(cards=29, reads=int(pilot['status'] == 'PASS'), attempted=int(fi is not None),
                   caps_seconds={'cube': CAPS['fi29_cube']},
                   opened='Previously opened FI1 development input', result=fi['status'] if fi else 'UNATTEMPTED'),
        row | dict(cards=31, reads=sum(bool(g and g['passed']) for g in scores.values()),
                   attempted=sum(bool(a and a.get('prefix_run', {}).get('launched')) for a in (en, eager)),
                   caps_seconds={'cube': CAPS['en31_cube'], 'eager_comparison': CAPS['en31_eager'],
                                 'matched_shuffle': CAPS['shuffle31_cube']},
                   opened='English evaluator answer opened after seal' if english.get('english_answer_opened')
                   else 'Worker opened the practice input, evaluator answer stayed sealed' if en else
                   'Unattempted in step 1651, evaluator answer stayed sealed',
                   result={k: english.get(k, 'UNATTEMPTED') for k in ('cube', 'eager', 'shuffle')})])

    propose(estimates, exact)
    removed = []
    for name in ('assets', 'tmp', 'cache', 'logs'):
        path = WORK/name
        if path.exists():
            removed.extend(dict(path=str(p.relative_to(ROOT)), bytes=p.stat().st_size)
                           for p in sorted(path.rglob('*')) if p.is_file())
            shutil.rmtree(path)
    kept = [pin(p) for p in sorted((WORK/'outputs').iterdir()) if p.is_file()]
    checkpoint('RETENTION', status='RECORDED', removed_owned_scratch=removed,
               removed_bytes=sum(p['bytes'] for p in removed), kept_worker_outputs=kept,
               kept_worker_bytes=sum(p['bytes'] for p in kept),
               keep_reason='Replay certificates where present, worker snapshots and re-run comparison.',
               prior_31_packets=str(INPUTS.relative_to(ROOT)),
               prior_31_answer_commitment=existing('FREEZE')['en_evaluator_commitment'],
               prior_31_answer_directory='generated/lengthstaged1649/answers',
               solver_clause_storage='RAM', exceeded_one_gib_owned_disk_scratch=False)
    return estimates


if __name__ == '__main__':
    close()
