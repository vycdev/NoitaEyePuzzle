"""Serial stage driver. Every output destination is task owned and freshly created."""
import os
for v in ('OPENBLAS_NUM_THREADS', 'OMP_NUM_THREADS', 'MKL_NUM_THREADS',
          'VECLIB_MAXIMUM_THREADS', 'NUMEXPR_NUM_THREADS'):
    os.environ[v] = '1'
import argparse
import datetime as dt
import hashlib
import json
import time
import sys
from fractions import Fraction as F
from pathlib import Path
from math import prod
import bound as B
import oracle as O
import engine as E
import specs as S

sys.set_int_max_str_digits(0)

ROOT = Path(__file__).resolve().parent
DEADLINE = dt.datetime(2026, 10, 30, 11, 5, 32, tzinfo=dt.timezone.utc)
CUTOFF = DEADLINE-dt.timedelta(minutes=20)


def clock(stage):
    now = dt.datetime.now(dt.timezone.utc)
    with (ROOT/'CLOCK.jsonl').open('a') as f:
        f.write(json.dumps(dict(stage=stage, utc=now.isoformat(),
                                charged_elapsed_seconds=(now-(DEADLINE-dt.timedelta(hours=3))).total_seconds()))+'\n')
    if now >= CUTOFF and stage.endswith('_start'):
        raise RuntimeError('TIME_LIMIT: scientific cutoff; preserve partial work')
    return now


def controls():
    records = []
    for name, source, row, M, expected in S.hand_bodies():
        stat = B.body_bound(source, row, M)
        independent = O.independent_bound(source, row, M)
        assert {k: v for k, v in stat.items() if k != 'states'} == independent
        floor, ideal = B.attempt(source, row, M), B.attempt(source, row, M, True)
        assert floor == O.paths(source, row, M)
        assert ideal == O.paths(source, row, M, True)
        if expected is not None:
            assert sum(ideal.values(), F(0)) == F(expected)
        for C in (1, 3, 8):
            laws = [E.packet([a], C, False) for a in (floor, ideal)]
            assert laws == [E.packet([a], C, True) for a in (floor, ideal)]
            exact = [1-x.get(None, F(0)) for x in laws]
            lower = B.cap_mass(stat['lower'], C)
            assert lower <= min(exact)
            bound = B.all_output(3, M, 0, C, [row.count(None)])
            assert E.tv(*laws) <= bound
            cond = E.conditional_tv(*laws)
            if cond is not None:
                assert cond <= B.conditional(bound, lower)
            if name == '001' and C == 3:
                assert exact == [F(19, 27)]*2
            records.append(dict(name=name, C=C, exact_floor=exact[0], exact_ideal=exact[1],
                alpha=lower, B=bound, actual_conditional_TV=cond,
                conditional_upper=B.conditional(bound, lower)))
    # Shared placement is a common cause: averaging before multiplying is false.
    joint = sum((F(1, 2)*a*b for a, b in ((1, 0), (0, 1))), F(0))
    false_product = F(1, 2)*F(1, 2)
    assert joint == 0 and false_product > joint
    # Sequential history dependence: P(A)=1/2, P(B|A)=1/3,
    # P(B|not A)=1. Correct all-success mass is 1/6, not 1/3.
    dependent_exact, dependent_lower = F(1, 6), F(1, 2)*F(1, 3)
    assert dependent_exact == dependent_lower
    for p in (F(0), dependent_exact):
        laws = [{None: 1-p, ('ok',): p}]*2
        assert E.tv(*laws) == 0
        ct = E.conditional_tv(*laws)
        assert ct is None or ct <= B.conditional(F(0), p)
    # Sensitivity must reject a mathematically overclaimed success certificate.
    try:
        B.certify(F(19, 27), F(20, 27))
    except ValueError as exc:
        fault = str(exc)
    else:
        raise AssertionError('FAILED_CONTROL: overclaim accepted')
    return dict(status='PASS', body_cap_controls=records,
        shared_placement=dict(exact=joint, false_product=false_product, valid_lower=F(0),
                              conditioned_law='undefined because success zero'),
        dependent_stages=dict(exact=dependent_exact, valid_conditional_product=dependent_lower,
                              false_marginal_product=F(1, 3), conditional_TV=F(0), conditional_upper=F(0)),
        overclaim_rejected=fault)


def specifications():
    return dict(main=S.finite(), pilot=S.pilot(), N83=S.panel(),
        primary_nontrivial_pilot='all three pilot carriers: each has improvement and at least one conditional upper <1',
        success_label='INFORMATIVE_BOUND requires pilot PASS and declared finite main positive certified B/alpha <1 cells; report every vacuous cell',
        iid='independent ideal indices or independent uniform integer words then floor; independent across all potential calls',
        support='zero bins permitted; lower may be zero; conditional law undefined if either exact success is zero',
        frozen_failure_policy='FAILED_CONTROL or INFEASIBLE_FORECAST stops dependent computation; at most one documented fix-and-rerun per harness bug')


def filepins():
    files = ['bound.py', 'oracle.py', 'engine.py', 'specs.py', 'run.py', 'SPECIFICATIONS.json', 'PROOF.md']
    return {p: hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in files}


def freeze():
    E.write(ROOT/'FREEZE.json', dict(utc=clock('freeze').isoformat(), pins=filepins(),
        statement='All law, framing, sources, masks, horizons, caps, code, controls and success rules frozen before pilot/main evaluation.'))


def checkfreeze():
    f = json.loads((ROOT/'FREEZE.json').read_text())
    assert f['pins'] == filepins(), 'FROZEN_CODE_CHANGED'


def rehearsal():
    clock('rehearsal_start')
    c = dict(name='rehearsal', N=3, M=17, S=[[0, 1, 0, 2], [0, 2, 0, 1]],
             OPEN=[0, 0], H=[S.cover(0, 2, 1, 2)], h=[0, 1, 8], C=[1, 3, 8])
    a = E.finite_study([c], ROOT/'generated/rehearsal')
    b = E.finite_study([c], ROOT/'generated/rehearsal_empty_rebuild', True)
    assert E.canonical(a) == E.canonical(b)
    # Rehearse producer JSON and numerical report, including serialization/load.
    ap, bp = E.canonical(a), E.canonical(b)
    assert json.loads(ap) == json.loads(bp)
    empty_panel = dict(panels=[])
    assert E.report(a, empty_panel) == E.report(b, empty_panel)
    E.write(ROOT/'generated/rehearsal/CENSUS.json', a)
    E.write(ROOT/'generated/rehearsal_empty_rebuild/CENSUS.json', b)
    (ROOT/'generated/rehearsal/REPORT.md').write_text(E.report(a, empty_panel))
    (ROOT/'generated/rehearsal_empty_rebuild/REPORT.md').write_text(E.report(b, empty_panel))
    E.write(ROOT/'CONTROLS.json', controls())
    E.write(ROOT/'REHEARSAL.json', dict(status='PASS', independent_empty_rebuild=True,
        canonical_JSON_equal=True, report_equal=True, scientific_files=3))
    clock('rehearsal_checkpoint')


def pilot():
    checkfreeze()
    clock('pilot_start')
    start = time.monotonic()
    a = E.finite_study(S.pilot(), ROOT/'generated/pilot')
    primary_seconds = time.monotonic()-start
    start = time.monotonic()
    b = E.finite_study(S.pilot(), ROOT/'generated/pilot_empty_rebuild', True)
    rebuild_seconds = time.monotonic()-start
    assert E.canonical(a) == E.canonical(b)
    for c in a['carriers']:
        assert any(r['certified_common_alpha'] > r['old_alpha'] and r['certified_conditional_upper'] < 1
                   for r in c['comparisons']), 'FAILED_CONTROL: pilot not informative'
    # Includes the entire declared largest N83 DP/aggregation, timed before main.
    start = time.monotonic()
    panel = E.panel_study(S.panel(), ROOT/'generated/panel_pilot')
    panel_seconds = time.monotonic()-start
    maxprimary = max(primary_seconds, rebuild_seconds)
    # Charge every main carrier as a whole three-carrier pilot (conservative),
    # two full pipelines, doubled again, plus report and 20-minute delivery.
    forecast = 2*(2*len(S.finite())*maxprimary+2*panel_seconds+30)+1200
    available = (DEADLINE-dt.datetime.now(dt.timezone.utc)).total_seconds()
    record = dict(status='PASS' if forecast < available else 'INFEASIBLE_FORECAST',
        pilot=a, primary_seconds=primary_seconds, independent_rebuild_seconds=rebuild_seconds,
        largest_panel_seconds=panel_seconds, doubled_full_pipeline_plus_delivery_seconds=forecast,
        seconds_available=available, forecast_formula='2*(2*40*max(whole-three-carrier pilot times)+2*whole-panel time+30)+1200',
        panel_timing_uses_fully_predeclared_specs=True)
    E.write(ROOT/'PILOT.json', record)
    clock('pilot_checkpoint')
    if record['status'] != 'PASS':
        raise RuntimeError('INFEASIBLE_FORECAST')


def main():
    checkfreeze()
    assert json.loads((ROOT/'PILOT.json').read_text())['status'] == 'PASS'
    clock('main_start')
    start = time.monotonic()
    a = E.finite_study(S.finite(), ROOT/'generated/main')
    panel = E.panel_study(S.panel(), ROOT/'generated/panel_main')
    E.write(ROOT/'generated/main/CENSUS.json', a)
    E.write(ROOT/'generated/panel_main/N83_PANEL.json', panel)
    E.write(ROOT/'CENSUS.json', E.compact(a))
    E.write(ROOT/'N83_PANEL.json', E.compact(panel))
    (ROOT/'NUMERICAL_REPORT.md').write_text(E.report(a, panel))
    E.write(ROOT/'MAIN_TIMING.json', dict(seconds=time.monotonic()-start))
    clock('main_checkpoint')


def rebuild():
    checkfreeze()
    clock('independent_rebuild_start')
    start = time.monotonic()
    b = E.finite_study(S.finite(), ROOT/'generated/independent_empty_rebuild', True)
    # N83 independent body certificates: literal factorial words are bounded
    # here by free<=8, and every feasible q/base is re-enumerated from specs.
    panel = E.panel_study(S.panel(), ROOT/'generated/panel_empty_rebuild')
    checks = 0
    for c in panel['panels']:
        for q in c['placements']:
            spec = next(s for s in S.panel() if s['name'] == c['name'])
            for source, row, stat in zip(spec['S'], q['base'], q['body_bounds']):
                other = O.independent_bound(tuple(source), tuple(row), spec['M'])
                assert {k: v for k, v in stat.items() if k != 'states'} == other
                checks += 1
    assert E.canonical(b) == (ROOT/'generated/main/CENSUS.json').read_bytes()
    assert E.canonical(panel) == (ROOT/'generated/panel_main/N83_PANEL.json').read_bytes()
    assert E.canonical(E.compact(b)) == (ROOT/'CENSUS.json').read_bytes()
    assert E.canonical(E.compact(panel)) == (ROOT/'N83_PANEL.json').read_bytes()
    report = E.report(b, panel)
    assert report.encode() == (ROOT/'NUMERICAL_REPORT.md').read_bytes()
    assert E.canonical(controls()) == (ROOT/'CONTROLS.json').read_bytes()
    E.write(ROOT/'generated/independent_empty_rebuild/CENSUS.json', b)
    E.write(ROOT/'generated/panel_empty_rebuild/N83_PANEL.json', panel)
    (ROOT/'generated/independent_empty_rebuild/REPORT.md').write_text(report)
    E.write(ROOT/'REBUILD.json', dict(status='PASS', seconds=time.monotonic()-start,
        exact_rational_and_canonical_JSON_equality=True, full_finite_rebuild_independent=True,
        N83_independent_literal_body_checks=checks, N83_placement_and_escape_rebuild='same proved aggregation code, all body counts independently literal-enumerated',
        controls_and_fault_equal=True, report_byte_equal=True))
    clock('independent_rebuild_checkpoint')


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('stage', choices=['specifications', 'rehearsal', 'freeze', 'pilot', 'main', 'rebuild'])
    args = p.parse_args()
    if args.stage == 'specifications':
        E.write(ROOT/'SPECIFICATIONS.json', specifications())
    else:
        globals()[args.stage]()
