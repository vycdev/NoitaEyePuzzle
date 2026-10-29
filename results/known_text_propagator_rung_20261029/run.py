"""Step187 serial controller. All new writes stay under this task's owned paths."""
from __future__ import annotations
import argparse
import datetime as dt
import hashlib
import itertools
import json
import os
from pathlib import Path
import random
import subprocess
import time

OUT=Path(__file__).resolve().parent
ROOT=OUT.parents[1]
GEN=OUT/'generated'
START=dt.datetime.fromisoformat('2026-10-29T16:41:22+00:00')
END=START+dt.timedelta(seconds=12600)
ENV=os.environ.copy()
for v in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE'):
    ENV[v]='1'
ENV.update(TMPDIR=str(GEN/'tmp'),XDG_CACHE_HOME=str(GEN/'cache'),PYTHONDONTWRITEBYTECODE='1')
def sha(b): return hashlib.sha256(b).hexdigest()
def save(name,obj): (OUT/name).write_text(json.dumps(obj,indent=2,allow_nan=False)+'\n')
def clock(stage):
    now=dt.datetime.now(dt.timezone.utc)
    row=dict(stage=stage,utc=now.isoformat(),charged_awake_seconds=(now-START).total_seconds(),remaining_seconds=(END-now).total_seconds(),basis='UTC elapsed on owner-declared never-sleeping Mac')
    with (OUT/'CLOCK.jsonl').open('a') as f: f.write(json.dumps(row)+'\n')
    print(json.dumps(row),flush=True)
    assert now<END,'hard task deadline'
    return row['remaining_seconds']
def run(cmd,timeout):
    t=time.monotonic()
    p=subprocess.run(cmd,cwd=ROOT,env=ENV,capture_output=True,text=True,timeout=timeout)
    if p.returncode: raise RuntimeError(f'{cmd[0]} exit{p.returncode}: {p.stderr[-2000:]}')
    return dict(seconds=time.monotonic()-t,stdout=p.stdout,stderr=p.stderr)
def packet_text(p,cap,enumerate=False):
    s=f"{p['N']} {p['A']} {p['m']} {int(p['cell'].startswith('uniform'))} {cap:.6f} {int(enumerate)} 2048 {len(p['known'])}\n"
    for b in p['known']: s+=str(len(b['pt']))+'\n'+' '.join(map(str,b['pt']))+'\n'+' '.join(map(str,b['ct']))+'\n'
    return s
def physical(k,pt):
    n=len(k['S']);positions=[0]*n
    for i,c in enumerate(k['D']):positions[c]=i
    inverses=[]
    for u in k['U']:
        inv=[0]*n
        for i,q in enumerate(u):inv[q]=i
        inverses.append(inv)
    result=[]
    for a in pt:
        result.append(positions.index(k['r'][a]))
        positions=[inverses[a][x] for x in positions]
    return result
def distance(p):
    seen=set();cycles=0
    for i in range(len(p)):
        if i in seen:continue
        cycles+=1
        while i not in seen:seen.add(i);i=p[i]
    return len(p)-cycles
def legal(k,p):
    n=p['N'];ident=list(range(n));r=k['r'];s=k['S']
    assert k['D']==ident and sorted(s)==ident
    assert len(r)==p['A'] and len(set(r))==len(r) and all(0<=x<n for x in r)
    si=[0]*n
    for x,y in enumerate(s):si[y]=x
    distances=[]
    for a,u in enumerate(k['U']):
        assert sorted(u)==ident and all(u[b]!=r[a] for b in r)
        d=distance([si[y] for y in u]);assert d<=p['m'] and (p['m']-d)%2==0
        distances.append(d)
    if p['cell'].startswith('uniform'):assert distance(s)==n-1 and not set(r)&{s[x] for x in r}
    for b in p['known']:assert physical(k,b['pt'])==b['ct']
    return distances
def make_tiny(n,A,m,tag):
    rng=random.Random(187000000+tag)
    while True:
        order=[0]+rng.sample(list(range(1,n)),n-1);s=[0]*n
        for x,y in zip(order,order[1:]+order[:1]):s[x]=y
        rr=rng.sample(range(n),A)
        if not set(rr)&{s[x] for x in rr}:break
    actions=[]
    for a in range(A):
        while True:
            u=s[:]
            for _ in range(m):
                x,y=rng.sample(range(n),2);u[x],u[y]=u[y],u[x]
            if all(u[b]!=rr[a] for b in rr):break
        actions.append(u)
    k=dict(D=list(range(n)),r=rr,S=s,U=actions)
    if A==1:
        # Select a long action orbit to exercise essentially the whole path.
        # No outcome-based source selection enters any full-size cohort.
        for x in range(n):
            orbit=[];q=x
            while q not in orbit:orbit.append(q);q=actions[0][q]
            if len(orbit)>=n-1:k['r']=[x];break
        words=[[0]*(2*n+1)]
    else:
        words=[list(w) for w in itertools.product(range(A),repeat=5)]
    p=dict(N=n,A=A,m=m,cell='uniform-tiny',known=[dict(pt=w,ct=physical(k,w)) for w in words])
    legal(k,p)
    return p
def tiny():
    clock('before tiny exhaustive stage')
    rows=[]
    specs=[(5,2,1,0),(7,2,1,1),(9,1,1,2),(5,2,0,3),(5,2,2,4)]
    for n,a,m,tag in specs:
        for corrupt in (False,True):
            clock(f'before tiny N{n} A{a} m{m} corrupt{corrupt}')
            p=make_tiny(n,a,m,tag)
            if corrupt:p['known'][-1]['ct'][-1]=(p['known'][-1]['ct'][-1]+1)%n
            label=f'tiny_n{n}_a{a}_m{m}_{int(corrupt)}';inp=GEN/(label+'.txt');inp.write_text(packet_text(p,180,True))
            brute=run([str(GEN/'tiny_oracle'),str(inp),str(GEN/(label+'.brute.txt')),str(GEN/(label+'.brute.json'))],180)
            prop=run([str(GEN/'solver'),str(inp),str(GEN/(label+'.out.json')),str(GEN/(label+'.progress.json')),str(GEN/(label+'.solver.txt'))],182)
            b=json.loads((GEN/(label+'.brute.json')).read_text());o=json.loads((GEN/(label+'.out.json')).read_text())
            expected=(GEN/(label+'.brute.txt')).read_text().splitlines();actual=(GEN/(label+'.solver.txt')).read_text().splitlines()
            passed=o['status'] in ('ENUMERATED','UNSAT') and len(actual)==len(set(actual)) and set(actual)==set(expected) and len(actual)==b['consistent_keys']
            row=dict(id=label,oracle=b,propagator=o,oracle_seconds=brute['seconds'],propagator_seconds=prop['seconds'],exact_set_equality=passed,solution_set_sha256=sha('\n'.join(sorted(actual)).encode()))
            if 'key' in o:row['independent_replay_distances']=legal(o['key'],p);del o['key']
            rows.append(row);save('TINY.json',dict(pass_gate=all(x['exact_set_equality'] for x in rows),complete=len(rows)==10,cases=rows))
            clock(f'checkpoint tiny {label} pass{passed}')
            assert passed,'tiny all-key gate failed'
    clock('checkpoint tiny exhaustive stage complete')
def development():
    remaining=clock('before development authentication and freeze')
    assert json.loads((OUT/'TINY.json').read_text())['complete']
    assert json.loads((OUT/'TINY.json').read_text())['pass_gate']
    old=ROOT/'results/known_text_deck_rung_20261029'
    manifest=json.loads((old/'GENERATED_MANIFEST.json').read_text())
    packets=[];pins=[]
    for i in range(4):
        rel=f'generated/solver_worktree/pilot_{i}.packet.json';path=old/rel;b=path.read_bytes()
        pin=next(x for x in manifest['files'] if x['path']==rel)
        assert pin['sha256']==sha(b) and pin['bytes']==len(b)
        p=json.loads(b);assert p['N']==83 and p['m']==8 and len(p['known'])==3
        packets.append(p);pins.append(dict(path=str(path.relative_to(ROOT)),bytes=len(b),sha256=sha(b),trial=p['trial']))
    # Common cap declared before the entire batch, with explicit closeout reserve.
    cap=min(2700,int((remaining-720)/4))
    assert cap>=60
    freeze=dict(frozen_utc=dt.datetime.now(dt.timezone.utc).isoformat(),cases=4,per_case_cap_seconds=cap,maximum_requested_seconds=2700,gate='at least3/4 complete legal exact training witnesses',inputs=pins,code_pins=[dict(path=x,sha256=sha((OUT/x).read_bytes())) for x in ('DESIGN.md','solver.cpp','run.py','tiny_oracle.cpp')],worker_processes=1,worker_threads=1,no_eye_access=True,gate_credit=0)
    save('DEVELOPMENT_PROTOCOL.json',freeze);save('DEVELOPMENT_PROTOCOL_SEAL.json',dict(sha256=sha((OUT/'DEVELOPMENT_PROTOCOL.json').read_bytes())))
    results=[]
    for i,p in enumerate(packets):
        clock(f'before development pilot_{i}')
        inp=GEN/f'pilot_{i}.txt';inp.write_text(packet_text(p,cap))
        op=GEN/f'pilot_{i}.out.json'
        proc=run([str(GEN/'solver'),str(inp),str(op),str(GEN/f'pilot_{i}.progress.json')],cap+5)
        o=json.loads(op.read_text());seal=dict(id=p['id'],sha256=sha(op.read_bytes()),bytes=op.stat().st_size)
        with (OUT/'OUTPUT_SEALS.jsonl').open('a') as f:f.write(json.dumps(seal)+'\n')
        # Evaluate only the recovered key; never read the historical generating key.
        fit=False
        if o.get('key'):
            ds=legal(o['key'],p);fit=True
        else:ds=None
        results.append(dict(id=p['id'],trial=p['trial'],language='en' if p['A']==27 else 'fi',exact_training_fit=fit,independent_distances=ds,process_seconds=proc['seconds'],output_seal=seal,search={k:v for k,v in o.items() if k!='key'}))
        save('DEVELOPMENT.json',dict(cases=results,solved=sum(x['exact_training_fit'] for x in results),planned=4,pass_gate=sum(x['exact_training_fit'] for x in results)>=3,complete=len(results)==4))
        clock(f'checkpoint development pilot_{i} {o["status"]}')
    clock('checkpoint development stage complete')
    if sum(x['exact_training_fit'] for x in results)<3:
        save('FRESH_RUNG.json',dict(status='NOT_RUN_DEVELOPMENT_GATE_FAILURE',solved=0,planned=4,attempted=0,held_out_accuracy=None,nulls=dict(attempted=0,planned=2,status='NOT_RUN_GATED'),scaling_m16='NOT_RUN_STOP_ON_FAILURE'))
    else:
        save('FRESH_RUNG.json',dict(status='PENDING_FRESH_PROTOCOL',reason='development passed; write, rehearse and seal fresh implementation before generation'))
def restart_controls():
    clock('before restart and differential controls')
    rows=[]
    for tag in range(16):
        p=make_tiny(5,2,1,187+tag)
        if tag%3==2:p['known'][-1]['ct'][-1]=(p['known'][-1]['ct'][-1]+1)%5
        inp=GEN/f'restart_{tag}.txt'
        # First-only restarts every 1,2,4,... nodes exercise retained clauses.
        text=packet_text(p,30).replace(' 0 2048 ',' 0 1 ')
        inp.write_text(text)
        op=GEN/f'restart_{tag}.out.json'
        run([str(GEN/'solver'),str(inp),str(op)],32)
        o=json.loads(op.read_text())
        expected='UNSAT' if tag%3==2 else 'SAT'
        assert o['status']==expected
        if 'key' in o:legal(o['key'],p)
        rows.append(dict(tag=tag,expected=expected,search={k:v for k,v in o.items() if k!='key'}))
    # Physical two-deck versus differential recursion: independent expression.
    rng=random.Random(187104);comparisons=0
    for tag in range(32):
        p=make_tiny(7,2,1,400+tag)
        # Reconstruct a fully consistent key from a separate solver, no planted input.
        inp=GEN/f'delta_{tag}.txt';inp.write_text(packet_text(p,30))
        op=GEN/f'delta_{tag}.out.json';run([str(GEN/'solver'),str(inp),str(op)],32)
        o=json.loads(op.read_text());assert o['status']=='SAT';k=o['key'];legal(k,p)
        n=p['N'];inv=[]
        for u in k['U']:
            v=[0]*n
            for i,j in enumerate(u):v[j]=i
            inv.append(v)
        words=[[rng.randrange(2) for _ in range(36)] for _ in range(2)]
        ct=[physical(k,w) for w in words];delta=list(range(n))
        for j,(a,b) in enumerate(zip(*words)):
            assert (delta[k['r'][b]]==k['r'][a])==(ct[0][j]==ct[1][j]);comparisons+=1
            delta=[inv[a][delta[k['U'][b][i]]] for i in range(n)]
    save('CONTROLS.json',dict(pass_controls=True,restart_cases=rows,differential_comparisons=comparisons,read_hidden_keys=False))
    clock('checkpoint restart and differential controls')
def main():
    ap=argparse.ArgumentParser();ap.add_argument('stage',choices=['tiny','development','controls','clock']);args=ap.parse_args()
    if args.stage=='tiny':tiny()
    elif args.stage=='development':development()
    elif args.stage=='controls':restart_controls()
    else:clock('manual checkpoint')
if __name__=='__main__':main()
