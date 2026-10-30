"""Serial rehearsal/freeze/pilot/census/empty-rebuild entry points for step534."""
import os
for name in ('OPENBLAS_NUM_THREADS', 'OMP_NUM_THREADS', 'MKL_NUM_THREADS',
             'VECLIB_MAXIMUM_THREADS', 'NUMEXPR_NUM_THREADS'):
    os.environ[name] = '1'
os.environ['PYTHONDONTWRITEBYTECODE'] = '1'
import argparse
import copy
import datetime as dt
import hashlib
import json
import time
from fractions import Fraction as F
from pathlib import Path
import bounds
import engine
import suite

ROOT = Path(__file__).resolve().parent
CUTOFF = dt.datetime.fromisoformat('2026-10-30T09:07:18+00:00')
CODE = ['model.py', 'oracle.py', 'bounds.py', 'engine.py', 'suite.py', 'run.py', 'PROTOCOL.json']


def write(path, x):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(x, indent=2, sort_keys=True)+'\n')


def checkpoint(stage, new_window=False):
    now = dt.datetime.now(dt.timezone.utc)
    if not new_window and now >= CUTOFF:
        raise RuntimeError('delivery reserve reached; scientific work stopped')
    with (ROOT/'CLOCK.jsonl').open('a') as f:
        f.write(json.dumps(dict(stage=stage, utc=now.isoformat(), charged_seconds=(now-dt.datetime.fromisoformat('2026-10-30T06:27:18+00:00')).total_seconds()))+'\n')
    return now.isoformat()


def codepins():
    return {name: hashlib.sha256((ROOT/name).read_bytes()).hexdigest() for name in CODE}


def authenticate():
    frozen = json.loads((ROOT/'FREEZE.json').read_text())
    engine.require(codepins() == frozen['codepins'], 'frozen code changed')
    specs = json.loads((ROOT/'SUITE.json').read_text())
    engine.require(engine.digest(specs) == frozen['suite_sha256'], 'frozen suite changed')
    return specs


def case(c, destination):
    start = time.monotonic()
    cert = engine.envelope(engine.build(c))
    write(destination/(c['name']+'.json'), cert)
    # Exercise the disk consumer, not an in-memory only comparison.
    summary = engine.consume(json.loads((destination/(c['name']+'.json')).read_text()), c)
    return summary, cert['sha256'], time.monotonic()-start


def controls(destination):
    destination.mkdir(parents=True, exist_ok=False)
    summaries, pins, durations = [], {}, []
    for c in suite.controls():
        summary, pin, seconds = case(c, destination)
        summaries.append(summary)
        pins[c['name']] = pin
        durations.append(seconds)
    byname = {s['name']: s for s in summaries}
    engine.require(byname['dev_unequal_completion']['unaugmented_obstruction'] is not None,
                   'unaugmented q must fail on known nonuniform example')
    engine.require(byname['dev_zero_completion']['zero_completion_q'] > 0, 'zero completion instrument')
    engine.require(len(byname['dev_unequal_completion']['completion_products']) > 1, 'unequal completion instrument')
    engine.require(len(byname['dev_disconnected']['full_component_sizes']) > 1, 'disconnected instrument')
    engine.require(byname['dev_singletons']['lifts'] == 1, 'singleton classes instrument')
    engine.require(byname['dev_uniform_divisible']['augmented_states'] == byname['dev_uniform_divisible']['old_q_states'], 'equal weights recover q')
    # Empty U guarantees color-only movement, which an incorrect q-only kernel misses.
    z = byname['dev_unused_colors']
    engine.require(z['old_q_states'] == 1 and z['augmented_states'] > 1, 'unused color exchange instrument')
    base_c = next(c for c in suite.controls() if c['name'] == 'dev_unequal_completion')
    clean = json.loads((destination/(base_c['name']+'.json')).read_text())
    faults = []
    mutations = {
        'weight_labels': lambda p: p['weight_labels']['domain_colors'].__setitem__(0, 1-p['weight_labels']['domain_colors'][0]),
        'state_membership': lambda p: p['state_membership'].__setitem__(0, list(p['state_membership'][1])),
        'lifts': lambda p: p['lift_counts'].__setitem__(0, p['lift_counts'][0]+1),
        'transition_mass': lambda p: p['augmented_kernel'][0][0].__setitem__(1, p['augmented_kernel'][0][0][1]+1),
        'horizon': lambda p: p['horizon_list'].__setitem__(-1, 7),
        'rational_law': lambda p: next(z for z in p['rational_laws'] if 'full' in z)['full'].__setitem__(0, '2'),
    }
    for name, mutate in mutations.items():
        altered = copy.deepcopy(clean['payload'])
        mutate(altered)
        rehashed = engine.envelope(altered)
        engine.require(rehashed['sha256'] == engine.digest(rehashed['payload']), 'fault not rehashed')
        try:
            engine.consume(json.loads(json.dumps(rehashed)), base_c)
        except ValueError as e:
            faults.append(dict(fault=name, integrity_passed=True, semantic_rejected=True, witness=str(e)))
        else:
            raise AssertionError('fault accepted: '+name)
    checks = bounds.independent_checks()
    prose = engine.report(summaries, checks['production'])
    altered_report = prose.replace('maximum discrepancy 0', 'maximum discrepancy 1')
    report_wrapper = engine.envelope(dict(numerical_prose=altered_report))
    engine.require(report_wrapper['sha256'] == engine.digest(report_wrapper['payload']), 'report rehash')
    try:
        engine.require(report_wrapper['payload']['numerical_prose'] == engine.report(summaries, checks['production']), 'semantic numerical report mismatch')
    except ValueError as e:
        faults.append(dict(fault='report', integrity_passed=True, semantic_rejected=True, witness=str(e)))
    else:
        raise AssertionError('report fault accepted')
    bound_c = suite.carrier('false_bound_instrument', 3, 4, 'empty')
    instrument = engine.build(bound_c)
    actual = F(next(r for r in instrument['summary']['horizons'] if r['h'] == 1)['actual_proposal_TV'])
    engine.require(actual > 0, 'false-bound instrument not distinguishable')
    try:
        bounds.validate_bound(bound_c, 1, actual, F(0))
    except ValueError as e:
        faults.append(dict(fault='false_TV_bound', integrity_passed=True, semantic_rejected=True,
                           actual_TV=str(actual), claimed_TV='0', witness=str(e)))
    else:
        raise AssertionError('false TV bound accepted')
    (destination/'NUMERICAL_REPORT.md').write_text(prose)
    write(destination/'BOUNDS.json', checks)
    result = dict(control_cases=len(summaries), summaries=summaries, certificate_pins=pins,
                  faults=faults, bounds=checks, report_sha256=hashlib.sha256(prose.encode()).hexdigest())
    write(destination/'CONTROLS.json', result)
    return result, sum(durations)


def rehearse():
    checkpoint('before_rehearsal')
    start = time.monotonic()
    a, seconds = controls(ROOT/'generated/development')
    b, _ = controls(ROOT/'generated/development_empty')
    engine.require(a == b, 'development empty rebuild')
    write(ROOT/'REHEARSAL.json', dict(controls=a, byte_semantic_rebuild_equal=True,
                                    seconds=time.monotonic()-start, case_seconds=seconds))
    checkpoint('rehearsal_complete')
    print(json.dumps(dict(controls=a['control_cases'], faults=len(a['faults']), seconds=time.monotonic()-start)), flush=True)


def freeze():
    checkpoint('before_freeze')
    engine.require((ROOT/'REHEARSAL.json').is_file(), 'missing complete rehearsal')
    specs = suite.scientific()
    write(ROOT/'SUITE.json', specs)
    write(ROOT/'FREEZE.json', dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(), codepins=codepins(),
                                 suite_sha256=engine.digest(specs), pilot=suite.PILOT,
                                 all_consumers_wrappers_ready=True, horizons=[0, 1, 2, 8], caps=[1, 3],
                                 selection='all fixed arithmetic cases; no reduction-based selection; no random power gate'))
    checkpoint('freeze_complete')


def pilot():
    checkpoint('before_pilot')
    specs = authenticate()
    start = time.monotonic()
    rows, durations = [], []
    for name in suite.PILOT:
        c = next(c for c in specs if c['name'] == name)
        row, pin, seconds = case(c, ROOT/'generated/pilot')
        rows.append(dict(summary=row, certificate_sha256=pin, seconds=seconds))
        durations.append(seconds)
        print(json.dumps(dict(pilot=name, seconds=seconds, full=row['feasible_P'], augmented=row['augmented_states'])), flush=True)
    # Each measured case includes construction AND independent disk consumption.
    # Four whole-suite passes cover doubled census + doubled empty rebuild.
    forecast = 4*len(specs)*max(durations)+2*json.loads((ROOT/'REHEARSAL.json').read_text())['seconds']+1200
    remaining = (dt.datetime.fromisoformat('2026-10-30T09:27:18+00:00')-dt.datetime.now(dt.timezone.utc)).total_seconds()
    engine.require(forecast < remaining, 'doubled census/rebuild forecast exceeds cap')
    write(ROOT/'PILOT.json', dict(PASS=True, cases=rows, seconds=time.monotonic()-start,
                                doubled_census_rebuild_and_delivery_forecast_seconds=forecast,
                                remaining_seconds=remaining))
    checkpoint('pilot_complete')


def census(destination, new_window=False):
    checkpoint('before_census_or_rebuild', new_window)
    specs = authenticate()
    engine.require(json.loads((ROOT/'PILOT.json').read_text())['PASS'], 'pilot did not pass')
    destination.mkdir(parents=True, exist_ok=False)
    rows, pins = [], {}
    start = time.monotonic()
    for c in specs:
        checkpoint('case_'+c['name'], new_window)
        row, pin, seconds = case(c, destination)
        rows.append(row)
        pins[c['name']] = pin
        print(json.dumps(dict(case=c['name'], full=row['feasible_P'], augmented=row['augmented_states'], seconds=round(seconds, 3))), flush=True)
    prod = bounds.independent_checks()
    numerical = engine.report(rows, prod['production'])
    (destination/'NUMERICAL_REPORT.md').write_text(numerical)
    summary = dict(schema='weighted-null534-census/v1', cases=rows, certificate_pins=pins,
                   full_states=sum(r['feasible_P'] for r in rows), augmented_states=sum(r['augmented_states'] for r in rows),
                   ordered_index_settings=sum(r['ordered_index_settings'] for r in rows),
                   horizons=[0, 1, 2, 8], caps=[1, 3], maximum_exact_discrepancy='0', bounds=prod,
                   report_sha256=hashlib.sha256(numerical.encode()).hexdigest())
    write(destination/'CENSUS.json', summary)
    checkpoint('census_or_rebuild_complete', new_window)
    return summary, numerical, time.monotonic()-start


def main():
    p = argparse.ArgumentParser()
    p.add_argument('mode', choices=['rehearse', 'freeze', 'pilot', 'census', 'rebuild'])
    p.add_argument('--destination', type=Path)
    p.add_argument('--new-operational-window', action='store_true')
    args = p.parse_args()
    if args.mode == 'rehearse':
        rehearse()
    elif args.mode == 'freeze':
        freeze()
    elif args.mode == 'pilot':
        pilot()
    elif args.mode == 'census':
        summary, prose, seconds = census(ROOT/'generated/census')
        write(ROOT/'CENSUS.json', summary)
        (ROOT/'NUMERICAL_REPORT.md').write_text(prose)
        write(ROOT/'CENSUS_TIMING.json', dict(seconds=seconds))
    elif args.mode == 'rebuild':
        destination = args.destination
        engine.require(destination is not None and not destination.exists(), 'empty owned destination required')
        destination = destination.resolve()
        engine.require(destination.is_relative_to(ROOT/'generated'), 'rebuild destination must be owned generated storage')
        summary, prose, seconds = census(destination, args.new_operational_window)
        engine.require(summary == json.loads((ROOT/'CENSUS.json').read_text()), 'empty census rebuild differs')
        engine.require(prose == (ROOT/'NUMERICAL_REPORT.md').read_text(), 'numerical prose differs')
        rebuilt_controls, _ = controls(destination/'controls')
        engine.require(rebuilt_controls == json.loads((ROOT/'REHEARSAL.json').read_text())['controls'], 'empty control rebuild differs')
        write(destination/'REBUILD_RECEIPT.json', dict(PASS=True, cases=len(summary['cases']),
              certificates_matched=len(summary['certificate_pins']), controls=rebuilt_controls['control_cases'],
              faults=len(rebuilt_controls['faults']), numerical_prose_equal=True, bounds_equal=True,
              census_seconds=seconds, no_saved_state_kernel_or_law_inputs=True))
        print('PASS: complete empty reconstruction, all controls, exact laws, faults, bounds and numerical prose.', flush=True)

if __name__ == '__main__':
    main()
