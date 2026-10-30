"""Deterministic descriptive strata and stratified block resampling."""
import collections, itertools, math
import numpy as np
from core688 import rho

def checked(rows):
    seen=set()
    for r in rows:
        key=(r['trial'],r['id'])
        if key in seen:raise ValueError('duplicate arm/trial')
        seen.add(key)
    p={r['trial']:r for r in rows if r['id']=='K0'}
    q={r['trial']:r for r in rows if r['id']=='R_8_0'}
    if not set(q)<=set(p):raise ValueError('missing paired K0')
    for k in q:
        if (p[k]['language'],p[k]['book'],p[k]['source_hash'])!=(q[k]['language'],q[k]['book'],q[k]['source_hash']):raise ValueError('pair metadata mismatch')
    return p,q

def rate(rs,key):return sum(r[key] for r in rs)/len(rs) if rs else None
def quant(xs,p):
    xs=sorted(xs)
    return xs[max(0,math.ceil(p*len(xs))-1)] if xs else None
def describe(rows):
    high=[r for r in rows if r['J']>=111];low=[r for r in rows if r['J']<111]
    result={'n':len(rows),'rho':rho([r['J'] for r in rows],[r['S2'] for r in rows]),'H':{}}
    for name,group in [('low',low),('high',high)]:
        a=[r['S2'] for r in group];g=[r for r in group if r['G']]
        result['H'][name]={'n':len(group),'corner':sum(r['C'] for r in group),'band':sum(r['band'] for r in group),
                           'corner_rate':rate(group,'C'),'band_rate':rate(group,'band'),
                           'S2_quantiles':[quant(a,p) for p in (.025,.5,.975)],
                           'S2_ranges':[sum(x<45 for x in a),sum(45<=x<=95 for x in a),sum(x>95 for x in a)],
                           'within_G':{'n':len(g),'corner':sum(r['C'] for r in g),'band':sum(r['band'] for r in g),'corner_rate':rate(g,'C'),'band_rate':rate(g,'band')},
                           'truth':{''.join(str(int(x)) for x in bits):sum(tuple(r[k] for k in ('G','band','early','next'))==bits for r in group) for bits in itertools.product((False,True),repeat=4)}}
    for key in ('corner','band'):
        h=result['H']['high'][key+'_rate'];l=result['H']['low'][key+'_rate']
        result[key+'_high_minus_low']=h-l if h is not None and l is not None else None
        result[key+'_2x2']=[[result['H'][v][key],result['H'][v]['n']-result['H'][v][key]] for v in ('low','high')]
    return result

def bootstrap(rows, seed=68820261030, repetitions=2000):
    rng=np.random.default_rng(seed); groups=collections.defaultdict(list)
    for r in rows:groups[(r['language'],r['book'])].append(r)
    draws={k:[] for k in ('rho','corner_high_minus_low','band_high_minus_low')}
    for _ in range(repetitions):
        sample=[]
        for key in sorted(groups):
            block=groups[key];sample.extend(block[i] for i in rng.integers(len(block),size=len(block)))
        d=metrics(sample)
        for k in draws:draws[k].append(d[k])
    return {k:{'interval':[quant([x for x in v if x is not None],p) for p in (.025,.975)],'undefined':sum(x is None for x in v),'draws':len(v)} for k,v in draws.items()}

def metrics(rows):
    hi=[r for r in rows if r['J']>=111];lo=[r for r in rows if r['J']<111]
    out={'rho':rho([r['J'] for r in rows],[r['S2'] for r in rows])}
    for k in ('corner','band'):
        name='C' if k=='corner' else k
        a,b=rate(hi,name),rate(lo,name)
        out[k+'_high_minus_low']=a-b if a is not None and b is not None else None
    return out

def paired_bootstrap(p,q,seed=68820261030,repetitions=2000):
    if set(p)!=set(q):raise ValueError('paired supports differ')
    groups=collections.defaultdict(list)
    for t,r in p.items():
        if (r['language'],r['book'],r['source_hash'])!=(q[t]['language'],q[t]['book'],q[t]['source_hash']):raise ValueError('pair identity mismatch')
        groups[(r['language'],r['book'])].append(t)
    rng=np.random.default_rng(seed);draws=collections.defaultdict(list)
    def difference(ids):
        a=metrics([p[t] for t in ids]);b=metrics([q[t] for t in ids])
        return {k:(b[k]-a[k] if a[k] is not None and b[k] is not None else None) for k in a}
    point=difference(sorted(p))
    for _ in range(repetitions):
        ids=[]
        for key in sorted(groups):
            block=groups[key];ids.extend(block[i] for i in rng.integers(len(block),size=len(block)))
        for k,v in difference(ids).items():draws[k].append(v)
    return {'point_R80_minus_K0':point,'intervals':{k:{'interval':[quant([x for x in v if x is not None],p) for p in (.025,.975)],'undefined':sum(x is None for x in v),'draws':len(v)} for k,v in draws.items()}}

def render(rows):
    out=['|Population|Scope|n|rho|Low J: corner / band / n|High J: corner / band / n|','|---|---|---:|---:|---|---|']
    for pop,scope,d in rows:
        fmt=lambda x:'undefined' if x is None else f'{x:.6f}'
        lo=d['H']['low'];hi=d['H']['high']
        out.append(f"|{pop}|{scope}|{d['n']}|{fmt(d['rho'])}|{lo['corner']} / {lo['band']} / {lo['n']}|{hi['corner']} / {hi['band']} / {hi['n']}|")
    return '\n'.join(out)+'\n'
