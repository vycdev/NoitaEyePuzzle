"""Exact rational LP certificates for the complete small-pool packing relaxation."""
import argparse
from datetime import datetime, timezone
from fractions import Fraction as F
import hashlib
import itertools
import json
from pathlib import Path
import random
import time

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT/'results/recency_packing_dual_v1'
CATALOG_REVIEW = ROOT/'results/recency_cardinality_checkpoint_v1/REVIEW_RESULT.json'
CAP = 55
PIVOTS = 4096


class Cap(Exception): pass


def sha(raw): return hashlib.sha256(raw).hexdigest()


def pin(path): return {'path':path.relative_to(ROOT).as_posix(), 'sha256':sha(path.read_bytes())}


def save(out, name, value):
    with (out/name).open('x',encoding='utf-8',newline='\n') as f:
        json.dump(value,f,indent=2); f.write('\n')


def solve(n, pools, seconds=CAP):
    """Primal simplex from the all-slack basis, with exact arithmetic and Bland ties."""
    started = time.monotonic()
    m = len(pools)
    weights = [4-len(s) for s in pools]
    rows = []
    for label in range(n):
        rows.append([F(label in s) for s in pools] + [F(i==label) for i in range(n)] + [F(1)])
    objective = [F(-w) for w in weights] + [F(0)]*(n+1)
    basis = list(range(m,m+n))
    pivots = 0
    while True:
        if time.monotonic()-started >= seconds or pivots >= PIVOTS: raise Cap('LP cap')
        entering = next((i for i,x in enumerate(objective[:-1]) if x<0), None)
        if entering is None: break
        eligible = [(r[-1]/r[entering],basis[i],i) for i,r in enumerate(rows) if r[entering]>0]
        assert eligible, 'bounded packing LP cannot be unbounded'
        leaving = min(eligible)[2]
        pivot = rows[leaving][entering]
        row = [v/pivot for v in rows[leaving]]
        rows[leaving] = row
        nonzero = [(j,v) for j,v in enumerate(row) if v]
        for i in range(n+1):
            if i == leaving: continue
            target = rows[i] if i<n else objective
            factor = target[entering]
            if factor:
                for j,v in nonzero: target[j] -= factor*v
        basis[leaving] = entering
        pivots += 1
    primal = [F(0)]*m
    for i,b in enumerate(basis):
        if b<m: primal[b] = rows[i][-1]
    dual = objective[m:m+n]
    value = objective[-1]
    # These certificate checks, not simplex termination alone, justify the bound.
    assert all(x>=0 for x in primal) and all(y>=0 for y in dual)
    assert all(sum((primal[i] for i,s in enumerate(pools) if a in s),F())<=1 for a in range(n))
    assert all(sum((dual[a] for a in s),F())>=w for s,w in zip(pools,weights))
    assert sum((x*w for x,w in zip(primal,weights)),F()) == sum(dual,F()) == value
    return value,primal,dual,pivots,time.monotonic()-started


def partitions(items):
    if not items:
        yield (); return
    head,*tail = items
    for part in partitions(tail):
        yield ((head,),)+part
        for i,block in enumerate(part): yield part[:i]+((head,)+block,)+part[i+1:]


def integer_oracle(n,pools):
    accepted = set(pools)
    return max(sum(4-len(s) for s in part if tuple(sorted(s)) in accepted)
               for part in partitions(list(range(n))))


def controls():
    out=OUT/'controls'; out.mkdir(parents=True,exist_ok=True)
    source=pin(Path(__file__))
    save(out,'STARTED.json',{'utc':datetime.now(timezone.utc).isoformat(),'source':source,
                            'scope':'synthetic only; rational primal/dual certificates and integer partition oracle'})
    base=[s for k in (1,2,3) for s in itertools.combinations(range(3),k)]
    checked=0
    for mask in range(1<<len(base)):
        pools=[s for i,s in enumerate(base) if mask>>i&1]
        value,*_=solve(3,pools)
        assert integer_oracle(3,pools)<=value
        checked+=1
    rng=random.Random(261007)
    for _ in range(80):
        n=rng.randrange(1,7)
        pools=[s for k in (1,2,3) for s in itertools.combinations(range(n),k) if rng.random()<.3]
        value,*_=solve(n,pools)
        assert integer_oracle(n,pools)<=value
        checked+=1
    triangle=[(0,1),(0,2),(1,2)]
    assert solve(3,triangle)[0]==3 and integer_oracle(3,triangle)==2
    assert solve(5,[(i,) for i in range(5)])[0]==15
    save(out,'result.json',{'status':'PASS','source':source,'certificate_and_partition_cases':checked,
                            'fractional_triangle':'LP3 versus integer2; do not equate LP optimum with integer optimum',
                            'singleton_control':'five singleton pools give LP15'})
    print(json.dumps({'status':'PASS','cases':checked}))


def actual():
    out=OUT/'actual'; out.mkdir(parents=True,exist_ok=True)
    metadata=json.loads(CATALOG_REVIEW.read_bytes())
    expected=metadata['root_result']
    source=pin(Path(__file__))
    control=OUT/'controls/result.json'
    record=json.loads(control.read_bytes())
    assert record['status']=='PASS' and record['source']==source
    save(out,'STARTED.json',{'utc':datetime.now(timezone.utc).isoformat(),'source':source,
        'control':pin(control),'catalog_review':pin(CATALOG_REVIEW),'catalog':expected,
        'menu':{'n':83,'pool_sizes':[1,2,3],'complete_catalog_counts':[3,10,77],
                'weights':'4-size','cap_seconds':CAP,'pivot_cap':PIVOTS,
                'bound':'K <= floor((83 + certified dual sum)/4)'},
        'scope':'Saved first-eight-derived catalog only; no raw Eye or private/ninth input.'})
    save(out,'EXECUTION_STARTED.json',{'before_catalog_access':True,'source':source})
    raw=(ROOT/expected['path']).read_bytes()
    assert sha(raw)==expected['sha256']
    catalog=json.loads(raw)
    assert catalog['status']=='COMPLETE' and catalog['tested']==95367
    assert catalog['legal_counts']=={'1':3,'2':10,'3':77}
    pools=[tuple(s) for k in ('1','2','3') for s in catalog['legal_pools'][k]]
    assert len(pools)==len(set(pools))==90
    try:
        value,primal,dual,pivots,elapsed=solve(83,pools)
        bound=(F(83)+value)/4
        result={'status':'COMPLETE_EXACT_RATIONAL_CERTIFICATE','objective':str(value),
            'primal':[str(x) for x in primal], 'dual':[str(y) for y in dual],
            'pool_order':[list(s) for s in pools], 'pivots':pivots,'elapsed_seconds':elapsed,
            'observed_class_upper_bound':bound.numerator//bound.denominator,
            'interpretation':'Fractional relaxation certifies an upper bound on integer packing W. No attaining full legal partition or plaintext follows.'}
    except Cap as exc: result={'status':'UNKNOWN_CAP','reason':str(exc)}
    result.update(source=source,catalog=expected)
    save(out,'result.json',result)
    save(out,'COMPLETION.json',{'status':result['status'],'result':pin(out/'result.json')})
    print(json.dumps({k:v for k,v in result.items() if k not in ('primal','dual','pool_order')}))


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('mode',choices=('controls','actual'))
    {'controls':controls,'actual':actual}[p.parse_args().mode]()
