from __future__ import annotations
import contextlib, hashlib, importlib.util, io, json, subprocess, sys, time
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2]
HERE=Path(__file__).resolve()
OUT=HERE.parent
STARTED=json.loads((OUT/'STARTED.json').read_text(encoding='utf-8'))
CONTROL_STARTED=json.loads((OUT/'CONTROL_STARTED_v2.json').read_text(encoding='utf-8'))

def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def load_solver(rel, name):
    path=ROOT/rel
    expected=STARTED['source_hashes'][rel]
    if sha(path)!=expected: raise RuntimeError('pinned solver changed: '+rel)
    spec=importlib.util.spec_from_file_location(name,path); mod=importlib.util.module_from_spec(spec); spec.loader.exec_module(mod); return mod
def read_json(rel):
    p=ROOT/rel; raw=p.read_bytes(); return json.loads(raw.decode('utf-8')),hashlib.sha256(raw).hexdigest()
def verify(solver,bodies,texts,result,max_width):
    if result['status']=='MATCHED_FINITE_SOURCE': solver.verify(bodies,texts,result,max_width)
    elif result['key'] is not None or result['placements'] is not None: raise AssertionError('nonmatch retained partial key')

def worker(rel_solver, rel_fixture):
    solver=load_solver(rel_solver,'worker_solver')
    fixture,_=read_json(rel_fixture)
    bodies=fixture['cipher_bodies']; source=fixture['source_text']; max_width=3
    output=io.StringIO()
    with contextlib.redirect_stdout(output): result=solver.solve(bodies,[source]*len(bodies),max_unit_length=max_width,node_cap=200000)
    verify(solver,bodies,[source]*len(bodies),result,max_width)
    print(json.dumps({'status':result['status'],'nodes':result.get('nodes'),'key':result.get('key'),'placements':result.get('placements')}))

def main():
    if sys.argv[1:2]==['--worker']:
        worker(sys.argv[2],sys.argv[3]); return
    if CONTROL_STARTED['status']!='STARTED' or CONTROL_STARTED['driver_sha256']!=sha(HERE):
        raise RuntimeError('control driver source/marker mismatch')
    for rel,digest in CONTROL_STARTED['source_hashes'].items():
        if sha(ROOT/rel)!=digest: raise RuntimeError('control source pin changed: '+rel)
    source_screen='scripts/variable_unit_eye_source_screen.py'
    if sha(ROOT/source_screen)!=STARTED['source_hashes'][source_screen]: raise RuntimeError('screen source changed')
    old_rel='results/variable_unit_lazy_domains_v1/attempt_02/solver.py'
    new_rel='results/variable_unit_next_constraint_v1/solver.py'
    old=load_solver(old_rel,'old_solver'); new=load_solver(new_rel,'new_solver')
    tiny_rel='results/variable_unit_bidirectional_calibration_v1/controls.json'
    tiny,tiny_sha=read_json(tiny_rel)
    begun=time.monotonic(); tiny_rows=[]
    for ix,case in enumerate(tiny['oracle_cases']):
        results=[]
        for solver in (old,new):
            sink=io.StringIO()
            with contextlib.redirect_stdout(sink): r=solver.solve(case['bodies'],case['texts'],max_unit_length=case['max_unit_length'],node_cap=200000)
            verify(solver,case['bodies'],case['texts'],r,case['max_unit_length'])
            matched=r['status']=='MATCHED_FINITE_SOURCE'
            expected=case['expected_match']
            if matched!=expected: raise AssertionError({'case':ix,'status':r['status'],'expected':expected})
            results.append({'status':r['status'],'nodes':r.get('nodes')})
        if results[0]['status']!=results[1]['status']: raise AssertionError(('baseline/new status mismatch',ix,results))
        tiny_rows.append({'case':ix,'expected_match':case['expected_match'],'baseline':results[0],'improved':results[1]})
        if time.monotonic()-begun>60: raise TimeoutError('tiny controls exceeded 60 seconds')
    full=[]
    for ix in range(3):
        rel=f'results/variable_unit_bidirectional_calibration_v1/case_{ix}.json'
        raw_hash=sha(ROOT/rel); pair=[]
        for solver_rel in (old_rel,new_rel):
            proc=subprocess.run([sys.executable,str(HERE),'--worker',solver_rel,rel],cwd=ROOT,text=True,capture_output=True,timeout=60,check=False)
            if proc.returncode: raise RuntimeError({'case':ix,'solver':solver_rel,'returncode':proc.returncode,'stderr':proc.stderr[-2000:]})
            pair.append(json.loads(proc.stdout.strip().splitlines()[-1]))
        if any(r['status']!='MATCHED_FINITE_SOURCE' for r in pair): raise AssertionError(('plant not matched',ix,pair))
        full.append({'fixture':rel,'fixture_sha256':raw_hash,'baseline':{k:pair[0][k] for k in ('status','nodes')},'improved':{k:pair[1][k] for k in ('status','nodes')},'both_literal_witnesses':True})
    # Directly exercise a reachable partial-state shape: old token-count bound
    # passes, while fixed width for label 0 proves two left source chars cannot fit.
    body=[0,1,0]; key={0:'ABC'}; left=0; right=1; lo=2; hi=2; source_length=5
    old_pass=lo >= left+1 and source_length-hi >= len(body)-right
    left_min=sum(len(key[body[i]]) if body[i] in key else 1 for i in range(left+1))
    right_min=sum(len(key[body[i]]) if body[i] in key else 1 for i in range(right,len(body)))
    new_pass=lo>=left_min and source_length-hi>=right_min
    if not(old_pass and not new_pass and left_min==3 and right_min==4): raise AssertionError('strict-prune witness')
    fixture_hashes={tiny_rel:tiny_sha,**{x['fixture']:x['fixture_sha256'] for x in full}}
    result={'status':'PASS_SYNTHETIC_PRUNING_EQUIVALENCE','started_sha256':sha(OUT/'STARTED.json'),'fixture_hashes':fixture_hashes,'tiny_case_count':len(tiny_rows),'tiny_match_count':sum(x['expected_match'] for x in tiny_rows),'tiny_rows':tiny_rows,'fullsize_plants':full,'strict_prune_witness':{'body':body,'assigned_key':{'0':'ABC'},'lo':lo,'hi':hi,'source_length':source_length,'old_token_capacity_passes':old_pass,'new_fixed_width_capacity_passes':new_pass,'left_min':left_min,'right_min':right_min},'elapsed_seconds':time.monotonic()-begun,'limitations':['Synthetic controls only; no corpus/actual messages.','This necessary bound may add no pruning on a given fixture; it preserves exact statuses/witnesses.']}
    if result['elapsed_seconds']>60: raise TimeoutError('total local control cap exceeded')
    (OUT/'result_v2.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({'status':result['status'],'tiny_cases':len(tiny_rows),'fullsize':[x['improved'] for x in full],'strict_prune':new_pass,'seconds':result['elapsed_seconds']}),flush=True)

if __name__=='__main__': main()
