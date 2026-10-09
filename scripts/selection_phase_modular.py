"""Reviewed modular-deduplication repair; reuses the unchanged V1 family packet."""
from collections import Counter
import functools
import itertools
import json
import math
from pathlib import Path
import subprocess
import selection_phase as old
from selection_phase_report import wilson

ROOT=old.ROOT
OUT=ROOT/'results/selection_phase_v2'
GEN=OUT/'generated'


def canonical(values,m):
    g=math.gcd(m,*values); m//=g; values=[x//g for x in values]
    return (m,min(tuple(x*u%m for x in values) for u in range(1,m) if math.gcd(u,m)==1))


def key(feature,n,m,fixed):
    if old.constant(feature,n,fixed): return None
    kind,terms=feature; moving=[i for i in range(n) if i not in fixed]
    if kind==0 or m==2:
        c=Counter()
        if kind<2:
            for i,v in terms: c[i]+=v
        else:
            for a,b,v in terms:
                if a>=0: c[a]+=v
                c[b]+=v
        intercept=sum(c[i]*i for i in fixed)
        base=c[moving[0]]
        values=[(c[i]-base)%m for i in moving]
        intercept=(intercept+base*sum(moving))%m
        if not any(values): return None
        return ('linear',canonical(values+[intercept],m))
    if kind==1:
        c=dict(terms); intercept=0
        for i in fixed:
            if c.get(i,0): intercept^=i
        values=[c.get(i,0) for i in moving]
        if values[0]:
            values=[x^1 for x in values]
            for i in moving: intercept^=i
        if not any(values): return None
        return ('xor',tuple(values),tuple(sorted(v^intercept for v in range(0,128,m))))
    e=Counter(); intercept=0
    for a,b,v in terms:
        a=n if a<0 else n+a if a in fixed else a
        b=n+b if b in fixed else b
        a,b=sorted((a,b))
        if a>=n and b>=n: intercept+=v*abs(a-b)
        else: e[a,b]+=v
    terms=sorted((ab,v%m) for ab,v in e.items() if v%m)
    if not terms: return None
    return ('absolute',tuple(ab for ab,v in terms),canonical([v for ab,v in terms]+[intercept%m],m))


def value(feature,labels):
    kind,terms=feature
    if kind==0: return sum(labels[i]*c for i,c in terms)
    if kind==1:
        v=0
        for i,c in terms: v^=labels[i]
        return v
    return sum(c*abs((0 if a<0 else labels[a])-labels[b]) for a,b,c in terms)


def controls():
    records=[[(0,0,'up'),(1,0,'down'),(2,1,'up'),(1,1,'down')],
             [(0,0,'up'),(1,0,'down'),(3,1,'up'),(2,1,'down')]]
    b=old.build(records,4)
    cpp=GEN/'selection_phase_modular.exe'; packet=ROOT/'results/selection_phase_v1/generated/control_packet.txt'
    dest=GEN/'control_output.txt'
    with dest.open('x') as f: subprocess.run([str(cpp),str(packet),'enumerate'],stdout=f,check=True,timeout=60)
    rows=[list(map(float,line.split())) for line in dest.read_text().splitlines()]
    expected=[]; key_checks=0
    cached_info=functools.lru_cache(None)(old.info)
    for policy in (0,1):
        fixed={0} if policy else set()
        permutations=[p for p in itertools.permutations(range(4)) if not policy or p[0]==0]
        tables=[[key(feat,4,m,fixed) for feat in b.features] for m in range(2,258)]
        values=[[value(feat,p) for feat in b.features] for p in permutations]
        # Equal symbolic keys must have identical zero-event truth tables.
        for m,keys in zip(range(2,258),tables):
            seen={}
            for i,k in enumerate(keys):
                events=tuple(v[i]%m==0 for v in values)
                if k is None: assert len(set(events))==1
                elif k in seen: assert seen[k]==events
                else: seen[k]=events
                key_checks+=1
        groups=[]
        for family,xx,ids,pair,_ in b.groups:
            for m,keys in zip(range(2,258),tables):
                chosen={}
                for i in ids:
                    if keys[i] is not None: chosen.setdefault(keys[i],i)
                if not chosen: continue
                paired=keys[pair] is not None and keys[pair] not in chosen
                groups.append((family,xx,m,list(chosen.values()),pair,paired))
        for v in values:
            out=[0.0]*9
            for f,xx,m,ids,pair,paired in groups:
                count=sum(v[i]%m==0 for i in ids)
                if not count: continue
                q=(127//m+1)/128 if xx else 1/m
                score=cached_info(len(ids),count,q)
                if paired and v[pair]%m==0: score-=math.log(q)
                prime=all(m%d for d in range(2,math.isqrt(m)+1))
                for fam in range(f,3):
                    out[fam*3]=max(out[fam*3],score)
                    if prime: out[fam*3+1]=max(out[fam*3+1],score)
                    if m==101: out[fam*3+2]=max(out[fam*3+2],score)
            expected.append(out)
    assert len(rows)==len(expected)==30
    error=max(abs(x-y) for a,b in zip(rows,expected) for x,y in zip(a,b))
    assert error<1e-9,error
    # Explicit regression: two different absolute paths with the same endpoints
    # are the same mod2 check; multiplication by a unit preserves a linear zero.
    a=old.Builder(4)
    x=a.feature('absolute',[[0,1,2]]); y=a.feature('absolute',[[0,3,2]])
    assert key(a.features[x],4,2,set())==key(a.features[y],4,2,set())
    assert key((0,((0,1),(1,-1))),4,7,set())==key((0,((0,2),(1,-2))),4,7,set())
    assert key((0,((0,1),(1,1),(2,1),(3,1))),4,7,set()) is None
    old.save(OUT/'CONTROLS.json',{'status':'PASS','enumerated_maxima':30,
             'maximum_error':error,'zero_event_key_checks':key_checks,'explicit_regressions':3,
             'limits':'Visible small-alphabet correctness checks, no recovery or holdout.'})


def freeze():
    paths=['scripts/selection_phase_modular.py','scripts/selection_phase_modular.cpp',
           'notes/SELECTION_PHASE_CORRECTION.md','scripts/selection_phase.py',
           'notes/SELECTION_PHASE.md','results/selection_phase_v1/FROZEN.json',
           'results/selection_phase_v1/PACKET.json','results/selection_phase_v1/RESULT.json',
           'results/selection_phase_v1/generated/packet.txt',
           'results/selection_phase_v1/generated/control_packet.txt']
    old.save(OUT/'FROZEN.json',{'status':'POST_REVIEW_CORRECTION_BEFORE_CORRECTED_CONTROLS_AND_RUN',
             'files':[{'path':p,'sha256':old.digest(ROOT/p)} for p in paths],
             'seeds':[20261009101,20261009102],'trials_per_policy':20000,'cap_seconds':1800,
             'family_change':False,'prior_result_exposed':True})


def report():
    run=json.loads((OUT/'RUN.json').read_text()); rows=[]
    for family,name in enumerate(['SMALL','MEDIUM','LARGE']):
        for mod,policy in enumerate(['all_2_to_257','primes_2_to_257','fixed_101']):
            cells=[]
            for label in range(2):
                n=run['completed'][label]; h=run['hits'][label][3*family+mod]
                cells.append({'label_policy':['unrestricted','markers_fixed'][label],
                    'exceedances':h,'trials':n,'p_add_one':(h+1)/(n+1),
                    'wilson_95':wilson(h,n) if n else None,
                    'observed_max_score':run['observed_maxima'][label][3*family+mod]})
            verdict='UNDETERMINED'
            if run['complete']:
                if all(x['wilson_95'][1]<0.05 for x in cells): verdict='SURVIVES'
                elif all(x['wilson_95'][0]>0.05 for x in cells): verdict='DOES NOT SURVIVE'
            rows.append({'family':name,'modulus_policy':policy,'results':cells,'verdict':verdict})
    overall='SURVIVES' if rows[6]['verdict']=='SURVIVES' else 'DOES NOT SURVIVE' if rows[8]['verdict']=='DOES NOT SURVIVE' else 'UNDETERMINED'
    for h in run['hits']:
        for m in range(3): assert h[m]<=h[3+m]<=h[6+m]
        for f in range(3): assert h[3*f]>=h[3*f+1]>=h[3*f+2]
    paths=['results/selection_phase_v2/FROZEN.json','results/selection_phase_v2/CONTROLS.json',
           'results/selection_phase_v2/RUN.json','results/selection_phase_v2/generated/selection_phase_modular.exe']
    result={'overall_verdict':overall,'complete':run['complete'],'target_score':run['target_score'],
        'comparisons':rows,'manifest':[{'path':p,'sha256':old.digest(ROOT/p),'size':(ROOT/p).stat().st_size} for p in paths],
        'limits':'The original family and score are retained with reviewed modular deduplication. '
                 'The binomial-tail expression is a ranking score; all inference uses the permutation maximum. '
                 'This is a disclosed repair after V1 exposure, not fresh validation. Symbolic nonlinear '
                 'normalization is not a complete equivalence decision procedure on S83.',
        'reproduction':'Build the V1 packet with its replay script, compile selection_phase_modular.cpp, '
                       'run corrected freeze and controls in a fresh output tree, run the corrected executable '
                       'against the same packet, then this script report. Preserve original/corrected receipts.'}
    old.save(OUT/'RESULT.json',result); print(json.dumps({'verdict':overall,'comparisons':rows},indent=2))


if __name__=='__main__':
    import sys
    GEN.mkdir(parents=True,exist_ok=True)
    {'freeze':freeze,'controls':controls,'report':report}[sys.argv[1]]()
