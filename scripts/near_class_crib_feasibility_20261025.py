"""Synthetic-only controller and independent physical replay for crib feasibility.

Only newly generated evaluator answers are read, after solver outputs are sealed.
Never imports historical experiment controllers or opens Eye/fixture/answer files.
"""
import argparse
import ast
from collections import defaultdict
import ctypes
from datetime import datetime,timezone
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
import unicodedata

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'results/near_class_crib_feasibility_20261025';GEN=OUT/'generated'
START='2026-10-25T21:27:46+00:00';BUDGET=14400;SEED=20261025212746
LENGTHS=[98,102,117,101,136,123,118,119,113]
PREFIX=[24,24,2,2,2,2,2,2,24,2,2,2,2,2,2,2,2,2,2,2,2,5,5,5,5,5,5,9,9,9,5,5,5,20,20,20]
CRIBS=[24,24,24,5,9,5,20,20,20]
os.environ.update(TEMP=str(GEN/'tmp'),TMP=str(GEN/'tmp'),PIP_CACHE_DIR=str(GEN/'pip-cache'),PYTHONDONTWRITEBYTECODE='1')
sys.dont_write_bytecode=True

def stamp():return datetime.now(timezone.utc).isoformat()
def read(p):return json.loads(Path(p).read_bytes())
def put(p,v):
    p=Path(p);p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('x',encoding='utf8',newline='\n') as f:f.write(json.dumps(v,separators=(',',':'),ensure_ascii=False)+'\n')
def pin(p):
    p=Path(p);b=p.read_bytes();return dict(path=p.relative_to(ROOT).as_posix(),bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def awake():
    v=ctypes.c_ulonglong()
    if not ctypes.windll.kernel32.QueryUnbiasedInterruptTime(ctypes.byref(v)):raise OSError('clock')
    return v.value/1e7
def clock(stage):
    now=time.time();a=awake();p=OUT/'CLOCK.jsonl';rows=[json.loads(x) for x in p.read_text().splitlines()] if p.exists() else []
    if rows:
        active=rows[0]['initial_active_seconds']+a-rows[0]['awake'];gaps=max(0,now-rows[0]['epoch']-(a-rows[0]['awake']))
    else:active=now-datetime.fromisoformat(START).timestamp();gaps=0
    row=dict(stage=stage,utc=stamp(),epoch=now,awake=a,initial_active_seconds=rows[0]['initial_active_seconds'] if rows else active,active_seconds=active,sleep_gap_seconds=gaps,remaining_seconds=BUDGET-active)
    OUT.mkdir(parents=True,exist_ok=True)
    with p.open('a',encoding='utf8') as f:f.write(json.dumps(row)+'\n')
    if active>=BUDGET:raise TimeoutError('Four-hour measured compute cap')
    return row

def borrowed(path,names):
    # Compile only audited pure function ASTs; never execute old module globals.
    t=ast.parse((ROOT/path).read_text(encoding='utf8'));body=[x for x in t.body if isinstance(x,ast.FunctionDef) and x.name in names]
    assert {x.name for x in body}==set(names)
    exec(compile(ast.Module(body=body,type_ignores=[]),path,'exec'),globals())

def setup():
    for n in ['tmp','pip-cache','python','solver','evaluator','development','sources','source_versions']:(GEN/n).mkdir(parents=True,exist_ok=True)
    clock('Start: authorization, source and solver preflight')
    allow=['AGENTS.md','notes/SOLVE_GOAL.md','notes/IDEAS.md','data/research-map.json','README.md','notes/NEAR_CLASS_RECOVERY_GATE_20261025.md','scripts/near_class_recovery_gate_20261025.py','scripts/anomaly_scan_20261025.py','scripts/near_class_recovery_gate_20261025.cpp','results/near_class_recovery_gate_20261025/FREEZE_en.json','results/near_class_recovery_gate_20261025/FREEZE_fi.json','results/near_class_recovery_gate_20261025/LANGUAGE_en.json','results/near_class_recovery_gate_20261025/LANGUAGE_fi.json','results/near_class_recovery_gate_20261025/generated/development/lm_en.f32','results/near_class_recovery_gate_20261025/generated/development/lm_fi.f32','results/near_class_replication_20261025/generated/CORPUS_en.json','results/near_class_replication_20261025/generated/CORPUS_fi.json','scripts/check_artifact_budget.py','scripts/build_research_map.py','tests/test_research_map.cjs']
    mutable=['AGENTS.md','notes/IDEAS.md','README.md','data/research-map.json','research-map.html']
    put(OUT/'SCOPE.json',dict(start_utc=START,budget_awake_seconds=BUDGET,first_clock=clock('Scope checkpoint'),tier=1,authorization='Current owner/orchestrator prompt; synthetic full/partial/false crib constraints; conditional attack DESIGN only; documentation/checks/commit/push.',owned=['scripts/near_class_crib_feasibility_20261025.py','scripts/near_class_crib_solver_20261025.py','results/near_class_crib_feasibility_20261025/','notes/NEAR_CLASS_CRIB_FEASIBILITY_20261025.md']+mutable,input_allowlist=allow,prohibited='No Eye input opening/hashing/fitting, private fixture, historical answers, game/save/login/contact/external post, other-process intervention, power/event logs, settings/global install, write outside repository.',subagents=0,baseline=subprocess.check_output(['git','rev-parse','HEAD'],text=True,cwd=ROOT).strip(),historical_pins=[pin(ROOT/p) for p in allow if p not in mutable]))
    for p in mutable:(GEN/'source_versions'/Path(p).name).write_bytes((ROOT/p).read_bytes())
    print('Scope checkpoint complete',flush=True)

def load_functions():
    borrowed('scripts/anomaly_scan_20261025.py',['lcp','natural_tree','source_packet'])
    borrowed('scripts/near_class_recovery_gate_20261025.py',['legal','key','physical','source','pairs'])

def corpus(lang):
    c=read(ROOT/f'results/near_class_replication_20261025/generated/CORPUS_{lang}.json')
    return c

def generate():
    clock('Stage 1 fresh synthetic full-size generation')
    load_functions();meta=[]
    for lang in ['en','fi']:
        c=corpus(lang);a=len(c['alphabet']);rng=random.Random(SEED+(lang=='fi')*100000)
        for i in range(4):
            ident=f'{lang}_{i+1:02}';pt=source(c,rng);k=key(rng,a);ct=physical(k,pt)
            assert pairs(pt)==PREFIX and pairs(ct)==PREFIX
            truth=dict(plaintext=pt,key=k,alphabet=c['alphabet'])
            full=dict(n=83,a=a,ciphertext=ct,known=pt)
            partial=dict(n=83,a=a,ciphertext=ct,known=[p[:l] for p,l in zip(pt,CRIBS)])
            put(GEN/'evaluator'/f'{ident}.json',truth)
            put(GEN/'solver'/f'{ident}_full.json',full);put(GEN/'solver'/f'{ident}_opening.json',partial)
            meta.append(dict(id=ident,language=lang,truth=pin(GEN/'evaluator'/f'{ident}.json'),full=pin(GEN/'solver'/f'{ident}_full.json'),opening=pin(GEN/'solver'/f'{ident}_opening.json')))
    put(OUT/'INPUTS.json',dict(seed=SEED,cases=meta,framing='N83; D=id absorbed gauge; c0 excluded; 9 body lengths total1027; all/char/.12 source law; common S outside read bank; half-active fixed legal one swaps.',crib_lengths=CRIBS,known_total=sum(CRIBS),source_pins=[pin(ROOT/f'results/near_class_replication_20261025/generated/CORPUS_{lang}.json') for lang in ['en','fi']],fresh_keys=True,gate_credit=0,source_independence='Reuses public development corpora, with fresh keys/edits/seeds. Feasibility diagnosis, not new-source recovery gate. Solver never receives corpus or uncribbed answers.'))
    print(json.dumps(clock('Stage 1 inputs checkpoint')),flush=True)

def run_one(ident,kind,seconds=60,mode='uf',oracle=None,tag=None):
    checkpoint=clock('Before solver '+ident+' '+kind)
    if checkpoint['remaining_seconds']<seconds+120:raise TimeoutError('Insufficient global budget for child plus closeout reserve')
    stem=tag or ident+'_'+kind+'_'+mode;dest=GEN/'solver'/f'{stem}.out.json';packet=GEN/'solver'/f'{ident}_{kind}.json'
    cmd=[sys.executable,str(ROOT/'scripts/near_class_crib_solver_20261025.py'),str(packet),str(dest),'--seconds',str(seconds),'--mode',mode,'--seed',str(SEED%1000000)]
    if mode in ['actions','incremental']:
        cmd=[sys.executable,str(ROOT/'scripts/near_class_crib_actions_20261025.py'),str(packet),str(dest),'--seconds',str(seconds),'--seed',str(SEED%1000000)]
        if mode=='actions':cmd+=['--batch']
    if oracle:cmd+=['--oracle',str(oracle)]
    source_pin=pin(Path(cmd[1]));version=GEN/'source_versions'/('solver_'+source_pin['sha256']+'.py')
    if not version.exists():version.write_bytes(Path(cmd[1]).read_bytes())
    begin=time.perf_counter();active_begin=awake();p=subprocess.Popen(cmd,cwd=GEN/'solver',stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True)
    while p.poll() is None:
        time.sleep(1)
        if awake()-active_begin>seconds+90:
            # This is this controller's own child; no unrelated process touched.
            p.terminate();p.wait();break
    stdout,stderr=p.communicate();(GEN/'development'/f'{stem}.log').write_text(stdout+stderr,encoding='utf8')
    if not dest.exists():put(dest,dict(status='ERROR',returncode=p.returncode,elapsed_seconds=time.perf_counter()-begin,stderr=stderr[-2000:]))
    v=read(dest);seal=dict(id=ident,kind=kind,tag=stem,output=pin(dest),packet=pin(packet),command=cmd,solver=source_pin,status=v['status'],created_utc=stamp(),controller_elapsed=time.perf_counter()-begin,controller_awake_seconds=awake()-active_begin)
    put(OUT/f'SEAL_{stem}.json',seal);clock('Checkpoint sealed '+stem)
    print(json.dumps({k:v for k,v in v.items() if k not in ['key','statistics']}),flush=True)
    return v

def decode(k,ct):
    # Independent physical deck, no solver expressions.
    result=[];stops=[]
    for c in ct:
        deck=list(range(len(k['S'])));out=[]
        for v in c:
            choices=[b for b,r in enumerate(k['read']) if deck[r]==v]
            if not choices:break
            b=choices[0];out.append(b);x,y=k['transpositions'][b];old=deck
            deck=[old[k['S'][y if q==x else x if q==y else q]] for q in range(len(deck))]
        result.append(out);stops.append(len(out))
    return result,stops

def controls():
    clock('Stage 1 exact encoding controls');load_functions();rows=[]
    rng=random.Random(SEED+17)
    for i in range(4):
        n,a=(6,3) if i<2 else (83,27 if i==2 else 30)
        k=key(rng,a,n);pt=[[rng.randrange(a) for _ in range(32)] for j in range(3)]
        ct=physical(k,pt,n);ident=f'control{i}';q=[0]*n
        for j,v in enumerate(k['S']):q[v]=j
        packet=dict(n=n,a=a,ciphertext=ct,known=pt)
        put(GEN/'solver'/f'{ident}_full.json',packet)
        put(GEN/'solver'/f'{ident}_oracle.json',dict(Q=q,read=k['read'],transpositions=k['transpositions']))
        for mode in ['uf','array']:
            v=run_one(ident,'full',20,mode,GEN/'solver'/f'{ident}_oracle.json')
            assert v['status']=='SAT',v
            assert legal(v['key'],n) and physical(v['key'],pt,n)==ct
            rows.append(dict(id=ident,mode=mode,status='PASS',seconds=v['awake_seconds'],characters=sum(map(len,pt))))
    put(OUT/'CONTROLS.json',dict(rows=rows,status='PASS',scope='All key values supplied: encoding/replay correctness only, zero recovery credit.',characters=sum(r['characters'] for r in rows)))
    print(json.dumps(clock('Stage 1 controls checkpoint')),flush=True)

def batch():
    clock('Stage 1 eight-case exact known-plaintext benchmark')
    put(OUT/'BENCHMARK_PROTOCOL.json',dict(created_utc=stamp(),solver=pin(ROOT/'scripts/near_class_crib_solver_20261025.py'),model='Exact QF_UFBV position recurrence; D=id slot gauge; legal common shuffle/read bank and identity or one transposition per letter; no objective or repairs.',known_plaintext=dict(cases=8,seconds_per_case=240,selection='First SAT model, no key hint, same eight newly generated inputs, both languages4each'),partial_plaintext=dict(cases=8,seconds_per_case=120,crib_lengths=CRIBS),status_rule='SAT requires independent legal-key physical re-encryption; timeout is UNKNOWN, never contradiction or family exclusion.',gate_credit=0,eye_access='Forbidden even if these diagnostics succeed. Full/partial supplied information differs from a blind gate.'))
    rows=[]
    for kind,seconds in [('full',240),('opening',120)]:
        clock('Before stage '+kind)
        for item in read(OUT/'INPUTS.json')['cases']:
            ident=item['id'];stem=ident+'_'+kind+'_benchmark'
            run_one(ident,kind,seconds,'uf',tag=stem);rows.append(evaluate(stem))
            put(OUT/f'CHECKPOINT_{stem}.json',dict(completed=len(rows),rows=[{k:r[k] for k in ['tag','status','awake_seconds'] if k in r} for r in rows],clock=clock('Benchmark case checkpoint')))
        put(OUT/f'BENCHMARK_{kind.upper()}.json',dict(rows=[r for r in rows if r['kind']==kind],completed_utc=stamp()))

def diagnostics():
    clock('Stage 1 bottleneck diagnostic with declared extra key oracles')
    rows=[]
    for ident in ['en_01','fi_01']:
        truth=read(GEN/'evaluator'/f'{ident}.json');k=truth['key'];q=[0]*83
        for i,v in enumerate(k['S']):q[v]=i
        for label,oracle in [('Q',dict(Q=q)),('readT',dict(read=k['read'],transpositions=k['transpositions']))]:
            p=GEN/'solver'/f'{ident}_oracle_{label}.json';put(p,oracle)
            stem=ident+'_oracle_'+label
            run_one(ident,'full',90,'uf',oracle=p,tag=stem);rows.append(evaluate(stem))
    put(OUT/'ORACLE_DIAGNOSTICS.json',dict(rows=rows,gate_credit=0,scope='Known key components explicitly supplied; separate bottleneck probes, never unsupervised recovery.'))

def latentbatch():
    clock('Stage2 full-ciphertext partial-plaintext exact constraints')
    put(OUT/'LATENT_PROTOCOL.json',dict(created_utc=stamp(),solver=pin(ROOT/'scripts/near_class_crib_solver_20261025.py'),cases=8,seconds_per_case=120,known_lengths=CRIBS,latent_characters=1027-sum(CRIBS),input='Same new partial packets; every remaining character is an alphabet-bounded shared R/X/Y action variable, constrained by every ciphertext output. Prefix-only benchmark is separately labelled.',success='SAT key must legally decode and re-encrypt the complete ciphertext; exact planted plaintext evaluated only after sealing.',gate_credit=0))
    rows=[]
    for item in read(OUT/'INPUTS.json')['cases']:
        ident=item['id'];stem=ident+'_opening_latent';run_one(ident,'opening',120,'latent',tag=stem);rows.append(evaluate(stem))
        if rows[-1]['status']=='SAT':assert rows[-1]['complete']
    put(OUT/'LATENT_BENCHMARK.json',dict(rows=rows,clock=clock('Stage2 latent benchmark checkpoint')))

def evaluate(stem):
    clock('Independent fresh-answer replay '+stem);load_functions()
    seal=read(OUT/f'SEAL_{stem}.json');dest=ROOT/seal['output']['path'];assert pin(dest)==seal['output']
    v=read(dest);packet=read(ROOT/seal['packet']['path']);row={k:v for k,v in v.items() if k not in ['key','statistics']};row.update(id=seal['id'],kind=seal['kind'],tag=stem,seal=pin(OUT/f'SEAL_{stem}.json'))
    if v['status']=='SAT':
        k=v['key'];assert legal(k,packet['n']);pt,stops=decode(k,packet['ciphertext'])
        assert all(p[:len(known)]==known for p,known in zip(pt,packet['known']))
        assert physical(k,packet['known'],packet['n'])==[c[:len(p)] for c,p in zip(packet['ciphertext'],packet['known'])]
        truth=read(GEN/'evaluator'/f'{seal["id"]}.json')
        row.update(valid_crib_reencryption=True,decoded_lengths=stops,complete=all(len(p)==len(c) for p,c in zip(pt,packet['ciphertext'])),exact_plaintext=pt==truth['plaintext'],correct_characters=sum(x==y for p,q in zip(pt,truth['plaintext']) for x,y in zip(p,q)),key_equal=k==truth['key'])
        put(GEN/'development'/f'{stem}.decoded.json',dict(plaintext=pt,key=k))
    put(OUT/f'EVAL_{stem}.json',row);return row

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('stage');p.add_argument('--id',default='en_01');p.add_argument('--kind',default='full');p.add_argument('--seconds',type=float,default=60);p.add_argument('--mode',default='uf');p.add_argument('--stem');args=p.parse_args()
    if args.stage in ['setup','generate','controls','batch','diagnostics','latentbatch']:globals()[args.stage]()
    elif args.stage=='run':run_one(args.id,args.kind,args.seconds,args.mode)
    elif args.stage=='evaluate':print(json.dumps(evaluate(args.stem)),flush=True)
    else:raise ValueError(args.stage)
