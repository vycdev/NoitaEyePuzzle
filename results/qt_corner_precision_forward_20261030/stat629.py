import json, math, pathlib
from scipy.stats import binom
D=pathlib.Path(__file__).resolve().parent

def decision(counts, valid=True):
    if not valid: return {'status':'FAILED_CONTROL','p':None}
    if counts is None: return {'status':'MISSING_INPUT','p':None}
    if len(counts)!=4 or any(type(x)!=int or x<0 for x in counts): return {'status':'INVALID_INPUT','p':None}
    if sum(counts)==0: return {'status':'EMPTY_INPUT','p':None}
    neither,konly,qonly,both=counts
    p=float(binom.sf(qonly-1,konly+qonly,.5)) if konly+qonly else 1.0
    return {'status':'QT_CORNER_ADVANTAGE' if p<=.05 else 'ADVANTAGE_UNRESOLVED','p':p,'counts':counts}

def render(counts,valid=True):
    r=decision(counts,valid)
    return json.dumps(r,sort_keys=True,allow_nan=False)+'\n',f"# Paired exact decision\n\nVerdict: {r['status']}\n\nExact one-sided p: {r['p']}\n"

def consume(counts,valid=True):
    j,m=render(counts,valid); r=json.loads(j)
    assert r['status'] in m and str(r['p']) in m
    return r

def power(pq,pk):
    ans=0.
    for d in range(257):
        cutoff=next((k for k in range(d+1) if binom.sf(k-1,d,.5)<=.05),d+1)
        ans+=binom.pmf(d,256,pq+pk)*binom.sf(cutoff-1,d,pq/(pq+pk))
    return float(ans)
