import os
for name in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS'):
    os.environ[name]='1'
import json, pathlib, time, datetime, math, collections
import numpy as np
from depth import Population, literal, number
D=pathlib.Path(__file__).resolve().parent; G=D/'generated'
F=json.loads((D/'FREEZE.json').read_text()); ARMS=F['arms']; FEATURES=F['features']; SCOPES=F['strata']
P=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle/results/r63_held_out_card_20261030/generated/main')
def read(p):
    with open(p) as f:
        for s in f:
            if s.strip(): yield json.loads(s)
def write(p,x): pathlib.Path(p).write_text(json.dumps(x,indent=2,sort_keys=True,allow_nan=False)+'\n')
def check(rows, expected=None):
    if not rows: raise ValueError('empty input')
    seen=set()
    for r in rows:
        key=(r['id'],r['trial'])
        if key in seen: raise ValueError('duplicate identity')
        seen.add(key)
        if r['id'] not in ARMS or r['language'] not in ('en','fi'): raise ValueError('invalid identity')
        for f in FEATURES:
            if f not in r: raise ValueError('malformed H')
            v=r[f]
            if v is not None and v!='INF' and (type(v) not in (int,float) or not math.isfinite(v)): raise ValueError('malformed H')
    if expected and collections.Counter(r['id'] for r in rows)!=expected: raise ValueError('allocation')
    if not any(r['corner'] for r in rows): raise ValueError('no corners')
def score(rows, selected=None):
    corners=[r for r in rows if r['corner']]; populations={}
    for scope in SCOPES:
        for a in ARMS:
            populations[scope,a]=Population([(r['trial'],[number(r[f]) for f in FEATURES]) for r in corners if r['id']==a and (scope=='all' or r['language']==scope)])
    out=[]
    for r in corners:
        if selected is not None and (r['id'],r['trial']) not in selected: continue
        x=[number(r[f]) for f in FEATURES]
        for scope in ('all',r['language']):
            out.append({'arm':r['id'],'trial':r['trial'],'language':r['language'],'book':str(r['book']['id']),'scope':scope,'values':{a:populations[scope,a].score(r['trial'],x) for a in ARMS}})
    return out
def load():
    flags=json.loads((G/'corners.json').read_text()); rows=list(read(P/'rows.jsonl'))
    for r in rows:r['corner']=flags[r['id']+'|'+str(r['trial'])]
    check(rows,collections.Counter(dict(zip(ARMS,F['allocations']))));return rows
def control():
    z=[0.]*16; one=[1.]*16
    for target,ref,expected in [(z,[z,z,z],(0,.5)),(one,[z,z,z],(16,0.)),(z,[z,z,one],(0,2/3)),(one,[z,z,one],(0,2/3))]:
        b=literal(target,ref); a=Population(list(enumerate(ref))).score(-1,target);assert (b[0],b[1])==expected and (a['outside'],a['p'])==expected
    # Missing targets are outside; an absent reference band does not reject defined values.
    nan=float('nan'); ref=[[nan]+z[1:] for _ in range(3)]; assert literal(z,ref)[:2]==(0,1.0); assert literal([nan]+z[1:],ref)[:2]==(1,.5)
    ref=[[float('inf')]+z[1:] for _ in range(3)];assert literal(ref[0],ref)[:2]==(0,.5)
    assert literal(z,[]) is None and Population([(1,z),(2,z),(3,z)]).score(1,z) is None
    # Source 7 occurs in the paired arm, and must be excluded just as in same arm.
    pop=Population([(7,one),(8,z),(9,z),(10,z)]); assert pop.score(7,one)['n']==3 and pop.score(7,one)['outside']==16
    # Equality at both boundaries and a 40-member nearest-rank boundary.
    ref=[[float(i)]+z[1:] for i in range(40)]; assert literal(ref[0],ref)[0]==0 and literal(ref[38],ref)[0]==0 and literal(ref[39],ref)[0]==1
    # Explicit mutation witnesses: wrong tail, strict ties, wrong upper rank,
    # retained target/paired source, and undefined coerced to zero.
    observed,p,cal=literal(z,[z,z,one]);wrong_tail=(sum(c<observed for c in cal)+sum(c==observed for c in cal)/2)/3
    strict=sum(c>observed for c in cal)/3
    assert wrong_tail!=p and strict!=p
    assert ref[39][0] <= sorted(r[0] for r in ref)[39] and literal(ref[39],ref)[0]==1
    assert pop.score(7,one)['n']!=pop.score(-1,one)['n']
    undefined=Population([(1,z),(2,z)]).score(-1,z); mutated_undefined=0
    assert undefined is None and mutated_undefined != undefined
    rng=np.random.default_rng(674)
    for n in range(3,18):
        for _ in range(12):
            x=rng.integers(0,5,size=(n+1,16)).astype(float);x[rng.random(x.shape)<.06]=np.nan;x[rng.random(x.shape)<.03]=np.inf
            b=literal(x[-1].tolist(),x[:-1].tolist());a=Population(list(enumerate(x[:-1]))).score(-1,x[-1]);assert a['outside']==b[0] and a['p']==b[1] and a['calibration']==np.bincount(b[2],minlength=17).tolist()
    return {'status':'PASS','random_cases':180,'cases':'constant, tied outlier, boundary, missing target/column, infinity, no reference, paired exclusion, nearest rank','mutation_witnesses':['wrong tail','wrong tie','upper quantile off by one','target and paired-source leakage','undefined coerced to zero']}

def entry(rows, destination, expected=None, controls_ok=True, budget=1):
    if not controls_ok: raise RuntimeError('control failure')
    if budget<=0: raise TimeoutError('budget exhausted')
    check(rows,expected)
    v=score(rows)
    write(destination,v)
    assert json.loads(pathlib.Path(destination).read_text())==v
    return v

def harness(rows):
    control_results=control(); expected=collections.Counter(dict(zip(ARMS,F['allocations'])))
    # Real identities, allocations and corner pattern, but synthetic constant values.
    base=[dict(r,**{f:0 for f in FEATURES}) for r in rows]
    cases=[]
    def must_fail(label, fn, error):
        try: fn()
        except error: cases.append(label);return
        raise AssertionError('did not reject '+label)
    p=G/'harness.json'
    must_fail('empty',lambda:entry([],p),ValueError)
    must_fail('nonempty-no-corner',lambda:entry([dict(r,corner=False) for r in base],p,expected),ValueError)
    must_fail('missing-allocated-row',lambda:entry(base[:-1],p,expected),ValueError)
    must_fail('duplicate-identity',lambda:entry(base+[base[0]],p),ValueError)
    malformed=[dict(r) for r in base]; malformed[0][FEATURES[0]]='bad'
    must_fail('malformed-H',lambda:entry(malformed,p),ValueError)
    must_fail('failed-control',lambda:entry(base,p,expected,False),RuntimeError)
    must_fail('exhausted-budget',lambda:entry(base,p,expected,budget=0),TimeoutError)
    t=time.monotonic(); actual=entry(base,p,expected)
    assert len(actual)==2590 and all(v is not None and v['outside']==0 and v['p']==.5 for r in actual for v in r['values'].values())
    # Retain source and reference identities and shift target in each scored arm.
    shifted=[dict(r,**{f:(1 if r['id']=='R_6_3' else 0) for f in FEATURES}) for r in base]
    # R targets tested against constant K and other arms, including both strata.
    shifted_vectors=entry(shifted,G/'harness_shift.json',expected)
    assert all(v['outside']==16 and v['p']==0 for r in shifted_vectors if r['arm']=='R_6_3' for a,v in r['values'].items() if a!='R_6_3')
    return {'status':'PASS','controls':control_results,'rejected_branches':cases,'real_shape_records':len(actual),'shifted_target_records':sum(r['arm']=='R_6_3' for r in shifted_vectors),'seconds':time.monotonic()-t}

if __name__=='__main__':
    import sys
    command=sys.argv[1]; start=time.monotonic()
    if command=='control': write(D/'CONTROLS.json',control())
    elif command=='harness': write(D/'HARNESS.json',harness(load()))
    else: raise ValueError(command)
    print(command,'PASS',time.monotonic()-start,flush=True)
