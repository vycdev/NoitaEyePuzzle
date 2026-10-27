"""Bounded cycle-view research. Exact named inputs only; new synthetic answers only."""
import argparse
import ast
from collections import Counter, defaultdict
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
OUT=ROOT/'results/near_class_cycle_view_20261026'
GEN=OUT/'generated'
START='2026-10-26T21:02:34+00:00'
SEED=20261026210234
LIMIT=14400
LENGTHS=[98,102,117,101,136,123,118,119,113]
CRIBS=[24,24,24,5,9,5,20,20,20]
PREFIX=[24,24,2,2,2,2,2,2,24,2,2,2,2,2,2,2,2,2,2,2,2,5,5,5,5,5,5,9,9,9,5,5,5,20,20,20]
NAMES=['east1','west1','east2','west2','east3','west3','east4','west4','east5']
sys.dont_write_bytecode=True
for sub in ['tmp','pip-cache','screen','solver','evaluator','versions']:(GEN/sub).mkdir(parents=True,exist_ok=True)
os.environ.update(TEMP=str(GEN/'tmp'),TMP=str(GEN/'tmp'),PIP_CACHE_DIR=str(GEN/'pip-cache'),PYTHONDONTWRITEBYTECODE='1')

def stamp():return datetime.now(timezone.utc).isoformat()
def read(p):return json.loads(Path(p).read_bytes())
def put(p,v):
    p=Path(p);p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('x',encoding='utf8',newline='\n') as f:json.dump(v,f,separators=(',',':'),ensure_ascii=False);f.write('\n')
def pin(p):
    p=Path(p);b=p.read_bytes();return dict(path=p.relative_to(ROOT).as_posix(),bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def awake():
    a=ctypes.c_ulonglong();assert ctypes.windll.kernel32.QueryUnbiasedInterruptTime(ctypes.byref(a));return a.value/1e7
def clock(stage):
    p=OUT/'CLOCK.jsonl';now=time.time();a=awake()
    if not p.exists():p.write_text(json.dumps(dict(stage='Conservative initial clock',utc=stamp(),epoch=now,awake=a,initial=max(0,now-datetime.fromisoformat(START).timestamp())))+'\n')
    first=json.loads(p.read_text().splitlines()[0]);active=first['initial']+a-first['awake']
    row=dict(stage=stage,utc=stamp(),epoch=now,awake=a,active_seconds=active,remaining_seconds=LIMIT-active,sleep_gap_seconds=max(0,now-first['epoch']-a+first['awake']))
    with p.open('a') as f:f.write(json.dumps(row)+'\n')
    if active>=LIMIT:raise TimeoutError('4h measured awake cap')
    return row
def borrow(path,names):
    tree=ast.parse((ROOT/path).read_text(encoding='utf8'));nodes=[n for n in tree.body if isinstance(n,(ast.FunctionDef,ast.ClassDef)) and n.name in names]
    assert {n.name for n in nodes}==set(names)
    exec(compile(ast.Module(body=nodes,type_ignores=[]),path,'exec'),globals())
def functions():
    borrow('scripts/anomaly_scan_20261025.py',['lcp','natural_tree','source_packet'])
    borrow('scripts/near_class_recovery_gate_20261025.py',['legal','key','physical','source','pairs','null'])
def corpus(lang):return read(ROOT/f'results/near_class_replication_20261025/generated/CORPUS_{lang}.json')
def setup():
    clock('Scope start')
    names=['scripts/anomaly_scan_20261025.py','scripts/near_class_recovery_gate_20261025.py','scripts/near_class_hybrid_20261025.cjs','scripts/near_class_forward_solver_20261026.cpp','scripts/lag4_isomorph_precision.py','notes/NEAR_CLASS_HYBRID_20261025.md','notes/NEAR_CLASS_FORWARD_SOLVER_20261026.md','results/near_class_replication_20261025/generated/CORPUS_en.json','results/near_class_replication_20261025/generated/CORPUS_fi.json']
    put(OUT/'SCOPE.json',dict(start=START,cap_seconds=LIMIT,part_a_cap=5400,baseline=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),historical_pins=[pin(ROOT/p) for p in names],input_allowlist=names+['AGENTS.md','notes/IDEAS.md','README.md','data/research-map.json','data/derived/messages.json (Part A once after frozen power)'],owned=['scripts/near_class_cycle_*_20261026.*','results/near_class_cycle_view_20261026/','notes/NEAR_CLASS_CYCLE_VIEW_20261026.md','notes/IDEAS.md','README.md','AGENTS.md','research-map.html'],prior_exposure='All nine already exposed; lengths, opening tree, no doubles, flatness and earlier lag/isomorph results known. Reused-data screen, no heldout claim.',restrictions='All writes/temp/cache repository-local; no private fixture or historical answers; no game/saves/login/download/install/contact/external research posts/other-process intervention/settings/power or event logs. Requested git push only.',subagents=0,gate_credit=0,clock=clock('Scope checkpoint')))
    put(OUT/'PART_A_PROTOCOL.json',dict(seed=SEED,statistic='For L=2..83, count same-label pairs at |time difference| L and 2L, within+cross, each unordered event pair once; both endpoints at t>=CRIBS[body]. Max pooled-studentized excess over 82 candidates. Pooled mean/SD use observed and B nulls symmetrically; each null gets its own max under same normalization. Upper add-one rank handles ties.',cut=CRIBS,frozen_prefix=[x+1 for x in CRIBS],geometry=LENGTHS,framing='c0 omitted, output before update, all bodies reset identity gauge; 0-based time from c1. Counts omit all shared opening positions; keep first fork chars fixed.',null='Independent exact-uniform Euler suffix trails, starting at t=CRIBS; preserve full prefix through that site, suffix endpoints, per-body directed bigram multiset and thus exact frequencies/no doubles/opening tree. Wilson last-exit tree + shuffled exits; edge multiplicity forgotten.',alpha=.01,power_cases_per_cell=32,power_cells=['generic_en','generic_fi','cycle83_en','cycle83_fi'],power_nulls=255,null_controls=32,eye_nulls=8191,top_truth='Top L exactly in set of S-cycle lengths intersecting read sites; exact 83 for single83. Multiples/divisors separately descriptive.',source='Frozen all-template character/.12 source; exact allowlisted public development books, fresh draws not new-book validation.',key_prior='Historical legal k=1 .5 activity prior. Single83: repeatedly draw uniform Hamiltonian cycle conditional on S(read) disjoint read, then historical legal swaps.',selection='No parameter changes after synthetic power or Eye result; Eye computed once even if power is low.',clock=clock('Part A protocol frozen')))
def build(kind):
    clock('Before compile '+kind);src=ROOT/f'scripts/near_class_cycle_{kind}_20261026.cpp';dest=GEN/('screen' if kind=='screen' else 'solver')/(kind+'.exe')
    cmd=['clang++','-O3','-std=c++17','-Wall','-Wextra',str(src),'-Wl,/stack:33554432','-o',str(dest)]
    v=subprocess.run(cmd,capture_output=True,text=True,cwd=GEN/'tmp');dest.with_suffix('.build.log').write_text(v.stdout+v.stderr);assert v.returncode==0,v.stderr
    put(OUT/f'BUILD_{kind}.json',dict(command=cmd,source=pin(src),binary=pin(dest),clock=clock('Build '+kind+' checkpoint')))
def screen_packet(path,ct,n=83,cut=CRIBS):
    with Path(path).open('x') as f:
        f.write(f'{n} {len(ct)}\n')
        for x,k in zip(ct,cut):f.write(f'{len(x)} {k+1}\n'+' '.join(map(str,x))+'\n')
def spectrum(ct,cut=CRIBS):
    w=[0]*167;c=[0]*167;events=defaultdict(list)
    for m,x in enumerate(ct):
        for t in range(cut[m],len(x)):events[x[t]].append((m,t))
    for ev in events.values():
        for (m,t),(j,u) in itertools.combinations(ev,2):
            d=abs(t-u)
            if 0<d<167:(w if m==j else c)[d]+=1
    return w,c
def run_screen(stem,ct,B,seed,n=83,cut=CRIBS):
    ip=GEN/'screen'/f'{stem}.txt';op=GEN/'screen'/f'{stem}.json';screen_packet(ip,ct,n,cut)
    r=subprocess.run([str(GEN/'screen/screen.exe'),str(ip),str(op),str(B),str(seed)],capture_output=True,text=True,cwd=GEN/'screen');assert r.returncode==0,r.stderr
    v=read(op);w,c=spectrum(ct,cut);assert v['within']==w and v['cross']==c
    return v
def cycle_lengths(s):
    lengths={};seen=set()
    for i in range(len(s)):
        if i in seen:continue
        cy=[];j=i
        while j not in seen:seen.add(j);cy.append(j);j=s[j]
        for j in cy:lengths[j]=len(cy)
    return lengths
def single83(rng,a):
    # Uniform Hamiltonian cycle conditional on no read-to-read edges.
    # Direct rejection is vanishingly unlikely at A=30; uniformly permute
    # outsiders, read labels, and choose distinct gaps: exact conditional law.
    r=rng.sample(range(83),a);out=[x for x in range(83) if x not in r];rng.shuffle(out);rr=r[:];rng.shuffle(rr);gaps=rng.sample(range(len(out)),a);insert=dict(zip(gaps,rr));cy=[]
    for i,x in enumerate(out):cy.append(x);cy.extend([insert[i]] if i in insert else [])
    s=[0]*83
    for x,y in zip(cy,cy[1:]+cy[:1]):s[x]=y
    k=dict(S=s,read=r,transpositions=[[-1,-1] for _ in r])
    for b in range(a):
        if rng.random()<.5:
            while True:
                k['transpositions'][b]=sorted(rng.sample(range(83),2))
                if legal(k):break
    assert legal(k) and set(cycle_lengths(s).values())=={83};return k
def controls_a():
    functions();clock('Part A controls start');borrow('scripts/lag4_isomorph_precision.py',['exact_trails']);tiny=[]
    for j,seq in enumerate([[0,1,0,2,0,1,2,1],[0,1,0,2,1,2,0],[0,1,2,0,2,1,0],[0,1,2,3]]):
        possible=exact_trails(seq);v=run_screen(f'tiny_euler_{j}',[seq],12000,SEED+500+j,4,[0]);hist={tuple(x):k for x,k in v['tiny_hist']};assert set(hist)==possible
        tv=sum(abs(hist[x]/12000-1/len(possible)) for x in possible)/2;assert tv<.06
        tiny.append(dict(trails=len(possible),draws=12000,total_variation=tv))
    rng=random.Random(SEED+3);rows=[];equations=0
    for i in range(16):
        lang=['en','fi'][i%2];c=corpus(lang);pt=source(c,rng);k=key(rng,len(c['alphabet']));ct=physical(k,pt);s=k['S'];q=[0]*83
        for x,y in enumerate(s):q[y]=x
        ls=cycle_lengths(q);position=[];dist=[];since_reset=0;clean_pairs=0;sameletter=0;active_steps=0;survival={20:[0,0],50:[0,0]}
        for m,p in enumerate(pt):
            pos=list(range(83));d=[[] for _ in pos];snap=[];dirty=[]
            for t,b in enumerate(p):
                assert pos[ct[m][t]]==k['read'][b];snap.append(pos[:]);dirty.append([len(x) for x in d]);u,v=k['transpositions'][b];new=[q[x] for x in pos]
                if u>=0:
                    active_steps+=1
                    for card,x in enumerate(new):
                        if x in [u,v]:d[card].append(t);new[card]=v if x==u else u
                pos=new
            for t in range(len(p)):
                card=ct[m][t]
                if not any(z<t for z in d[card]):
                    z=card
                    for _ in range(t):z=q[z]
                    assert z==k['read'][p[t]];since_reset+=1
                for u in range(t):
                    if ct[m][u]!=card or any(u<=z<t for z in d[card]):continue
                    z=k['read'][p[u]]
                    for _ in range(t-u):z=q[z]
                    assert z==k['read'][p[t]];equations+=1;clean_pairs+=1
                    if p[u]==p[t]:assert (t-u)%ls[k['read'][p[t]]]==0;sameletter+=1
            for span in survival:
                for t in range(len(p)-span):
                    for card in range(83):survival[span][1]+=1;survival[span][0]+=not any(t<=z<t+span for z in d[card])
            position.append(snap);dist.append(d)
        cross=0
        for m,j in itertools.combinations(range(9),2):
            for t,card in enumerate(ct[m]):
                if any(z<t for z in dist[m][card]):continue
                for u,card2 in enumerate(ct[j]):
                    if card2!=card or any(z<u for z in dist[j][card]):continue
                    x=k['read'][pt[m][t]]
                    for _ in range(abs(u-t)):x=(q if u>=t else s)[x]
                    assert x==k['read'][pt[j][u]];cross+=1;equations+=1
        rows.append(dict(language=lang,clean_within_pairs=clean_pairs,clean_sameletter_pairs=sameletter,clean_cross_pairs=cross,reads_clean_since_reset=since_reset,per_card_step_disturbance=2*active_steps/(83*sum(LENGTHS)),survival={str(span):v[0]/v[1] for span,v in survival.items()}))
    put(OUT/'CONTROLS_A.json',dict(status='PASS',tiny_euler=tiny,full_size_cases=16,characters=16*sum(LENGTHS),cycle_equations=equations,rows=rows,derivation='p_next=T_b Q(p). Clean interval gives p_t2=Q^(t2-t1)(p_t1). Same reader yields cycle multiple. Cross-body comparison requires both card paths clean since reset (or their accumulated disturbances proved equivalent). Different readers have unknown coordinate offsets. Marginal hazard=2*observed active updates/(83*all updates); independence across steps is not assumed.',clock=clock('Part A controls checkpoint')))
    print('Part A controls PASS',flush=True)
def power():
    functions();clock('Part A power start');rng=random.Random(SEED+11);rows=[]
    for mode in ['generic','cycle83']:
        for lang in ['en','fi']:
            c=corpus(lang)
            for i in range(32):
                if i%4==0:
                    cp=clock(f'Power {mode}/{lang}/{i}')
                    if cp['active_seconds']>4800:raise TimeoutError('Part A closeout reserve')
                pt=source(c,rng);k=key(rng,len(c['alphabet'])) if mode=='generic' else single83(rng,len(c['alphabet']));ct=physical(k,pt)
                stem=f'power_{mode}_{lang}_{i}';put(GEN/'evaluator'/f'{stem}.json',dict(plaintext=pt,key=k))
                v=run_screen(stem,ct,255,SEED+10000+len(rows));ls=cycle_lengths(k['S']);truth=sorted({ls[p] for p in k['read']})
                row=dict(id=stem,mode=mode,language=lang,true_read_cycles=truth,top_true=v['top_lag'] in truth,detected=v['p_corrected']<=.01,**{x:v[x] for x in ['top_lag','max_z','p_corrected','awake_seconds','distinct_first','diversity_draws','interior_hamming']})
                rows.append(row);print(json.dumps(row),flush=True)
                put(OUT/'power_rows'/f'{stem}.json',row)
    put(OUT/'POWER.json',dict(rows=rows,clock=clock('Part A power checkpoint')))
def null_controls():
    functions();clock('Part A null controls start');rng=random.Random(SEED+12);rows=[]
    for i in range(32):
        ct=null(rng);v=run_screen(f'null_{i}',ct,255,SEED+20000+i)
        rows.append(dict(id=i,detected=v['p_corrected']<=.01,**{x:v[x] for x in ['top_lag','p_corrected','max_z','awake_seconds','interior_hamming']}))
    put(OUT/'NULL_CONTROLS.json',dict(rows=rows,clock=clock('Part A null controls checkpoint')))
def eye():
    clock('Before sole Part A Eye access');assert read(OUT/'CONTROLS_A.json')['status']=='PASS';read(OUT/'POWER.json');read(OUT/'NULL_CONTROLS.json')
    p=ROOT/'data/derived/messages.json';raw=p.read_bytes();assert hashlib.sha256(raw).hexdigest()=='b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08'
    obj=json.loads(raw)['messages'];ct=[obj[n]['values'][1:] for n in NAMES];assert list(map(len,ct))==LENGTHS
    v=run_screen('eye',ct,8191,SEED+30000);tops=sorted(range(2,84),key=lambda L:(-v['z'][L-2],L))[:8];carriers=[]
    for L in tops[:3]:
        ev=defaultdict(list)
        for m,x in enumerate(ct):
            for t in range(CRIBS[m],len(x)):ev[x[t]].append((m,t))
        rows=[]
        for label,events in ev.items():
            pp=[dict(a=NAMES[m],a_c1=t+1,b=NAMES[j],b_c1=u+1,lag=abs(t-u)) for (m,t),(j,u) in itertools.combinations(events,2) if abs(t-u) in [L,2*L]]
            if pp:rows.append(dict(label=label,pairs=pp,count=len(pp)))
        carriers.append(dict(L=L,labels=sorted(rows,key=lambda x:(-x['count'],x['label']))))
    put(OUT/'EYE_SCREEN.json',dict(input=dict(path='data/derived/messages.json',bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest()),**v,top_lags=tops,carriers=carriers,interpretation='Ciphertext-only reused-data diagnostic; a significant null rejection is not a near-class identification, a plaintext, a fitted key or gate credit.',clock=clock('Part A Eye result checkpoint')))
    print(json.dumps({x:v[x] for x in ['top_lag','p_corrected','max_z','awake_seconds']}),flush=True)

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('stage');ap.add_argument('arg',nargs='?');a=ap.parse_args()
    if a.stage=='build':build(a.arg)
    else:globals()[a.stage]()
