"""Step 213. Serial synthetic-only exact algebra, census and pilot analysis.

No Eye inputs. All reads outside this task directory must be explicitly listed.
Run with PYTHONDONTWRITEBYTECODE=1 and numerical thread pools set to one.
"""
import os
for _v in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS'):
    os.environ[_v]='1'
import collections
import csv
import datetime as dt
import hashlib
import itertools as it
import json
import math
from pathlib import Path
import random
import statistics
import sys
import time
sys.dont_write_bytecode=True
OUT=Path(__file__).resolve().parent
ROOT=OUT.parents[1]
GEN=OUT/'generated'

def dump(name,x):
    (OUT/name).write_text(json.dumps(x,indent=2,sort_keys=True,allow_nan=False)+'\n')

def read(p):
    p=Path(p).resolve()
    allowed=json.loads((OUT/'ACCESS.json').read_text())['read_exact']
    assert p.is_relative_to(OUT) or str(p) in allowed,('undeclared read',str(p))
    return json.loads(p.read_text())

def pin(p):
    p=Path(p);b=p.read_bytes()
    return dict(path=str(p.resolve()),bytes=len(b),sha256=hashlib.sha256(b).hexdigest())

def clock(stage):
    s=json.loads((OUT/'START.json').read_text());now=dt.datetime.now(dt.timezone.utc)
    elapsed=max((now-dt.datetime.fromisoformat(s['start_utc'])).total_seconds(),time.monotonic()-s['monotonic_anchor']+s['anchor_elapsed'])
    x=dict(stage=stage,utc=now.isoformat(),charged_awake_seconds=elapsed,remaining_seconds=12600-elapsed)
    with (OUT/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(x)+'\n')
    print(json.dumps(x),flush=True)
    assert elapsed<12600,'hard time cap'
    return x

def comp(a,b):return tuple(a[v] for v in b)
def inv(a):
    r=[0]*len(a)
    for j,x in enumerate(a):r[x]=j
    return tuple(r)
def product(U,word):
    p=tuple(range(len(U[0])))
    for a in word:p=comp(p,U[a])
    return p
def lcp(a,b):return next((j for j,(x,y) in enumerate(zip(a,b)) if x!=y),min(len(a),len(b)))

def constraints(U,r,a,b):
    A=B=tuple(range(len(U[0])));out=[]
    for x,y in zip(a,b):
        out.append((B[r[y]],A[r[x]]));A=comp(A,U[x]);B=comp(B,U[y])
    return out

def extensions(n,arrows):
    f={};g={}
    for x,y in arrows:
        if (x in f and f[x]!=y) or (y in g and g[y]!=x):return 0
        f[x]=y;g[y]=x
    return math.factorial(n-len(f))

def pattern_count(n,arrows,bits):
    E=[a for a,v in zip(arrows,bits) if v];I=[a for a,v in zip(arrows,bits) if not v]
    return sum((-1)**len(J)*extensions(n,E+[I[j] for j in J]) for k in range(len(I)+1) for J in it.combinations(range(len(I)),k))

def physical(U,r,a,b,delta):
    # Independent actual deck gather, rather than relative-state propagation.
    D=list(range(len(delta)));E=list(delta);bits=[]
    for x,y in zip(a,b):
        bits.append(D[r[x]]==E[r[y]])
        D=[D[j] for j in U[x]];E=[E[j] for j in U[y]]
    return bits,tuple(D),tuple(E)

def q4_actions(n,r,Q,S):
    out=[]
    for p in r:
        u=list(S);j=S.index(p)
        u[j]=Q[0]
        for x,y in zip(Q,Q[1:]):u[x]=y
        u[Q[-1]]=p;out.append(tuple(u))
    return out

def theory():
    clock('stage1_theory_before')
    n=3;perms=list(it.permutations(range(n)));words=list(it.product(range(2),repeat=4))
    checks=collections.Counter()
    for U in it.product(perms,repeat=2):
        for r in it.permutations(range(n),2):
            for a in words:
                for b in words:
                    arrows=constraints(U,r,a,b);hist=collections.Counter()
                    for d in perms:
                        bits,D,E=physical(U,r,a,b,d);delta=d
                        for t,(x,y) in enumerate(zip(a,b)):
                            assert bits[t]==(delta[r[y]]==r[x])==(d[arrows[t][0]]==arrows[t][1])
                            delta=comp(inv(U[x]),comp(delta,U[y]));checks['tick_identity']+=1
                        assert delta==comp(inv(D),E);checks['word_identity']+=1
                        if a==b:
                            assert sum(x!=j for j,x in enumerate(delta))==sum(x!=j for j,x in enumerate(d))
                            if d==perms[0]:assert all(bits)
                            checks['shared_conjugacy']+=1
                        hist[tuple(bits)]+=1
                    # Full pattern probabilities including every impossible pattern.
                    if r==(0,1):
                        for bits in it.product((False,True),repeat=4):
                            assert pattern_count(n,arrows,bits)==hist[bits]
                            checks['inclusion_exclusion_patterns']+=1
    # Exhaustive support subsets, all binary four-token paths, N<=7.
    for n in range(2,8):
        U=[tuple((j+1)%n for j in range(n)),tuple(reversed(range(n)))];r=[0,1]
        for a in words:
            sites=[x for x,y in constraints(U,r,a,a)];h=len(set(sites))
            for k in range(n+1):
                observed=sum(not(set(K)&set(sites)) for K in it.combinations(range(n),k))
                expected=math.comb(n-h,k) if k<=n-h else 0
                assert observed==expected;checks['support_counts']+=1
    # Exhaust all Q4 active shuffles and four-letter word pairs on six/seven sites.
    for n in (6,7):
        Q=list(range(n-4,n));r=[0,1]
        for active in it.permutations(range(n-4)):
            S=tuple(active)+tuple(Q);U=q4_actions(n,r,Q,S)
            for a,b in it.product(range(2),repeat=2):
                delta=comp(inv(U[a]),U[b])
                assert sum(v!=j for j,v in enumerate(delta))==(0 if a==b else 3)
                checks['q4_single_fork']+=1
            # All possible entering discrepancies, not only reachable forks.
            for delta in it.permutations(range(n)):
                k=sum(v!=j for j,v in enumerate(delta))
                for a,b in it.product(range(2),repeat=2):
                    nxt=comp(inv(U[a]),comp(delta,U[b]))
                    assert sum(v!=j for j,v in enumerate(nxt))<=k+(0 if a==b else 3)
                    checks['q4_support_growth_bound']+=1
            for a in words:
                for b in words:
                    bits,D,E=physical(U,r,a,b,tuple(range(n)))
                    # Q contains the last four emissions in chronological order.
                    assert tuple(D[j]==E[j] for j in Q)==tuple(bits)
                    if D==E:assert all(bits)
                    checks['q4_four_slot_queue']+=1
    # Uniform shared-source killed-chain lower bound, exhaust all legal N3 keys.
    for U in it.product(perms,repeat=2):
        for d in perms:
            k=sum(v!=j for j,v in enumerate(d));actual=sum(all(physical(U,[0,1],w,w,d)[0]) for w in words)/len(words)
            assert actual+1e-15>=max(0,1-k/2)**4
            checks['uniform_source_bound']+=1
    # Independent uniform plaintext on each side. Exact four-tick mask
    # probabilities cannot exceed A^(-number of required equalities).
    for U in it.product(perms,repeat=2):
        for d in perms:
            hist=collections.Counter(tuple(physical(U,[0,1],a,b,d)[0]) for a in words for b in words)
            for bits in it.product((False,True),repeat=4):
                assert hist[bits]/len(words)**2<=2**(-sum(bits))
                checks['iid_pair_mask_upper']+=1
    # Nonzero lower-bound cases on an injective all-site three-letter bank.
    words3=list(it.product(range(3),repeat=4))
    for U in it.product(perms,repeat=3):
        for d in perms:
            k=sum(v!=j for j,v in enumerate(d))
            observed=sum(all(physical(U,[0,1,2],w,w,d)[0]) for w in words3)/len(words3)
            assert observed+1e-15>=max(0,1-k/3)**4
            checks['all_site_uniform_lower']+=1
    # Explicit TS4 frame and previous-face guard; enumerate all three-site
    # two-action tables, injective readers, and binary four-token word pairs.
    def framed(U,r,word):
        D=list(range(3));history=[];prev=None;states=[];gs=[];sitesused=[]
        fast=((1,0,2),(1,2,0))
        for a in word:
            sites=list(r)
            for v in history:sites=[fast[v][p] for p in sites]
            G=list(range(3))
            if prev is not None and D.index(prev) in sites:
                x=D.index(prev);y=next(j for j in range(3) if j not in sites)
                D[x],D[y]=D[y],D[x];G[x],G[y]=G[y],G[x]
            states.append(tuple(D));gs.append(tuple(G));sitesused.append(sites[a]);prev=D[sites[a]]
            D=[D[j] for j in U[a]];history=(history+[a])[-4:]
        return states,gs,sitesused
    for U in it.product(perms,repeat=2):
        for r in it.permutations(range(3),2):
            traces={w:framed(U,r,w) for w in words}
            for a,b in it.product(words,repeat=2):
                L,GL,RL=traces[a];R,GR,RR=traces[b]
                for t in range(3):
                    delta=comp(inv(L[t]),R[t]);expected=comp(inv(comp(U[a[t]],GL[t+1])),comp(delta,comp(U[b[t]],GR[t+1])))
                    assert expected==comp(inv(L[t+1]),R[t+1])
                    assert (L[t][RL[t]]==R[t][RR[t]])==(delta[RR[t]]==RL[t])
                    checks['TS4_framed_guard_transition']+=1
    dump('THEORY_CHECKS.json',dict(status='PASS',checks=dict(checks),failures=0,max_deck=7,
        formulas=['Delta_next=Ua^-1 Delta Ub','Delta_t=A_t^-1 Delta0 B_t','Delta0(B_t r_b)=A_t r_a','inclusion-exclusion permutation count','C(N-h,k)/C(N,k)','uniform-source lower bound max(0,1-k/A)^L','iid-independent source mask upper A^-17','Q4 fork support3 and four-emission queue'],
        go=True,reason='R3 has a fixed-key uniform-shared-source single-fork Q4 lower bound; not an iid natural-language or full-mask probability.',
        q4_single_fork_run13_lower={str(A):(1-3/A)**13 for A in (27,30)}))
    clock('stage1_theory_checkpoint_PASS')

def sources():
    base='/Users/vycdev/code/NoitaEyePuzzle'
    return [
      dict(name='TB3_121',path=base+'-lane2/results/tc_late_onset_20261029/generated/confirm_packets.jsonl',id='TB3',n=256),
      dict(name='TB6_121',path=base+'-lane2/results/tc_late_onset_20261029/generated/confirm_packets.jsonl',id='TB6',n=256),
      dict(name='TB3_166',path=base+'-lane6/results/tb3_fresh_shape_marginals_20261029/generated/main_packets.jsonl',id='TB3',n=256),
      dict(name='O3_124',path=str(ROOT/'results/marathon12_20261029/generated/confirm_packets.jsonl'),id='O3',n=256),
      dict(name='Q4_148',path=base+'-lane2/results/marathon13_20261029/generated/screen_packets.jsonl',id='Q4',n=128),
      dict(name='TS4_148',path=base+'-lane2/results/marathon13_20261029/generated/confirm_packets.jsonl',id='TS4',n=256)]

def packets(spec):
    path=Path(spec['path']).resolve()
    assert str(path) in read(OUT/'ACCESS.json')['read_exact']
    with path.open() as f:
        for line in f:
            q=json.loads(line)
            if q['id']==spec['id'] and not q.get('control',False):yield q

def trace(key,word):
    D=list(key['deck']);U=key['actions'];r=key['read'];history=[];prev=None
    states=[];out=[];readers=[];guards=[]
    for a in word:
        sites=r[:]
        if key.get('id')=='TS4':
            for v in history:sites=[key['fast'][v][p] for p in sites]
        guard=False
        if prev is not None and D.index(prev) in sites:
            assert key.get('id')=='TS4','fixed-action guard unexpectedly active'
            x=D.index(prev);y=next(j for j in range(len(D)) if j not in sites)
            D[x],D[y]=D[y],D[x];guard=True
        states.append(tuple(D));readers.append(sites[a]);guards.append(guard)
        c=D[sites[a]];out.append(c);D=[D[j] for j in U[a]]
        history=(history+[a])[-4:];prev=c
    return dict(states=states,out=out,readers=readers,guards=guards)

def runs(a,b,d,horizon=64):
    lo=d+1;hi=min(len(a),len(b),d+1+horizon) if horizon else min(len(a),len(b));start=None
    for t in range(lo,hi+1):
        equal=t<hi and a[t]==b[t]
        if equal and start is None:start=t
        if not equal and start is not None:yield start,t;start=None

def classify(pt,tr,i,j,s,e):
    a=pt[i][s:e];b=pt[j][s:e];left=tr[i];right=tr[j];n=len(left['states'][s]);I=tuple(range(n))
    ds=[comp(inv(left['states'][t]),right['states'][t]) for t in range(s,e)]
    for t,d in zip(range(s,e),ds):
        assert d[right['readers'][t]]==left['readers'][t]
    shared=a==b
    sameframe=all(left['readers'][t]==right['readers'][t] for t in range(s,e))
    active=any(left['guards'][t] or right['guards'][t] for t in range(s,e))
    if shared and sameframe and not active and all(d==I for d in ds):relation='R2'
    elif shared and sameframe and not active and all(d!=I for d in ds):relation='R3'
    elif not shared and not active:relation='R4'
    else:relation='R5'
    return dict(relation=relation,shared_plaintext=shared,differing_plaintext_ticks=sum(x!=y for x,y in zip(a,b)),
        state_equal_ticks=sum(d==I for d in ds),readers_differ_ticks=sum(left['readers'][t]!=right['readers'][t] for t in range(s,e)),
        guards_active=active,support_start=sum(x!=k for k,x in enumerate(ds[0])),
        support_min=min(sum(x!=k for k,x in enumerate(d)) for d in ds),support_max=max(sum(x!=k for k,x in enumerate(d)) for d in ds))

def writecsv(name,rows):
    with (OUT/name).open('w',newline='') as f:
        if rows:
            w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)

def fullmask(a,b,d):
    target=[False]*4+[True]*4+[False]*4+[True]*13
    return d+25<=min(len(a),len(b)) and [a[t]==b[t] for t in range(d,d+25)]==target

def advance(wins,losses,hits,n=32):
    # Exact paired binary McNemar/sign test. Magnitude is one for a run indicator.
    m=wins+losses
    p=sum(math.comb(m,j) for j in range(wins,m+1))/2**m if m else 1.
    return dict(p=p,attainable_floor=2**(-n),advance=p<.01 and wins>losses and all(x>=math.ceil(.1*n) for x in hits))

def rehearse():
    clock('rehearsal_before')
    checks=[]
    def fixture(D,E,a,b,guard=False,readright=None):
        # Classifier-only supplied states; these are not no-double encoder plants.
        x=dict(states=[tuple(D)]*len(a),readers=a,guards=[False]*len(a))
        y=dict(states=[tuple(E)]*len(b),readers=b if readright is None else [readright]*len(b),guards=[guard]+[False]*(len(b)-1))
        return classify([a,b],[x,y],0,1,0,len(a))['relation']
    assert fixture([0,1,2,3],[0,1,2,3],[0]*13,[0]*13)=='R2';checks.append('R2 merger')
    assert fixture([0,1,2,3],[0,1,3,2],[0]*13,[0]*13)=='R3';checks.append('R3 partial agreement')
    assert fixture([0,1,2,3],[1,0,2,3],[0]*13,[1]*13)=='R4';checks.append('R4 two-reader compensation')
    assert fixture([0,1,2,3],[0,1,2,3],[0]*13,[0]*13,True)=='R5';checks.append('R5 guard')
    assert fixture([0,1,2,3],[1,0,2,3],[0]*13,[0]*13,False,1)=='R5';checks.append('R5 frame')
    a=[0]*24+[0]*4+[1]*4+[0]*4+[1]*13
    b=[0]*24+[1]*4+[1]*4+[1]*4+[1]*13
    assert fullmask(a,b,24);assert not fullmask(a,b[:-1],24)
    for t in range(24,49):
        z=b[:];z[t]=1-z[t];assert not fullmask(a,z,24)
    assert list(runs(a,b,24))==[(28,32),(36,49)]
    assert list(runs(a,b,24,10))==[(28,32)]
    checks.extend(['fullmask positive,25 one-bit negatives,missing end','run clipping and maximality'])
    # All selection/finalizer branches before fresh packets: pass, weak,
    # negative direction, six separate structure vetoes, no discordant pairs.
    assert advance(32,0,[4]*6)['advance']
    assert not advance(6,0,[4]*6)['advance']
    assert advance(7,0,[4]*6)['advance']
    assert not advance(0,32,[32]*6)['advance']
    assert not advance(0,0,[32]*6)['advance']
    for j in range(6):
        h=[4]*6;h[j]=3;assert not advance(32,0,h)['advance']
    checks.append('all advancement/finalizer branches and attainable p floor')
    # Receipt/CSV/manifest serialization, including genuinely empty outcomes.
    for x in ({'status':'NOT_RUN','reason':'power'}, {'status':'STOP','reason':'structure'}, {'status':'PASS','missing':None}, {}):
        assert json.loads(json.dumps(x))==x
    writecsv('generated/rehearsal_empty.csv',[])
    writecsv('generated/rehearsal.csv',[dict(cohort='fixture',relation='R3',count=1)])
    assert list(csv.DictReader((GEN/'rehearsal.csv').open()))[0]['relation']=='R3'
    checks.append('JSON,CSV,empty,missing,manifest hashing')
    assert pin(GEN/'rehearsal.csv')['bytes']>0
    dump('REHEARSAL.json',dict(status='PASS',checks=checks,experimental_credit=0,
        preparation_fixes=['Shell python alias unavailable: use explicit venv interpreter. Metadata SELECTOR is a dictionary: inspect schema before selecting.', 'Identity-action classifier fixtures correctly trigger no-double guards in the physical codec; supply classifier states directly, as intended. No formula mismatch or scientific data change.']))
    clock('rehearsal_checkpoint_PASS')

def census():
    assert read(OUT/'THEORY_CHECKS.json')['status']=='PASS'
    assert read(OUT/'REHEARSAL.json')['status']=='PASS'
    clock('stage2_census_before');allrows=[];summ=[];pins=[];characters=0;identities=0
    known={x['path']:x for x in read(ROOT/'results/return_run_discriminator_20261029/INPUTS.json')['files']}
    manifest=read('/Users/vycdev/code/NoitaEyePuzzle-lane6/results/tb3_fresh_shape_marginals_20261029/GENERATED_MANIFEST.json')
    f166=next(x for x in manifest['files'] if x['path']=='results/tb3_fresh_shape_marginals_20261029/generated/main_packets.jsonl')
    for spec in sources():
        clock('stage2_before_'+spec['name']);actual=pin(spec['path']);expected=f166 if spec['name']=='TB3_166' else known[spec['path']]
        assert actual['sha256']==expected['sha256'] and actual['bytes']==expected['bytes'],'input authentication failed'
        pins.append(actual);counts={v:collections.Counter() for v in ('lag64','full_body')};n=0;mask=0;run13=collections.Counter();maskrelations=collections.Counter()
        for q in packets(spec):
            n+=1;pt=q['pt'];S=q['S'];tr=[trace(q['key'],w) for w in pt]
            assert [t['out'] for t in tr]==S,('physical mismatch',spec['name'],q['trial'])
            characters+=sum(map(len,S));packet13=set()
            for i,j in it.combinations(range(len(S)),2):
                d=lcp(S[i],S[j]);assert d==lcp(pt[i],pt[j])
                if not 0<d<min(len(S[i]),len(S[j])):continue
                if fullmask(S[i],S[j],d):
                    mask+=1;maskrelations[classify(pt,tr,i,j,d+12,d+25)['relation']]+=1
                for mode,horizon in (('lag64',64),('full_body',None)):
                    for s,e in runs(S[i],S[j],d,horizon):
                        if e-s<8:continue
                        c=classify(pt,tr,i,j,s,e);identities+=e-s
                        counts[mode][c['relation']]+=1
                        allrows.append(dict(cohort=spec['name'],trial=q['trial'],language=q['language'],mode=mode,i=i,j=j,first_mismatch=d,start=s,start_lag=s-d,length=e-s,clipped_left=s==d+1,clipped_right=(e==min(len(S[i]),len(S[j]),d+65) if horizon else e==min(len(S[i]),len(S[j]))),**c))
                        if e-s>=13:packet13.add(mode)
            run13.update(packet13)
        assert n==spec['n'],(spec,n)
        summ.append(dict(cohort=spec['name'],packets=n,counts={v:{r:counts[v][r] for r in ('R1','R2','R3','R4','R5')} for v in counts},any13_packets=dict(run13),fullmask_pair_windows=mask,fullmask_relations=dict(maskrelations)))
        clock('stage2_checkpoint_'+spec['name'])
    writecsv('RUN_RELATIONS.csv',allrows);dump('INPUTS.json',pins)
    dump('CENSUS.json',dict(status='PASS',cohorts=summ,reencrypted_characters=characters,run_tick_identities=identities,notes='Original noncontrol cohorts only. R1 impossible from common reset. R4 is exact two-reader compensation, not a probability-based assertion of coincidence. R5 retains frame/guard exceptions. lag64 is historical convention; full_body includes every available position.'))
    clock('stage2_census_checkpoint_PASS')

if __name__=='__main__':globals()[sys.argv[1]]()
