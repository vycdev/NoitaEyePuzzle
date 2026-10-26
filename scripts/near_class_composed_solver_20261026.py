"""Synthetic-only composed-action experiment; exclusive outputs and awake caps."""
import argparse
import ast
from collections import defaultdict
import ctypes
from datetime import datetime, timezone
import hashlib
import itertools
import json
import math
import os
from pathlib import Path
import random
import re
import subprocess
import sys
import time

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'results/near_class_composed_solver_20261026'
GEN=OUT/'generated'
START='2026-10-26T17:16:50+00:00'
BUDGET=14400
SEED=20261026171650
LENGTHS=[98,102,117,101,136,123,118,119,113]
PREFIX=[24,24,2,2,2,2,2,2,24,2,2,2,2,2,2,2,2,2,2,2,2,5,5,5,5,5,5,9,9,9,5,5,5,20,20,20]
CRIBS=[24,24,24,5,9,5,20,20,20]
sys.dont_write_bytecode=True
os.environ.update(TEMP=str(GEN/'tmp'),TMP=str(GEN/'tmp'),PIP_CACHE_DIR=str(GEN/'pip-cache'),PYTHONDONTWRITEBYTECODE='1')

def stamp():return datetime.now(timezone.utc).isoformat()
def read(p):return json.loads(Path(p).read_bytes())
def put(p,v):
    p=Path(p);p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('x',encoding='utf8',newline='\n') as f:json.dump(v,f,separators=(',',':'),ensure_ascii=False);f.write('\n')
def pin(p):
    p=Path(p);b=p.read_bytes();return dict(path=p.relative_to(ROOT).as_posix(),bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def awake():
    t=ctypes.c_ulonglong();assert ctypes.windll.kernel32.QueryUnbiasedInterruptTime(ctypes.byref(t));return t.value/1e7
def clock(stage):
    rows=[json.loads(s) for s in (OUT/'CLOCK.jsonl').read_text().splitlines()];first=rows[0];now=time.time();a=awake()
    active=first['initial_active_seconds']+a-first['awake']
    v=dict(stage=stage,utc=stamp(),epoch=now,awake=a,active_seconds=active,remaining_seconds=BUDGET-active,sleep_gap_seconds=max(0,now-first['epoch']-a+first['awake']))
    with (OUT/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(v)+'\n')
    if active>=BUDGET:raise TimeoutError('four-hour measured awake cap')
    return v
def borrowed(path,names):
    tree=ast.parse((ROOT/path).read_text(encoding='utf8'));body=[x for x in tree.body if isinstance(x,ast.FunctionDef) and x.name in names]
    assert {x.name for x in body}==set(names);exec(compile(ast.Module(body=body,type_ignores=[]),path,'exec'),globals())
def functions():
    borrowed('scripts/anomaly_scan_20261025.py',['lcp','natural_tree','source_packet'])
    borrowed('scripts/near_class_recovery_gate_20261025.py',['legal','key','physical','source','pairs'])
    borrowed('scripts/near_class_propagator_20261026.py',['packet','oracle','decode'])
def corpus(lang):return read(ROOT/f'results/near_class_replication_20261025/generated/CORPUS_{lang}.json')
def read_packet(path):
    it=iter(map(int,Path(path).read_text().split()));n=next(it);a=next(it);m=next(it);ct=[];known=[]
    for _ in range(m):
        l=next(it);k=next(it);ct.append([next(it) for _ in range(l)]);known.append([next(it) for _ in range(k)])
    return dict(n=n,a=a,ciphertext=ct,known=known)
def setup():
    historical=['notes/NEAR_CLASS_PROPAGATOR_20261026.md','scripts/near_class_propagator_20261026.cpp','scripts/near_class_propagator_20261026.py','scripts/near_class_propagator_analysis_20261026.py','scripts/anomaly_scan_20261025.py','scripts/near_class_recovery_gate_20261025.py','results/near_class_replication_20261025/generated/CORPUS_en.json','results/near_class_replication_20261025/generated/CORPUS_fi.json','results/near_class_propagator_20261026/SUMMARY.json','results/near_class_propagator_20261026/BENCHMARK_FULL.json','results/near_class_propagator_20261026/BENCHMARK_PARTIAL.json','results/near_class_propagator_20261026/WRONG_CRIBS.json']
    put(OUT/'SCOPE.json',dict(start=START,cap=BUDGET,definition='UTC and Windows unbiased awake elapsed, including preparation and closeout, not summed process CPU.',historical_pins=[pin(ROOT/p) for p in historical],input_allowlist=historical+['AGENTS.md','notes/IDEAS.md','notes/SOLVE_GOAL.md','README.md','data/research-map.json','scripts/check_artifact_budget.py','scripts/build_research_map.py','tests/test_research_map.cjs'],owned=['scripts/near_class_composed_solver_20261026.cpp','scripts/near_class_composed_solver_20261026.py','results/near_class_composed_solver_20261026/','notes/NEAR_CLASS_COMPOSED_SOLVER_20261026.md','notes/IDEAS.md','README.md','AGENTS.md','research-map.html'],subagents=0,gate_credit=0,clock=clock('Setup checkpoint')))
def build():
    clock('Before compilation');src=ROOT/'scripts/near_class_composed_solver_20261026.cpp';dest=GEN/'solver/composed_v2.exe'
    if dest.exists():raise FileExistsError('preserve build; use an explicit version')
    cmd=['clang++','-O3','-std=c++17','-Wall','-Wextra',str(src),'-o',str(dest)]
    v=subprocess.run(cmd,capture_output=True,text=True,cwd=GEN/'tmp');(GEN/'controls/build_v2.log').write_text(v.stdout+v.stderr);assert v.returncode==0,v.stderr
    put(OUT/'BUILD_v2.json',dict(command=cmd,source=pin(src),binary=pin(dest),clock=clock('Build checkpoint')))
def run(stem,seconds=30,kfile=None,binary='composed_v2.exe'):
    before=clock('Before '+stem)
    if before['remaining_seconds']<seconds+300:raise TimeoutError('closeout reserve')
    inp=GEN/'solver'/f'{stem}.txt';dest=GEN/'solver'/f'{stem}.out.json';assert not dest.exists()
    cmd=[str(GEN/'solver'/binary),str(inp),str(dest),str(seconds)]
    if kfile:cmd.append(str(kfile))
    with (GEN/'solver'/f'{stem}.log').open('x') as log:
        # No unrelated process is inspected, terminated or altered.
        child=subprocess.Popen(cmd,cwd=GEN/'solver',stdout=log,stderr=subprocess.STDOUT);begin=awake()
        while child.poll() is None:
            time.sleep(.2)
            if awake()-begin>seconds+90:child.terminate();child.wait();raise TimeoutError('own-child awake watchdog')
    assert child.returncode==0,(stem,child.returncode)
    v=read(dest);put(OUT/'seals'/f'{stem}.json',dict(created=stamp(),input=pin(inp),output=pin(dest),binary=pin(GEN/'solver'/binary),source=pin(ROOT/'scripts/near_class_composed_solver_20261026.cpp'),oracle=pin(kfile) if kfile else None,budget=seconds,clock=clock('Sealed '+stem)))
    print(json.dumps(dict(case=stem,**{k:x for k,x in v.items() if k not in ['key','plaintext']})),flush=True);return v
def verified(v,p):
    if v['status']!='SAT':return False
    assert legal(v['key'],p['n']) and physical(v['key'],v['plaintext'],p['n'])==p['ciphertext'] and decode(v['key'],p['ciphertext'])==v['plaintext']
    assert all(s[:len(k)]==k for s,k in zip(v['plaintext'],p['known']));return True
def controls():
    functions();rows=[];rng=random.Random(SEED+1)
    for lang in ['en','fi']:
        c=corpus(lang);pt=source(c,rng);k=key(rng,len(c['alphabet']));ct=physical(k,pt)
        put(GEN/'controls'/f'{lang}_fresh_v3.json',dict(plaintext=pt,key=k,ciphertext=ct))
        for mask in [7,3,1,2]:
            stem=f'control3_{lang}_{mask}';packet(GEN/'solver'/f'{stem}.txt',ct,pt,len(c['alphabet']));kp=GEN/'controls'/f'{stem}.key';oracle(kp,k,mask)
            v=run(stem,10 if mask==7 else 60,kp);verified(v,read_packet(GEN/'solver'/f'{stem}.txt'))
            rows.append(dict(id=stem,language=lang,supplied_mask=mask,**{x:y for x,y in v.items() if x not in ['key','plaintext']}))
            if mask==7:assert v['status']=='SAT' and v['plaintext']==pt
    put(OUT/'COMPONENT_CONTROLS_v2.json',dict(rows=rows,clock=clock('Fresh component controls checkpoint'),gate_credit=0))
def tiny():
    functions();rng=random.Random(SEED+2);rows=[];n=4;a=2;taus=[[-1,-1]]+[list(x) for x in itertools.combinations(range(n),2)]
    allkeys=[]
    for ss in itertools.permutations(range(n)):
        for rr in itertools.permutations(range(n),a):
            if set(ss[x] for x in rr)&set(rr):continue
            for ts in itertools.product(taus,repeat=a):
                kk=dict(S=list(ss),read=list(rr),transpositions=list(ts))
                if legal(kk,n):allkeys.append(kk)
    for trial in range(36):
        if trial<18:
            kk=key(rng,a,n);pt=[[rng.randrange(a) for _ in range(9)] for _ in range(3)];ct=physical(kk,pt,n);known=[s[:9 if trial%2 else 3] for s in pt]
            if trial%3==2:known[1][0]=1-known[0][0]
        else:
            ct=[]
            for _ in range(3):
                s=[rng.randrange(n)]
                for _ in range(8):s.append(rng.choice([x for x in range(n) if x!=s[-1]]))
                ct.append(s)
            known=[[rng.randrange(a) for _ in range(9 if trial%2 else 3)] for _ in range(3)]
        expected=False
        for kk in allkeys:
            dec=decode(kk,ct)
            if dec is not None and all(p[:len(q)]==q for p,q in zip(dec,known)):expected=True;break
        stem=f'tiny2_{trial:02}';packet(GEN/'solver'/f'{stem}.txt',ct,known,a,n);v=run(stem,10)
        assert v['status']==('SAT' if expected else 'UNSAT'),(trial,expected,v);verified(v,read_packet(GEN/'solver'/f'{stem}.txt'))
        rows.append(dict(trial=trial,expected_sat=expected,**{x:y for x,y in v.items() if x not in ['key','plaintext']}))
    put(OUT/'TINY_EXHAUSTIVE_v2.json',dict(status='PASS',all_legal_factor_keys=len(allkeys),rows=rows,clock=clock('Tiny oracle checkpoint')))
def freeze():
    assert read(OUT/'TINY_EXHAUSTIVE_v2.json')['status']=='PASS'
    assert all(x['status']=='SAT' for x in read(OUT/'COMPONENT_CONTROLS_v2.json')['rows'] if x['supplied_mask']==7)
    put(OUT/'PROTOCOL.json',dict(seed=SEED+100,source=pin(ROOT/'scripts/near_class_composed_solver_20261026.cpp'),controller=pin(Path(__file__)),binary=pin(GEN/'solver/composed_v2.exe'),cases=8,languages=['en']*4+['fi']*4,geometry=LENGTHS,openings=CRIBS,levels=['full','opening',32,64,96],full_seconds=240,partial_seconds=120,wrong_seconds=30,source_law='Unchanged all-template char/.12 Poisson substitution law; same public development books, fresh draws, not new-book validation.',success='First legal complete key decoding ALL ciphertext; exact whole plaintext separately. UNKNOWN counts as recovery failure, not exclusion. No original-key equality requirement.',partial='Known-prefix composed propagation; complete latent suffix checked at every complete-key leaf. No prefix witness is credited.',blinding='Synthetic exploratory diagnostic; solver process receives packet and explicit control hints only. Outputs sealed before evaluation. Controller owns/evaluates fresh answers; not a recovery gate or technical agent isolation.',gate_credit=0,clock=clock('Freeze before benchmark generation')))
def generate():
    functions();protocol=read(OUT/'PROTOCOL.json');assert protocol['source']==pin(ROOT/'scripts/near_class_composed_solver_20261026.cpp');rng=random.Random(protocol['seed']);rows=[]
    for lang in ['en','fi']:
        c=corpus(lang)
        for i in range(4):
            ident=f'{lang}_{i+1:02}';pt=source(c,rng);k=key(rng,len(c['alphabet']));ct=physical(k,pt);assert pairs(pt)==PREFIX and pairs(ct)==PREFIX
            truth=GEN/'evaluator'/f'{ident}.json';put(truth,dict(plaintext=pt,key=k,alphabet=c['alphabet']))
            packets=[]
            for level in protocol['levels']:
                lengths=LENGTHS if level=='full' else CRIBS if level=='opening' else [level]*9
                path=GEN/'solver'/f'{ident}_{level}.txt';packet(path,ct,[s[:l] for s,l in zip(pt,lengths)],len(c['alphabet']));packets.append(pin(path))
            rows.append(dict(id=ident,language=lang,truth=pin(truth),packets=packets))
    put(OUT/'INPUTS.json',dict(seed=protocol['seed'],cases=rows,clock=clock('Fresh benchmark generation checkpoint')))
def batch(kind):
    functions();protocol=read(OUT/'PROTOCOL.json');assert protocol['source']==pin(ROOT/'scripts/near_class_composed_solver_20261026.cpp') and protocol['binary']==pin(GEN/'solver/composed_v2.exe');rows=[]
    for level in (['full'] if kind=='full' else ['opening',32,64,96]):
        for item in read(OUT/'INPUTS.json')['cases']:
            ident=item['id'];stem=f'{ident}_{level}';v=run(stem,protocol['full_seconds'] if level=='full' else protocol['partial_seconds']);p=read_packet(GEN/'solver'/f'{stem}.txt');valid=verified(v,p)
            truth=read(GEN/'evaluator'/f'{ident}.json');row=dict(id=ident,level=level,**{k:x for k,x in v.items() if k not in ['key','plaintext']},legal_full_witness=valid,exact_plaintext=valid and v['plaintext']==truth['plaintext'])
            rows.append(row);put(OUT/'evaluations'/f'{stem}.json',row)
    put(OUT/f'BENCHMARK_{kind.upper()}.json',dict(rows=rows,clock=clock(kind+' checkpoint'),gate_credit=0))
def main():
    p=argparse.ArgumentParser();p.add_argument('stage',choices=['setup','build','controls','tiny','freeze','generate','full','partial']);args=p.parse_args()
    for sub in ['tmp','pip-cache','solver','evaluator','controls','source_versions']:(GEN/sub).mkdir(parents=True,exist_ok=True)
    assert ctypes.windll.kernel32.SetThreadExecutionState(0x80000001)
    try:
        if args.stage in ['full','partial']:batch(args.stage)
        else:globals()[args.stage]()
    finally:ctypes.windll.kernel32.SetThreadExecutionState(0x80000000)
if __name__=='__main__':main()
