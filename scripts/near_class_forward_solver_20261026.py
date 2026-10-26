"""Synthetic-only forward-solver experiment; no discovery of research inputs."""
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
OUT = ROOT/'results/near_class_forward_solver_20261026'
GEN = OUT/'generated'
START = '2026-10-26T19:29:00+00:00'
LIMIT = 14400
SEED = 20261026192900
LENGTHS = [98,102,117,101,136,123,118,119,113]
PREFIX = [24,24,2,2,2,2,2,2,24,2,2,2,2,2,2,2,2,2,2,2,2,5,5,5,5,5,5,9,9,9,5,5,5,20,20,20]
CRIBS = [24,24,24,5,9,5,20,20,20]
sys.dont_write_bytecode = True
for sub in ['tmp','pip-cache','solver','evaluator','diagnosis','versions']:
    (GEN/sub).mkdir(parents=True,exist_ok=True)
os.environ.update(TEMP=str(GEN/'tmp'),TMP=str(GEN/'tmp'),PIP_CACHE_DIR=str(GEN/'pip-cache'),PYTHONDONTWRITEBYTECODE='1')

def stamp(): return datetime.now(timezone.utc).isoformat()
def read(p): return json.loads(Path(p).read_bytes())
def put(p,v):
    p=Path(p);p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('x',encoding='utf8',newline='\n') as f:
        json.dump(v,f,separators=(',',':'),ensure_ascii=False);f.write('\n')
def pin(p):
    p=Path(p);b=p.read_bytes()
    return dict(path=p.relative_to(ROOT).as_posix(),bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def awake():
    t=ctypes.c_ulonglong()
    assert ctypes.windll.kernel32.QueryUnbiasedInterruptTime(ctypes.byref(t))
    return t.value/1e7
def clock(stage):
    path=OUT/'CLOCK.jsonl';now=time.time();a=awake()
    if not path.exists():
        initial=max(0,now-datetime.fromisoformat(START).timestamp())
        first=dict(stage='Initial conservative clock',utc=stamp(),epoch=now,awake=a,initial_active_seconds=initial)
        path.write_text(json.dumps(first)+'\n',encoding='utf8')
    first=json.loads(path.read_text().splitlines()[0])
    active=first['initial_active_seconds']+a-first['awake']
    v=dict(stage=stage,utc=stamp(),epoch=now,awake=a,active_seconds=active,remaining_seconds=LIMIT-active,sleep_gap_seconds=max(0,now-first['epoch']-a+first['awake']))
    with path.open('a') as f:f.write(json.dumps(v)+'\n')
    if active>=LIMIT:raise TimeoutError('four-hour measured-awake cap')
    return v
def borrowed(path,names):
    tree=ast.parse((ROOT/path).read_text(encoding='utf8'))
    body=[x for x in tree.body if isinstance(x,ast.FunctionDef) and x.name in names]
    assert {x.name for x in body}==set(names)
    exec(compile(ast.Module(body=body,type_ignores=[]),path,'exec'),globals())
def functions():
    borrowed('scripts/anomaly_scan_20261025.py',['lcp','natural_tree','source_packet'])
    borrowed('scripts/near_class_recovery_gate_20261025.py',['legal','key','physical','source','pairs'])
    borrowed('scripts/near_class_propagator_20261026.py',['packet','oracle','decode'])
def corpus(lang):return read(ROOT/f'results/near_class_replication_20261025/generated/CORPUS_{lang}.json')
def setup():
    historical=['scripts/near_class_composed_solver_20261026.cpp','scripts/near_class_composed_solver_20261026.py','scripts/near_class_propagator_20261026.cpp','scripts/near_class_propagator_20261026.py','scripts/near_class_recovery_gate_20261025.py','scripts/anomaly_scan_20261025.py','notes/NEAR_CLASS_COMPOSED_SOLVER_20261026.md','notes/NEAR_CLASS_PROPAGATOR_20261026.md','results/near_class_replication_20261025/generated/CORPUS_en.json','results/near_class_replication_20261025/generated/CORPUS_fi.json']
    put(OUT/'SCOPE.json',dict(start=START,cap=LIMIT,clock=clock('Scope checkpoint'),historical_pins=[pin(ROOT/p) for p in historical],source_policy='Only exact allowlisted public corpora, historical implementation/report files, and newly generated synthetic cases. No historical evaluator answers or Eye reads/hashes.',subagents=0,gate_credit=0,restrictions='All writes/temp/cache repository-local; no downloads/install/game/saves/login/contact/external research posts/other-process intervention/settings/power or event logs. Requested git commit/push only.'))
def build_one(src,dest):
    clock('Before compile '+dest.name);assert not dest.exists()
    cmd=['clang++','-O3','-std=c++17','-Wall','-Wextra',str(src),'-Wl,/stack:33554432','-o',str(dest)]
    v=subprocess.run(cmd,capture_output=True,text=True,cwd=GEN/'tmp')
    (dest.with_suffix('.build.log')).write_text(v.stdout+v.stderr)
    assert v.returncode==0,v.stderr
    return dict(command=cmd,source=pin(src),binary=pin(dest),clock=clock('Compiled '+dest.name))
def run(binary,stem,packet_path,seconds,hint=None,extra=None):
    before=clock('Before '+stem)
    if before['remaining_seconds']<seconds+600:raise TimeoutError('closeout reserve')
    out=GEN/'solver'/f'{stem}.out.json';assert not out.exists()
    cmd=[str(binary),str(packet_path),str(out),str(seconds)]
    if hint:cmd.append(str(hint))
    if extra:cmd.extend(extra)
    begin=awake()
    with (GEN/'solver'/f'{stem}.log').open('x') as log:
        child=subprocess.Popen(cmd,cwd=GEN/'solver',stdout=log,stderr=subprocess.STDOUT)
        while child.poll() is None:
            time.sleep(.2)
            if awake()-begin>seconds+60:
                child.terminate();child.wait();raise TimeoutError('own-child awake watchdog')
    assert child.returncode==0,(stem,child.returncode)
    v=read(out)
    put(OUT/'seals'/f'{stem}.json',dict(input=pin(packet_path),output=pin(out),hint=pin(hint) if hint else None,binary=pin(binary),budget=seconds,clock=clock('Sealed '+stem)))
    print(json.dumps(dict(case=stem,**{k:x for k,x in v.items() if k not in ['key','plaintext','trace']})),flush=True)
    return v
def diagnosis():
    functions();clock('Diagnosis start');rng=random.Random(SEED+1);rows=[];builds=[]
    for kind in ['propagator','composed_solver']:
        src=ROOT/f'scripts/near_class_{kind}_20261026.cpp'
        # Instrument task-owned copies only; preserve historical sources.
        text=src.read_text()
        insert='''
 void diagnostic_snapshot(const char* stage){
  int ku=0,tu=0,pu=0;long long kd=0;
  for(int v:keyvars)if(d[v].count()>1){ku++;kd+=d[v].count();}
  for(int b=1;b<=a;b++)for(int v:tables[b])if(d[v].count()>1)tu++;
  for(auto x:d)if(x.count()>1)pu++;
  cerr<<"SNAP "<<stage<<" nodes="<<nodes<<" leaves="<<leaves<<" key_unknown="<<ku<<" key_domain_sum="<<kd<<" swap_rows_unknown="<<tu<<" all_unknown="<<pu<<" calls="<<calls<<" depth="<<maxdepth<<"\\n";
 }
'''
        text=text.replace(' bool search(int depth=0){',insert+' bool search(int depth=0){')
        if kind=='propagator':text=text.replace('if(!propagate())return false;','if(!propagate())return false;if(nodes==1)diagnostic_snapshot("root");')
        else:text=text.replace('if(conflicts>=restart_at)', 'if(nodes==1)diagnostic_snapshot("root");if(conflicts>=restart_at)')
        text=text.replace(' void output(string path,bool sat){',' void output(string path,bool sat){diagnostic_snapshot("end");')
        copy=GEN/'diagnosis'/f'{kind}_instrumented.cpp';copy.write_text(text)
        dest=GEN/'diagnosis'/f'{kind}.exe';builds.append(build_one(copy,dest))
    for lang in ['en','fi']:
        c=corpus(lang);pt=source(c,rng);k=key(rng,len(c['alphabet']));ct=physical(k,pt)
        ip=GEN/'diagnosis'/f'{lang}.txt';packet(ip,ct,pt,len(c['alphabet']))
        kp=GEN/'diagnosis'/f'{lang}_3.key';oracle(kp,k,3)
        # Truth is new diagnostic-only evaluator material, never historical answers.
        put(GEN/'evaluator'/f'diagnosis_{lang}.json',dict(key=k,plaintext=pt,ciphertext=ct))
        for kind in ['propagator','composed_solver']:
            v=run(GEN/'diagnosis'/f'{kind}.exe',f'diagnosis_{lang}_{kind}',ip,30,kp)
            rows.append(dict(language=lang,solver=kind,**v))
    put(OUT/'DIAGNOSIS_RUNS.json',dict(rows=rows,builds=builds,clock=clock('Diagnosis checkpoint')))

def verify(v,ct,known,n):
    if v['status']!='SAT':return False
    assert legal(v['key'],n) and physical(v['key'],v['plaintext'],n)==ct
    assert decode(v['key'],ct)==v['plaintext']
    assert all(s[:len(k)]==k for s,k in zip(v['plaintext'],known))
    return True

def development():
    functions();rows=[];clock('Forward development start')
    for lang in ['en','fi']:
        v=run(GEN/'solver/forward_dev1.exe','forward_dev1_'+lang,GEN/'diagnosis'/f'{lang}.txt',30,GEN/'diagnosis'/f'{lang}_3.key')
        truth=read(GEN/'evaluator'/f'diagnosis_{lang}.json')
        verify(v,truth['ciphertext'],truth['plaintext'],83)
        rows.append(dict(language=lang,**{k:x for k,x in v.items() if k not in ['key','plaintext']}))
    put(OUT/'DEVELOPMENT_1.json',dict(rows=rows,clock=clock('Forward development checkpoint')))

def tiny():
    functions();clock('Tiny finite audit start');rng=random.Random(SEED+2);n=4;a=2
    taus=[[-1,-1]]+[list(t) for t in itertools.combinations(range(n),2)];allkeys=[]
    for s in itertools.permutations(range(n)):
        for r in itertools.permutations(range(n),a):
            if set(s[x] for x in r)&set(r):continue
            for ts in itertools.product(taus,repeat=a):
                k=dict(S=list(s),read=list(r),transpositions=list(ts))
                if legal(k,n):allkeys.append(k)
    rows=[]
    for i in range(24):
        k=key(rng,a,n);pt=[[rng.randrange(a) for _ in range(8)] for _ in range(3)];ct=physical(k,pt,n)
        if i>=12:
            for row in ct:
                row[rng.randrange(len(row))]=rng.randrange(n)
        ip=GEN/'solver'/f'tiny_{i}.txt';packet(ip,ct,pt,a,n)
        for mask in [0,1,2,3]:
            kp=GEN/'solver'/f'tiny_{i}_{mask}.key';oracle(kp,k,mask)
            def permitted(z):return (not mask&1 or z['S']==k['S']) and (not mask&2 or z['read']==k['read'])
            expected=any(permitted(z) and physical(z,pt,n)==ct for z in allkeys)
            v=run(GEN/'solver/forward_dev1.exe',f'tiny_{i}_{mask}',ip,5,kp)
            assert v['status']==('SAT' if expected else 'UNSAT'),(i,mask,expected,v)
            verify(v,ct,pt,n)
            rows.append(dict(case=i,mask=mask,expected_sat=expected,**{k:x for k,x in v.items() if k not in ['key','plaintext']}))
    put(OUT/'TINY_FINITE.json',dict(status='PASS',allkeys=len(allkeys),rows=rows,clock=clock('Tiny finite checkpoint')))

def diagnosis_analysis():
    functions();clock('Before diagnosis analysis');rows=[]
    for lang in ['en','fi']:
        v=read(GEN/'evaluator'/f'diagnosis_{lang}.json');k=v['key'];pt=v['plaintext'];ct=v['ciphertext'];r=k['read'];s=k['S'];q=[0]*83
        for i,x in enumerate(s):q[x]=i
        pos=[list(range(83)) for _ in pt];seen=set();first=[];hits=[0]*len(r);uses=[0]*len(r)
        for t in range(max(LENGTHS)):
            for m,p in enumerate(pt):
                if t>=len(p):continue
                b=p[t];u,w=k['transpositions'][b]
                if t+1<len(p):
                    at=r[p[t+1]];required=q[pos[m][ct[m][t+1]]]
                    assert required==(w if at==u else u if at==w else at)
                    uses[b]+=1;hits[b]+=int(at!=required)
                    if b not in seen:
                        choices=[]
                        for pair in [[-1,-1]]+[list(z) for z in itertools.combinations(range(83),2)]:
                            x,y=pair
                            if (y if at==x else x if at==y else at)!=required:continue
                            z=dict(S=s,read=r,transpositions=[[-1,-1] for _ in r]);z['transpositions'][b]=pair
                            if legal(z):choices.append(pair)
                        first.append(dict(letter=b,time=t,message=m,forced=at!=required,legal_immediate_choices=len(choices),planted_active=u>=0))
                seen.add(b)
                pos[m]=[w if q[x]==u else u if q[x]==w else q[x] for x in pos[m]]
        rows.append(dict(language=lang,first_uses=first,used_letters=len(seen),unseen_letters=len(r)-len(seen),active_letters=sum(t[0]>=0 for t in k['transpositions']),active_with_no_immediate_hits=[b for b,(u,w) in enumerate(k['transpositions']) if u>=0 and hits[b]==0],immediate_hits=hits,uses=uses))
    rng=random.Random(SEED+3);counter=None
    for _ in range(1000):
        k=key(rng,2,6);k['transpositions']=[[-1,-1],[-1,-1]]
        outside=[v for v in range(6) if v not in k['read']]
        for pair in itertools.combinations(outside,2):
            z=dict(S=k['S'],read=k['read'],transpositions=[list(pair),[-1,-1]])
            if not legal(z,6):continue
            p=[[0,1,0,1,1,0,0,1]];c=physical(k,p,6);d=physical(z,p,6)
            if c[0][:2]==d[0][:2] and c!=d:
                counter=dict(identity_key=k,other_key=z,plaintext=p,identity_ciphertext=c,other_ciphertext=d,first_difference=next(i for i,(x,y) in enumerate(zip(c[0],d[0])) if x!=y));break
        if counter:break
    assert counter
    v=dict(rows=rows,counterexample=counter,diagnosis='Both historical solvers time out before any complete key leaf. Root inference leaves virtually every transposition row unresolved despite known Q/reads. Millions of abstract-domain operations precede chronological output decisions. Requiring all key entries is a separate completion defect, not the observed terminal bottleneck. Immediate equal-position observations leave identity OR swaps avoiding that position; those alternatives change later deck contents, so D is not known after deferring them. Fresh exact lazy search avoids unused-entry guesses but still explores hundreds of millions of temporal branches without a full-size solution.',clock=clock('Diagnosis complete (within 45 awake minutes)'))
    put(OUT/'DIAGNOSIS.json',v)

def build():
    row=build_one(ROOT/'scripts/near_class_forward_solver_20261026.cpp',GEN/'solver/forward.exe')
    put(OUT/'BUILD.json',row)

def final_controls():
    functions();clock('Final controls start');rng=random.Random(SEED+4);rows=[]
    # Revalidate both exact search orders against all-key enumeration.
    for item in read(OUT/'TINY_FINITE.json')['rows']:
        i=item['case'];mask=item['mask'];modes=['lazy']+(['eager'] if mask&1 else [])
        ip=GEN/'solver'/f'tiny_{i}.txt';kp=GEN/'solver'/f'tiny_{i}_{mask}.key'
        for mode in modes:
            stem=f'final_tiny_{i}_{mask}_{mode}'
            v=run(GEN/'solver/forward.exe',stem,ip,5,kp,[mode])
            assert v['status']==('SAT' if item['expected_sat'] else 'UNSAT'),(item,mode,v)
            if v['status']=='SAT':
                # Recover the explicit synthetic packet, not evaluator answers.
                it=iter(map(int,ip.read_text().split()));n=next(it);a=next(it);m=next(it);ct=[];known=[]
                for _ in range(m):
                    l=next(it);k=next(it);ct.append([next(it) for _ in range(l)]);known.append([next(it) for _ in range(k)])
                assert verify(v,ct,known,n)
            rows.append(dict(case=i,mask=mask,mode=mode,status=v['status'],awake_seconds=v['awake_seconds']))
    # Full-size supplied-key development controls and unused-entry completions.
    for lang in ['en','fi']:
        truth=read(GEN/'evaluator'/f'diagnosis_{lang}.json');ip=GEN/'diagnosis'/f'{lang}.txt';kp=GEN/'diagnosis'/f'{lang}_7.key';oracle(kp,truth['key'],7)
        for mode in ['lazy','eager']:
            v=run(GEN/'solver/forward.exe',f'final_fullkey_{lang}_{mode}',ip,5,kp,[mode]);assert verify(v,truth['ciphertext'],truth['plaintext'],83)
            rows.append(dict(case=lang,mask=7,mode=mode,status=v['status'],awake_seconds=v['awake_seconds']))
    for trial in range(8):
        n=6;a=2;k=key(rng,a,n);pt=[[0]*(1+trial%4)];ct=physical(k,pt,n)
        ip=GEN/'solver'/f'unused_{trial}.txt';packet(ip,ct,pt,a,n)
        for mask in [0,1,2,3]:
            kp=GEN/'solver'/f'unused_{trial}_{mask}.key';oracle(kp,k,mask)
            v=run(GEN/'solver/forward.exe',f'unused_{trial}_{mask}',ip,5,kp,['lazy']);assert verify(v,ct,pt,n)
            rows.append(dict(case='unused_'+str(trial),mask=mask,mode='lazy',status=v['status'],awake_seconds=v['awake_seconds'],q_completions=v['q_completions']))
    put(OUT/'FINAL_CONTROLS.json',dict(status='PASS',rows=rows,clock=clock('Final controls checkpoint')))

def freeze():
    assert read(OUT/'FINAL_CONTROLS.json')['status']=='PASS'
    put(OUT/'PROTOCOL.json',dict(seed=SEED+100,source=pin(ROOT/'scripts/near_class_forward_solver_20261026.cpp'),binary=pin(GEN/'solver/forward.exe'),controller=pin(Path(__file__)),cases=8,languages=['en']*4+['fi']*4,geometry=LENGTHS,source_law='Unchanged all-template character/.12 Poisson substitution law on the exact allowlisted EN/FI public development corpora. Fresh independent draws, not new-book validation.',rungs=[dict(id='a',mask=3,mode='eager',seconds=120),dict(id='a_lazy',mask=3,mode='lazy',seconds=30,role='paired alternative on the same fresh rung-a cases'),dict(id='b',mask=1,mode='eager',seconds=120),dict(id='c',mask=2,mode='lazy',seconds=120),dict(id='d',mask=0,mode='lazy',seconds=120)],ordering='Finish and characterize each rung before moving to the next. A reliability failure is characterized by exact finite controls plus measured exhaustive-search timeouts, not treated as UNSAT. No tuning after outputs.',success='Any legal key reproducing the complete ciphertext from the complete supplied plaintext. No planted-key identity requirement.',partial_rule='Only if rung d reliably succeeds. Current native version rejects partial packets, preventing incomplete latent-suffix completion from being misreported as UNSAT.',gate_rule='Draft only if reliable full known-plaintext recovery. No Eye access in this run regardless.',blinding='Solver receives only packet and explicit supplied components. Controller holds fresh answers and seals each output before evaluation. Exploratory supervised calibration, no gate credit.',clock=clock('Frozen before fresh ladder case generation')))

def generate():
    functions();protocol=read(OUT/'PROTOCOL.json');assert protocol['source']==pin(ROOT/'scripts/near_class_forward_solver_20261026.cpp');rng=random.Random(protocol['seed']);rows=[]
    for lang in ['en','fi']:
        c=corpus(lang)
        for i in range(4):
            ident=f'{lang}_{i+1:02}';pt=source(c,rng);k=key(rng,len(c['alphabet']));ct=physical(k,pt);assert pairs(pt)==PREFIX and pairs(ct)==PREFIX
            truth=GEN/'evaluator'/f'{ident}.json';put(truth,dict(plaintext=pt,key=k,alphabet=c['alphabet']))
            ip=GEN/'solver'/f'{ident}.txt';packet(ip,ct,pt,len(c['alphabet']));hints=[]
            for mask in [0,1,2,3,7]:
                kp=GEN/'solver'/f'{ident}_{mask}.key'
                sanitized=dict(S=k['S'] if mask&1 else list(range(83)),read=k['read'] if mask&2 else [0]*len(k['read']),transpositions=k['transpositions'] if mask&4 else [[-1,-1] for _ in k['read']])
                oracle(kp,sanitized,mask);hints.append(pin(kp))
            rows.append(dict(id=ident,language=lang,truth=pin(truth),packet=pin(ip),hints=hints))
    put(OUT/'INPUTS.json',dict(seed=protocol['seed'],cases=rows,clock=clock('Fresh generation checkpoint')))

def ladder(rung):
    functions();protocol=read(OUT/'PROTOCOL.json');assert protocol['source']==pin(ROOT/'scripts/near_class_forward_solver_20261026.cpp') and protocol['binary']==pin(GEN/'solver/forward.exe')
    spec=next(r for r in protocol['rungs'] if r['id']==rung);order=[r['id'] for r in protocol['rungs']];idx=order.index(rung)
    if idx:assert (OUT/f'LADDER_{order[idx-1]}.json').exists(),'previous rung not characterized'
    rows=[]
    for item in read(OUT/'INPUTS.json')['cases']:
        ident=item['id'];v=run(GEN/'solver/forward.exe',f'{ident}_{rung}',GEN/'solver'/f'{ident}.txt',spec['seconds'],GEN/'solver'/f'{ident}_{spec["mask"]}.key',[spec['mode']])
        # Output has already been sealed before evaluator truth is opened.
        truth=read(GEN/'evaluator'/f'{ident}.json');ct=physical(truth['key'],truth['plaintext']);valid=verify(v,ct,truth['plaintext'],len(truth['key']['S']))
        row=dict(id=ident,language=item['language'],rung=rung,mode=spec['mode'],**{k:x for k,x in v.items() if k not in ['key','plaintext']},legal_full_witness=valid,exact_plaintext=valid and v['plaintext']==truth['plaintext'])
        put(OUT/'evaluations'/f'{ident}_{rung}.json',row);rows.append(row)
    successes=sum(r['legal_full_witness'] for r in rows)
    characterization='Reliable on these eight cases.' if successes==8 else f'{successes}/8 successful full witnesses. Failed cases are finite-budget search failures, not model exclusion; exact finite controls pass, unused completion is supported, and every attempted observation remains chronological. The rung is characterized before advancing; no post-benchmark tuning.'
    put(OUT/f'LADDER_{rung}.json',dict(spec=spec,rows=rows,successes=successes,characterization=characterization,clock=clock('Rung '+rung+' checkpoint')))

def witnesses():
    functions();rows=[]
    for item in read(OUT/'INPUTS.json')['cases']:
        ident=item['id'];ip=GEN/'solver'/f'{ident}.txt';kp=GEN/'solver'/f'{ident}_7.key'
        for mode in ['lazy','eager']:
            v=run(GEN/'solver/forward.exe',f'{ident}_witness_{mode}',ip,5,kp,[mode]);truth=read(GEN/'evaluator'/f'{ident}.json');ct=physical(truth['key'],truth['plaintext']);assert verify(v,ct,truth['plaintext'],83)
            rows.append(dict(id=ident,mode=mode,awake_seconds=v['awake_seconds'],status=v['status']))
    put(OUT/'WITNESSES.json',dict(rows=rows,distinct_cases=8,characters=8216,clock=clock('Fresh witnesses checkpoint')))

def all_ladder():
    for spec in read(OUT/'PROTOCOL.json')['rungs']:ladder(spec['id'])

def a():ladder('a')
def a_lazy():ladder('a_lazy')
def b():ladder('b')
def c():ladder('c')
def d():ladder('d')

def main():
    p=argparse.ArgumentParser();p.add_argument('stage');args=p.parse_args()
    assert ctypes.windll.kernel32.SetThreadExecutionState(0x80000001)
    try:globals()[args.stage]()
    finally:ctypes.windll.kernel32.SetThreadExecutionState(0x80000000)
if __name__=='__main__':main()
