"""Binding stage0. No fresh packets or Eye input access."""
import os
for k in ['OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS',
          'NUMEXPR_NUM_THREADS', 'VECLIB_MAXIMUM_THREADS', 'UV_THREADPOOL_SIZE']:
    os.environ[k] = '1'
import datetime as dt
import hashlib
import importlib.util
import json
import sys
from pathlib import Path
sys.dont_write_bytecode = True
from statistic import score, TIE_RULE

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[1]
START = dt.datetime.fromisoformat('2026-10-29T14:41:38+00:00')
OLD = ROOT / 'results/favoured_set_calibration_20261029'
SAVED = Path('/Users/vycdev/code/NoitaEyePuzzle-lane6') / OLD.relative_to(ROOT)
TAU = 0.04940309181933217

def pin(path):
    b = Path(path).read_bytes()
    return dict(path=str(path), bytes=len(b), sha256=hashlib.sha256(b).hexdigest())

def checkpoint(stage):
    now = dt.datetime.now(dt.timezone.utc)
    elapsed = (now - START).total_seconds()
    z = dict(stage=stage, utc=now.isoformat(), charged_awake_seconds=elapsed,
             remaining_seconds=10800-elapsed,
             basis='UTC elapsed on owner-declared never-sleep Mac')
    with (OUT/'CLOCK.jsonl').open('a') as f:
        f.write(json.dumps(z)+'\n')
    print(json.dumps(z), flush=True)
    assert elapsed < 10800

def main():
    checkpoint('stage0_before')
    (OUT/'generated/tmp').mkdir(parents=True, exist_ok=True)
    (OUT/'generated/cache').mkdir(exist_ok=True)
    manifest = json.loads((OLD/'GENERATED_MANIFEST.json').read_text())['files']
    auth = {Path(x['path']).name:x for x in manifest}
    spec = importlib.util.spec_from_file_location('unchanged127', OLD/'step127_run.py')
    old = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(old)
    cases = []
    inputs = []
    for kind in ['uniform', 'tc']:
        paths = [SAVED/'generated'/f'validation_{kind}{suffix}.jsonl'
                 for suffix in ['', '_estimates']]
        for path in paths:
            p = pin(path)
            assert p['sha256'] == auth[path.name]['sha256']
            assert p['bytes'] == auth[path.name]['bytes']
            inputs.append(p)
        packets, estimates = [[json.loads(s) for s in p.open()] for p in paths]
        for i in range(8):
            x, e = packets[i], estimates[i]
            clean = {k:x[k] for k in ['S','trial','language','book']}
            replay = old.calc(clean, 127700000 + (10000 if kind == 'tc' else 0) + i)
            assert replay == e, (kind, i, 'saved statistic mismatch')
            assert abs(replay['advantage'] - e['advantage']) <= 1e-12
            new = score(x['S'])
            # Fixed bijection, no new packet draws. Exact rational statistic.
            renamed = score([[(37*a+13)%83 for a in b] for b in x['S']])
            assert renamed['T'] == new['T']
            assert renamed['heldout_hits'] == new['heldout_hits']
            oldflag, newflag = e['advantage'] > TAU, new['T'] > TAU
            cases.append(dict(kind=kind, ordinal=i, trial=x['trial'],
                              old_T=e['advantage'], new_T=new['T'],
                              old_flag=oldflag, new_flag=newflag,
                              flipped=oldflag != newflag,
                              averaging_folds=sum(f['tie_weight'] not in ['0','1']
                                                  for f in new['folds'])))
    tau_pin = hashlib.sha256(json.dumps(TAU).encode()).hexdigest()
    rule_pin = hashlib.sha256(TIE_RULE.encode()).hexdigest()
    code = [pin(OUT/'statistic.py'), pin(OUT/'precheck.py'), pin(OLD/'step127_run.py')]
    seal = dict(code=code, tau=TAU, tau_sha256=tau_pin, tie_rule=TIE_RULE,
                tie_rule_sha256=rule_pin)
    z = dict(passed=True, saved_n=16, old_exact_matches=16, tolerance=1e-12,
             maximum_old_score_difference=0, fixed_selection='first8 validation packets per arm in file order',
             flag_flips=sum(x['flipped'] for x in cases), cases=cases, inputs=inputs,
             equivariance_checks=16, seal=seal,
             seal_sha256=hashlib.sha256(json.dumps(seal, sort_keys=True).encode()).hexdigest(),
             fresh_packets_drawn=0, eye_reads=0)
    with (OUT/'PRECHECK.json').open('x') as f:
        f.write(json.dumps(z, indent=2)+'\n')
    checkpoint('stage0_after_PASS')
    print(json.dumps(dict(precheck=True, flips=z['flag_flips'])))

if __name__ == '__main__':
    main()
