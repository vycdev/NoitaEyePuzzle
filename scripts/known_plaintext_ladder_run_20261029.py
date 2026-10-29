"""Frozen, resumable synthetic pilot controller. Only its own children are stopped."""
import sys
sys.dont_write_bytecode = True
import datetime as dt
import hashlib
import json
import os
from pathlib import Path
import subprocess
import time

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'results/known_plaintext_ladder_20261029'
GEN = OUT / 'generated'
PYTHON = '/Users/vycdev/eyeloop/venv/bin/python'
START = dt.datetime.fromisoformat('2026-10-29T03:57:37+00:00')
ENV = dict(os.environ, TMPDIR=str(GEN/'tmp'), TMP=str(GEN/'tmp'), TEMP=str(GEN/'tmp'),
           PYTHONDONTWRITEBYTECODE='1', OMP_NUM_THREADS='1', OPENBLAS_NUM_THREADS='1',
           MKL_NUM_THREADS='1', VECLIB_MAXIMUM_THREADS='1', NUMEXPR_NUM_THREADS='1',
           UV_THREADPOOL_SIZE='1', NODE_OPTIONS='--v8-pool-size=1')


def pin(p):
    b = p.read_bytes()
    return dict(path=str(p.relative_to(ROOT)), bytes=len(b), sha256=hashlib.sha256(b).hexdigest())


def put(name, value):
    with (OUT/name).open('x') as f:
        json.dump(value, f, indent=2)
        f.write('\n')


def clock(stage):
    now = dt.datetime.now(dt.timezone.utc)
    base_path = OUT/'CLOCK_BASE.json'
    if not base_path.exists():
        put('CLOCK_BASE.json', dict(monotonic=time.monotonic(), initial_charge=(now-START).total_seconds()))
    base = json.loads(base_path.read_text())
    elapsed = max((now-START).total_seconds(), time.monotonic()-base['monotonic']+base['initial_charge'])
    row = dict(stage=stage, utc=now.isoformat(), awake_seconds=elapsed, remaining_s=10800-elapsed)
    with (OUT/'CLOCK.jsonl').open('a') as f:
        f.write(json.dumps(row)+'\n')
    assert elapsed < 10800, 'Hard three-hour cap'
    return row


def freeze():
    clock('before stage 1 freeze')
    files = ['scripts/known_plaintext_ladder_20261029.cjs',
             'scripts/known_plaintext_ladder_solver_20261029.py',
             'scripts/known_plaintext_ladder_run_20261029.py',
             'scripts/known_plaintext_ladder_audit_20261029.py',
             'scripts/repeat_map_redteam_synthetic_20261029.cjs',
             'scripts/repetition_structure_20261029.cjs',
             'scripts/fingerprint_catalogue_20261029.cjs',
             'scripts/family_discrimination_20261027.cjs',
             'scripts/near_class_hybrid_20261025.cjs',
             'scripts/related_text_models_20261025.cjs',
             'scripts/anomaly_scan_20261025.cjs']
    cases = [dict(id=f'{family}_{lang}', family=family, mi=mi, trial=trial)
             for family, mi in [('cycle3', 3), ('full_xgak', 4)]
             for lang, trial in [('en', 13000005), ('fi', 13000008)]]
    protocol = dict(frozen_utc=dt.datetime.now(dt.timezone.utc).isoformat(), start_utc=START.isoformat(),
        cap_awake_s=10800, workers=2, solver_threads=1, subagents=0, pilot_cases=cases,
        pilot=dict(characters=200, body_lengths=[98,102], known='all', seconds_per_case=180,
                   fixed_key_control_seconds=60, outer_grace_seconds=30,
                   success='Exact canonical key equality under the declared position gauge AND exact independent re-encryption.',
                   continuation='2/2 exact per family AND measured linear character-count projection <=600s. Projection is a screening heuristic, never a reliable SAT scaling forecast.',
                   stop='If both families fail, stop after pilot and closeout; do not run full, dose or equality stages.'),
        solver=dict(engine='z3 5.3.2', seed=291337, method='Exact observed-card trajectories; all physical permutations legal; common reset; no key hints.',
                    cycle3_gauge='Choose S(p)=p+1 and phi(card0)=0; retain all named read sites and oriented per-letter 3-cycles.',
                    xgak_gauge='Only slot relabelings h with h(0)=0; canonical deck swaps card0 with the unknown card initially at slot0.',
                    selection='First SAT model; output sealed before answer comparison; UNKNOWN is not UNSAT.',
                    ambiguity='Post-answer diagnostic only: exhibit distinct legal keys with identical full given plaintext/ciphertext; never count a planted-key witness as an unknown solve.'),
        source='Unchanged step-68 E.eyeVariant; p=.6 motif, cap30, lags30/35; use first two bodies for pilot, all nine if pilot passes. P.makeKey unchanged.',
        full_plan=dict(cases_per_family=8, languages={'en':4,'fi':4}, seconds_per_case=600,
                       trials=[13100004,13100005,13100006,13100013,13100007,13100008,13100009,13100010],
                       note='No full plants generated or solved unless that family passes stage1. Book-language balance checked before generation.'),
        dose_plan=dict(levels=['opening',32,64,96],known='contiguous body prefixes, opening uses the existing OPEN+1 protected prefix',
                       cases='same 8 full plants', seconds_per_case=60, wrong_cases_per_level=3,
                       success='>=98% correct; all remaining differences certified by a legal key reproducing every ciphertext; exact re-encryption; no projected invalid decodes.',
                       completion_count='first legal witness plus blocked-model search; counts lower bounds unless exhausted',
                       threshold='smallest tested level with >=6/8 successes',
                       prerequisite='A new stage3 input-only solver protocol and its hash are required before any stage3 solve; no corpus/source restriction invented after answers.'),
        equality_plan=dict(prerequisite='Stage3 >=6/8 at some L',level='next lower level',
                           edges='unchanged synthetic direct detector edges, retractable',control='equal count random wrong edges'),
        inputs='Explicit scripts, named notes, nine exact source-book paths from historical PROTOCOL; no Eye message/map, private fixture or historical answer files.',
        scope='Tier1 capability experiment, zero owner recovery-gate credit, no Eye run authorized.',
        code=[pin(ROOT/p) for p in files])
    put('PROTOCOL.json', protocol)
    p = pin(OUT/'PROTOCOL.json')
    (OUT/'PROTOCOL.sha256').write_text(p['sha256']+'  PROTOCOL.json\n')
    put('PRESERVATION.json',dict(baseline=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),
        files=[pin(ROOT/p) for p in ['AGENTS.md']+files[4:]]))
    print(json.dumps(dict(frozen=p, clock=clock('stage1 protocol frozen'))),flush=True)


def pilot(mode):
    clock('before stage1 '+mode)
    protocol=json.loads((OUT/'PROTOCOL.json').read_text())
    assert pin(OUT/'PROTOCOL.json')['sha256']==(OUT/'PROTOCOL.sha256').read_text().split()[0]
    for p in protocol['code']:
        assert pin(ROOT/p['path'])==p, 'Frozen implementation changed: '+p['path']
    rows=[]
    for offset in [0,2]:
        jobs=[]
        try:
            for case in protocol['pilot_cases'][offset:offset+2]:
                name=mode+'_'+case['id'];op=GEN/'outputs'/f'{name}.json'
                if op.exists():
                    rows.append(dict(id=case['id'],output=pin(op),resumed=True));continue
                log=(GEN/'logs'/f'{name}.log').open('x')
                seconds=60 if mode=='fixed' else 180
                args=[PYTHON,str(ROOT/'scripts/known_plaintext_ladder_solver_20261029.py'),
                      str(GEN/'inputs'/f"{case['id']}.json"),str(op),str(seconds)]
                if mode=='fixed':args.append(str(GEN/'evaluator'/f"{case['id']}.json"))
                child=subprocess.Popen(args,cwd=ROOT,env=ENV,stdout=log,stderr=log)
                jobs.append((case,child,log,op,time.monotonic(),seconds))
            for case,child,log,op,begin,seconds in jobs:
                try:
                    rc=child.wait(timeout=max(.1,seconds+30-(time.monotonic()-begin)))
                except subprocess.TimeoutExpired:
                    child.terminate();child.wait(timeout=10);rc=child.returncode
                log.close()
                if not op.exists():
                    op.write_text(json.dumps(dict(status='UNKNOWN(outer cap)',seconds=time.monotonic()-begin,exit_code=rc))+'\n')
                output=json.loads(op.read_text())
                rows.append(dict(id=case['id'],exit_code=rc,output=pin(op),**{k:v for k,v in output.items() if k not in ('key','statistics')}))
                print(json.dumps(rows[-1]),flush=True)
        finally:
            for _,child,log,_,_,_ in jobs:
                if child.poll() is None:child.terminate();child.wait(timeout=10)
                log.close()
        clock(f'stage1 {mode} batch{offset//2} checkpoint')
    put(('FIXED_CONTROLS' if mode=='fixed' else 'PILOT_SEAL')+'.json',dict(rows=rows,clock=clock('stage1 '+mode+' sealed')))


if __name__=='__main__':
    if sys.argv[1]=='freeze':freeze()
    elif sys.argv[1] in ('fixed','unknown'):pilot(sys.argv[1])
    else:raise ValueError('mode')
