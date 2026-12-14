"""Reproduce the contrasts, cache comparisons and run the paired conditional experiment."""
from base import *
from intervals import ci
import ctypes as C
from random import Random
from itertools import combinations
from statistics import mean

METHODS=['original','blind']
lib=C.CDLL(str(TMP/'sign.so'))
lib.tail.argtypes=[C.POINTER(C.c_uint64),C.POINTER(C.c_int64)]
lib.tail.restype=C.c_int
X=C.c_int64*64
B=C.c_uint64*9999
M=placebo.MULT

def flips(tag):
    rng=t.rng('flip-'+tag+'-E',0)
    return B(*(rng.getrandbits(64) for _ in range(9999)))

def labels(key,tag,i,d,stream='primary'):
    seed=hashlib.sha256(f'W659|{stream}|{d}|{tag}|{i}'.encode()).digest()
    return Random(int.from_bytes(seed,'big')).sample(key,83)

def edges(c,r):
    top=sorted(t.select(r))
    freq={j:sorted(c[a] for a in t.PAIRS[j]) for j in top}
    options=[]
    for p,q in combinations(top,2):
        cost=sum(abs(x-y) for x,y in zip(freq[p],freq[q]))
        gap=abs(r[p]-r[q])
        if cost<=2 and 4*gap<=199:
            options.append((cost,gap,p,q))
    used=set()
    for _,_,p,q in sorted(options):
        if not used.intersection((p,q)):
            used.update((p,q))
            yield p,q

def blind(pool,key):
    result=[]
    for p,q in pool:
        a,b=t.PAIRS[p]
        u,v=t.PAIRS[q]
        left=key[a]==key[b]
        if left!=(key[u]==key[v]):
            result.append((p,q) if left else (q,p))
    return result

def original():
    start=time.monotonic()
    ref=load(OLD/'summary.json')['tests']
    rows={}
    for tag in CELLS:
        data=load(TMP/(tag+'.json'))['rows']
        for z,h,j in [('A','B',10),('A','C',12),('D','E',10)]:
            k=tag+'-'+h
            rows[k]=stats635.sign(k,[[x[j]-x[j+1] for x in line[z]] for line in data])
    stats635.holm(rows)
    for k,item in rows.items():
        assert all(ref[k][s]==v for s,v in item.items())
    save('contrasts',dict(seconds=time.monotonic()-start,tests=rows))

def cache(tag):
    data=[]
    for key,v in graphs(tag):
        c,r=v['D']
        order=placebo.preferences(c,r)
        assert order==placebo.checkorder(c,r)
        data.append((key,c,r,v['E'][1],order,list(edges(c,r))))
    assert len(data)==64
    return data

def score(tag,data,d,bits,stream='primary',audit=False):
    groups=[[],[]]
    for i,(key,c,r,e,order,pool) in enumerate(data):
        lab=labels(key,tag,i,d,stream) if d>=0 else key
        matches=placebo.fast(order,lab),blind(pool,lab)
        if audit:
            assert list(map(list,matches[0]))==main.match(lab,c,r)
            assert list(map(list,matches[1]))==fresh.blind(lab,c,r)==fresh.verify_blind(lab,c,r)
        for g,lst in zip(groups,matches):
            g.append([e[p]-e[q] for p,q in lst])
    out=[]
    for g in groups:
        x=[sum(a)*(M//(len(a) or 1)) for a in g]
        assert sum(map(abs,x))<2**63
        ge=lib.tail(bits,X(*x))
        if audit:
            checksign=stats635.sign(tag+'-E',g)
            assert ge==checksign['ge']
        out.append((ge,sum(x),sum(map(len,g)),g.count([])))
    return out

def decide(ps):
    fixed=load(OUT/'contrasts.json')['tests']
    keep={k:v['p'] for k,v in fixed.items() if not k.endswith('-E')}
    calls=[]
    for row in ps:
        family={k:dict(p=v) for k,v in keep.items()}
        family.update({k+'-E':dict(p=(ge+1)/10000) for k,ge in zip(CELLS,row)})
        assert len(family)==12
        stats635.holm(family)
        calls.append(sum(1<<j for j,k in enumerate(CELLS) if family[k+'-E']['holm']<=.05))
    return calls

def summarize(calls,m=2):
    return dict(**ci(len(calls)-calls.count(0),len(calls),m),
                cell=[sum(bool(c&(1<<i)) for c in calls) for i in range(4)],
                EN=sum(bool(c&3) for c in calls),FI=sum(bool(c&12) for c in calls),
                masks=[calls.count(i) for i in range(16)])

def run():
    start=time.monotonic()
    original()
    out={}
    for tag in CELLS:
        tick=time.monotonic()
        data=cache(tag)
        bits=flips(tag)
        observed=score(tag,data,-1,bits,audit=True)
        assert observed[0][0]==load(OUT/'contrasts.json')['tests'][tag+'-E']['ge']
        rows=[score(tag,data,d,bits,audit=d<20) for d in range(1000)]
        out[tag]=rows
        rec=dict(seconds=time.monotonic()-tick,observed=observed,rows=rows)
        (OUT/('draws-'+tag+'.json')).write_text(json.dumps(rec,separators=(',',':'))+'\n')
        print(tag,rec['seconds'],flush=True)
    stats={}
    both=[]
    for j,k in enumerate(METHODS):
        a=[[out[tag][d][j][0] for tag in CELLS] for d in range(1000)]
        calls=decide(a)
        both.append(calls)
        stats[k]=summarize(calls)
        stats[k]['meanDelta']=[mean(row[j][1] for row in out[tag])/(64*M*199) for tag in CELLS]
    stats['both']=sum(bool(a and b) for a,b in zip(*both))
    stats['seconds']=time.monotonic()-start
    print(stats)
    save('primary',stats)

if __name__=='__main__': run()
