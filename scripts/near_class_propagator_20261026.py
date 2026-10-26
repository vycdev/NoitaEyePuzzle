"""Synthetic-only controller, exact-path source reads, independent deck replay.

Each stage writes exclusive receipts. No historical evaluator answers are read.
"""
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

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'results/near_class_propagator_20261026'
GEN = OUT / 'generated'
START = '2026-10-26T15:54:26+00:00'
BUDGET = 14400
SEED = 20261026155426
LENGTHS = [98,102,117,101,136,123,118,119,113]
PREFIX = [24,24,2,2,2,2,2,2,24,2,2,2,2,2,2,2,2,2,2,2,2,5,5,5,5,5,5,9,9,9,5,5,5,20,20,20]
CRIBS = [24,24,24,5,9,5,20,20,20]
sys.dont_write_bytecode = True
os.environ.update(TEMP=str(GEN/'tmp'), TMP=str(GEN/'tmp'),
                  PIP_CACHE_DIR=str(GEN/'pip-cache'), PYTHONDONTWRITEBYTECODE='1')

def stamp(): return datetime.now(timezone.utc).isoformat()
def read(p): return json.loads(Path(p).read_bytes())
def put(p, v):
    p=Path(p);p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('x',encoding='utf8',newline='\n') as f:
        json.dump(v,f,separators=(',',':'),ensure_ascii=False);f.write('\n')
def pin(p):
    p=Path(p);b=p.read_bytes()
    return dict(path=p.relative_to(ROOT).as_posix(),bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def awake():
    v=ctypes.c_ulonglong()
    if not ctypes.windll.kernel32.QueryUnbiasedInterruptTime(ctypes.byref(v)): raise OSError('clock')
    return v.value/1e7
def clock(stage):
    now=time.time();a=awake();p=OUT/'CLOCK.jsonl'
    rows=[json.loads(x) for x in p.read_text().splitlines()] if p.exists() else []
    if rows:
        active=rows[0]['initial_active_seconds']+a-rows[0]['awake']
        gap=max(0,now-rows[0]['epoch']-(a-rows[0]['awake']))
    else: active=now-datetime.fromisoformat(START).timestamp();gap=0
    row=dict(stage=stage,utc=stamp(),epoch=now,awake=a,
             initial_active_seconds=rows[0]['initial_active_seconds'] if rows else active,
             active_seconds=active,sleep_gap_seconds=gap,remaining_seconds=BUDGET-active)
    OUT.mkdir(parents=True,exist_ok=True)
    with p.open('a',encoding='utf8') as f:f.write(json.dumps(row)+'\n')
    if active>=BUDGET:raise TimeoutError('Four-hour measured awake cap')
    return row
def borrowed(path,names):
    t=ast.parse((ROOT/path).read_text(encoding='utf8'))
    body=[x for x in t.body if isinstance(x,ast.FunctionDef) and x.name in names]
    assert {x.name for x in body}==set(names)
    exec(compile(ast.Module(body=body,type_ignores=[]),path,'exec'),globals())
def functions():
    borrowed('scripts/anomaly_scan_20261025.py',['lcp','natural_tree','source_packet'])
    borrowed('scripts/near_class_recovery_gate_20261025.py',['legal','key','physical','source','pairs'])
def corpus(lang):return read(ROOT/f'results/near_class_replication_20261025/generated/CORPUS_{lang}.json')
def packet(path,ct,known,a,n=83):
    with Path(path).open('x',encoding='ascii') as f:
        f.write(f'{n} {a} {len(ct)}\n')
        for c,k in zip(ct,known):f.write(f'{len(c)} {len(k)}\n'+' '.join(map(str,c))+'\n'+' '.join(map(str,k))+'\n')
def oracle(path,k,mask=7):
    q=[0]*len(k['S'])
    for i,x in enumerate(k['S']):q[x]=i
    with Path(path).open('x',encoding='ascii') as f:
        f.write(' '.join(map(str,[mask]+q+k['read']+list(itertools.chain.from_iterable(k['transpositions'])))))
def decode(k,ct):
    n=len(k['S']);out=[]
    for c in ct:
        deck=list(range(n));text=[]
        for x in c:
            bs=[b for b,r in enumerate(k['read']) if deck[r]==x]
            if not bs:return None
            b=bs[0];text.append(b);u,v=k['transpositions'][b];old=deck
            deck=[old[k['S'][v if j==u else u if j==v else j]] for j in range(n)]
        out.append(text)
    return out
def run(stem,seconds=30,kfile=None):
    before=clock('Before native '+stem)
    if before['remaining_seconds']<seconds+180:raise TimeoutError('Closeout reserve')
    inp=GEN/'solver'/f'{stem}.txt';dest=GEN/'solver'/f'{stem}.out.json'
    assert not dest.exists()
    cmd=[str(GEN/'solver/propagator.exe'),str(inp),str(dest),str(seconds)]
    if kfile:cmd.append(str(kfile))
    source_pin=pin(ROOT/'scripts/near_class_propagator_20261026.cpp')
    with (GEN/'solver'/f'{stem}.log').open('x',encoding='utf8') as log:
        child=subprocess.Popen(cmd,cwd=GEN/'solver',stdout=log,stderr=subprocess.STDOUT)
        # Only own child may be terminated; awake watchdog, never UTC timeout.
        began=awake()
        while child.poll() is None:
            time.sleep(.2)
            if awake()-began>seconds+90:
                child.terminate();child.wait();raise TimeoutError('Own child awake watchdog')
    assert child.returncode==0,(stem,child.returncode)
    v=read(dest)
    put(OUT/'seals'/f'{stem}.json',dict(created_utc=stamp(),input=pin(inp),output=pin(dest),
         source=source_pin,binary=pin(GEN/'solver/propagator.exe'),budget_seconds=seconds,
         oracle=pin(kfile) if kfile else None,clock=clock('After native '+stem)))
    print(json.dumps(dict(case=stem,**{k:x for k,x in v.items() if k not in ['key','plaintext']})),flush=True)
    return v
def setup():
    for sub in ['tmp','pip-cache','solver','evaluator','controls','source_versions']:(GEN/sub).mkdir(parents=True,exist_ok=True)
    clock('Start scope checkpoint')
    historical=['notes/NEAR_CLASS_CRIB_FEASIBILITY_20261025.md',
       'scripts/near_class_crib_solver_20261025.py','scripts/near_class_crib_feasibility_20261025.py',
       'scripts/near_class_recovery_gate_20261025.py','scripts/anomaly_scan_20261025.py',
       'results/near_class_replication_20261025/generated/CORPUS_en.json',
       'results/near_class_replication_20261025/generated/CORPUS_fi.json',
       'results/near_class_recovery_gate_20261025/generated/development/lm_en.f32',
       'results/near_class_recovery_gate_20261025/generated/development/lm_fi.f32']
    put(OUT/'SCOPE.json',dict(start_utc=START,budget_awake_seconds=BUDGET,first_clock=clock('Scope frozen'),
        authorization='Current owner/orchestrator prompt: synthetic-only direct near-class propagator, benchmark, wrong-crib/cost, documentation/checks/commit/push.',
        baseline=subprocess.check_output(['git','rev-parse','HEAD'],text=True,cwd=ROOT).strip(),
        historical_pins=[pin(ROOT/p) for p in historical],subagents=0,
        input_allowlist=historical+['AGENTS.md','notes/IDEAS.md','notes/SOLVE_GOAL.md','README.md','data/research-map.json','scripts/check_artifact_budget.py','scripts/build_research_map.py','tests/test_research_map.cjs'],
        owned=['scripts/near_class_propagator_20261026.cpp','scripts/near_class_propagator_20261026.py','results/near_class_propagator_20261026/','notes/NEAR_CLASS_PROPAGATOR_20261026.md','notes/IDEAS.md','README.md','AGENTS.md','data/research-map.json','research-map.html'],
        restrictions='No Eye file read/hash/fit; no private fixture/historical answer/game/save/login/contact/external post/global install/other-process intervention/settings/power or event logs. All task/temp/cache writes repository-local.',
        clock_definition='UTC plus QueryUnbiasedInterruptTime; measured awake elapsed including preparation and closeout, not summed parallel CPU; initial pre-clock preparation charged as UTC.'))
    for p in ['AGENTS.md','notes/IDEAS.md','README.md','data/research-map.json']:(GEN/'source_versions'/Path(p).name).write_bytes((ROOT/p).read_bytes())
def build():
    clock('Before compile')
    cmd=['clang++','-O3','-std=c++17',str(ROOT/'scripts/near_class_propagator_20261026.cpp'),'-o',str(GEN/'solver/propagator.exe')]
    r=subprocess.run(cmd,cwd=ROOT,text=True,capture_output=True)
    (GEN/'controls/build.log').write_text(r.stdout+r.stderr,encoding='utf8');assert r.returncode==0,r.stderr
    put(OUT/'BUILD.json',dict(command=cmd,source=pin(ROOT/'scripts/near_class_propagator_20261026.cpp'),binary=pin(GEN/'solver/propagator.exe'),clock=clock('Build checkpoint')))
def controls():
    functions();rows=[];rng=random.Random(SEED+1)
    # Full-size controls before any unknown-key benchmark.
    for lang in ['en','fi']:
        c=corpus(lang);pt=source(c,rng);k=key(rng,len(c['alphabet']));ct=physical(k,pt)
        stem='control_'+lang;packet(GEN/'solver'/f'{stem}.txt',ct,pt,len(c['alphabet']));kp=GEN/'controls'/f'{stem}.key';oracle(kp,k)
        v=run(stem,10,kp);assert v['status']=='SAT' and v['plaintext']==pt
        assert legal(v['key']) and physical(v['key'],pt)==ct and decode(v['key'],ct)==pt
        assert v['awake_seconds']<10
        rows.append(dict(language=lang,characters=sum(LENGTHS),**{x:y for x,y in v.items() if x not in ['key','plaintext']}))
    put(OUT/'SUPPLIED_KEY_CONTROLS.json',dict(status='PASS',rows=rows,gate_credit=0,clock=clock('Supplied-key prerequisite PASS')))
def tiny():
    functions();rng=random.Random(SEED+2);rows=[];n=4;a=2
    # Exhaustive independent physical oracle, including genuinely wrong cribs.
    for trial in range(12):
        k=key(rng,a,n);pt=[[rng.randrange(a) for _ in range(10)] for _ in range(2)];ct=physical(k,pt,n)
        known=[s[:(10 if trial<4 else 4)] for s in pt]
        if trial%3==2:known[1][0]=1-known[0][0]
        expected=False;witness=None;examined=0
        taus=[[-1,-1]]+[list(x) for x in itertools.combinations(range(n),2)]
        for ss in itertools.permutations(range(n)):
            if expected:break
            for rr in itertools.permutations(range(n),a):
                if expected:break
                if set(ss[x] for x in rr)&set(rr):continue
                for ts in itertools.product(taus,repeat=a):
                    kk=dict(S=list(ss),read=list(rr),transpositions=list(ts));examined+=1
                    if not legal(kk,n):continue
                    dec=decode(kk,ct)
                    if dec is not None and all(p[:len(q)]==q for p,q in zip(dec,known)):
                        expected=True;witness=kk;break
        stem=f'tiny_{trial:02}';packet(GEN/'solver'/f'{stem}.txt',ct,known,a,n)
        v=run(stem,15);assert v['status']==('SAT' if expected else 'UNSAT'),(trial,expected,v)
        if expected:assert legal(v['key'],n) and physical(v['key'],v['plaintext'],n)==ct
        rows.append(dict(trial=trial,expected_sat=expected,enumerated_factor_tuples=examined,**{x:y for x,y in v.items() if x not in ['key','plaintext']}))
    put(OUT/'TINY_EXHAUSTIVE_CONTROLS.json',dict(status='PASS',rows=rows,clock=clock('Tiny exhaustive checkpoint')))
def freeze():
    assert read(OUT/'SUPPLIED_KEY_CONTROLS.json')['status']=='PASS'
    assert read(OUT/'TINY_EXHAUSTIVE_CONTROLS.json')['status']=='PASS'
    put(OUT/'PROTOCOL.json',dict(created_utc=stamp(),seed=SEED+100,source=pin(ROOT/'scripts/near_class_propagator_20261026.cpp'),binary=pin(GEN/'solver/propagator.exe'),
         cases=8,languages=['en']*4+['fi']*4,geometry=LENGTHS,crib_lengths=CRIBS,
         full_budget_seconds=240,partial_budget_seconds=120,wrong_budget_seconds=30,
         partial_levels=['opening',32,64,96],stop_rule='First complete legal key decoding ALL ciphertext and satisfying ALL cribs; timeout UNKNOWN. Keys need not match planted key.',
         partial_implementation='Known-prefix path propagation; full latent suffix is checked at every complete-key leaf. No suffix propagation before complete key. Counts found are not exhaustive counts.',
         source_law='Prior all-template character/.12 Poisson edits, same public development corpora; fresh source/key seeds, no evaluator key given. Exploratory feasibility, not recovery gate.',
         language_continuation='If solver supplies a complete legal key, deterministic exact decoding supplies continuation; language cannot alter decoded plaintext without a new legal key. On no-key outcomes continuation is not reached. Separate token-oracle language diagnostic allowed, explicitly no key-recovery credit.',
         gate_credit=0,clock=clock('Freeze checkpoint BEFORE case generation')))
def generate():
    functions();protocol=read(OUT/'PROTOCOL.json');assert protocol['source']==pin(ROOT/'scripts/near_class_propagator_20261026.cpp')
    rng=random.Random(protocol['seed']);rows=[]
    for lang in ['en','fi']:
        c=corpus(lang)
        for i in range(4):
            ident=f'{lang}_{i+1:02}';pt=source(c,rng);k=key(rng,len(c['alphabet']));ct=physical(k,pt)
            assert pairs(pt)==PREFIX and pairs(ct)==PREFIX
            truth=GEN/'evaluator'/f'{ident}.json';put(truth,dict(plaintext=pt,key=k,alphabet=c['alphabet']))
            for level in ['full','opening',32,64,96]:
                lengths=LENGTHS if level=='full' else CRIBS if level=='opening' else [level]*9
                known=[p[:x] for p,x in zip(pt,lengths)]
                packet(GEN/'solver'/f'{ident}_{level}.txt',ct,known,len(c['alphabet']))
            # Plausible fresh natural roots: English from a bounded distinct draw;
            # Finnish has only one source root, so public second-source path below.
            if lang=='en':
                for attempt in range(200):
                    wp=source(c,rng)
                    wrong=[s[:l] for s,l in zip(wp,CRIBS)]
                    if wrong!=[s[:l] for s,l in zip(pt,CRIBS)]:break
                else:raise RuntimeError('No distinct English crib in bounded draw')
                packet(GEN/'solver'/f'{ident}_wrong.txt',ct,wrong,len(c['alphabet']))
            rows.append(dict(id=ident,language=lang,truth=pin(truth),packets=[pin(GEN/'solver'/f'{ident}_{x}.txt') for x in ['full','opening',32,64,96]]))
    put(OUT/'INPUTS.json',dict(seed=protocol['seed'],cases=rows,clock=clock('Fresh inputs checkpoint')))
def batch(kind):
    functions();protocol=read(OUT/'PROTOCOL.json');assert protocol['source']==pin(ROOT/'scripts/near_class_propagator_20261026.cpp')
    rows=[]
    levels=['full'] if kind=='full' else ['opening',32,64,96]
    for level in levels:
        for item in read(OUT/'INPUTS.json')['cases']:
            ident=item['id'];v=run(f'{ident}_{level}',protocol['full_budget_seconds'] if level=='full' else protocol['partial_budget_seconds'])
            # Seal above before evaluator reveal; actual solver sees only packet.
            truth=read(GEN/'evaluator'/f'{ident}.json');pt=truth['plaintext']
            row=dict(id=ident,level=level,**{x:y for x,y in v.items() if x not in ['key','plaintext']})
            if v['status']=='SAT':
                ct=physical(truth['key'],pt);assert legal(v['key']) and physical(v['key'],v['plaintext'])==ct
                row.update(exact_plaintext=v['plaintext']==pt,correct_characters=sum(x==y for p,q in zip(v['plaintext'],pt) for x,y in zip(p,q)))
            else:row.update(exact_plaintext=False,continuation='Not reached: no full key')
            rows.append(row);put(OUT/'evaluations'/f'{ident}_{level}.json',row)
    put(OUT/f'BENCHMARK_{kind.upper()}.json',dict(rows=rows,clock=clock(kind+' benchmark checkpoint'),gate_credit=0))
def main():
    p=argparse.ArgumentParser();p.add_argument('stage',choices=['setup','build','controls','tiny','freeze','generate','full','partial']);args=p.parse_args()
    for sub in ['tmp','pip-cache','solver','evaluator','controls','source_versions']:(GEN/sub).mkdir(parents=True,exist_ok=True)
    if not ctypes.windll.kernel32.SetThreadExecutionState(0x80000001):raise OSError('wake request')
    try:
        if args.stage in ['full','partial']:batch(args.stage)
        else:globals()[args.stage]()
    finally:ctypes.windll.kernel32.SetThreadExecutionState(0x80000000)
if __name__=='__main__':main()
