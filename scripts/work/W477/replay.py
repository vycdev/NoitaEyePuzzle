"""Independent CSV route. Exact laws count equally likely assignments."""
import csv,json,math,time
from bisect import bisect_left,bisect_right
from itertools import accumulate
from collections import Counter,defaultdict
from itertools import permutations,product
from pathlib import Path
from fractions import Fraction

folder=Path('results/work/W477')
panels='east1 west1 east2 west2 east3 west3 east4 west4 east5'.split()
cuts=(2,5,9,20,24)
shifts=(-1,0,1)
def inputs():
    data={n:[] for n in panels}
    with open('data/derived/trigrams.csv') as f:
        for r in csv.DictReader(f):
            if int(r['index']): data[r['message']].append(r['digits_base5'])
    x=list(data.values())
    assert {next(k for k,(a,b) in enumerate(zip(u,v)) if a!=b)
            for i,u in enumerate(x) for v in x[:i]}==set(cuts)
    return x

def build(x):
    p={}; keep={}; collapse={}; removed=[]
    for s in shifts:
        for d in cuts:
            k=d+s
            paths=[]
            for i,b in enumerate(x):
                pair=b[k-1:k+1]
                other=[t for t in range(1,len(b)) if t!=k and b[t-1:t+1]==pair]
                z=(s,d,i)
                p[z]=pair
                keep[z]=not other
                collapse[z]=not other and b[:k+1] not in paths
                if not other: paths.append(b[:k+1])
                else: removed.append([s,d,panels[i],other])
    return p,keep,collapse,removed

def h(v):
    c=Counter(v)
    return math.fsum(n*math.log2(len(v)/n) for n in c.values())/len(v)
def info(v): return h([a for a,b in v])+h([b for a,b in v])-h(v)
def check(p,m,c,ref):
    for k,mask in [('all',dict.fromkeys(p,True)),('kept',m),('collapsed',c)]:
        for j,s in enumerate(shifts):
            for view,f in [('raw',lambda a:int(a,5)),('digit',lambda a:int(a[1]))]:
                z=[tuple(map(f,p[e])) for e in p if e[0]==s and mask[e]]
                cell=ref[k][j][view]
                assert sorted([a,b,n] for (a,b),n in Counter(z).items())==cell['counts']
                assert abs(info(z)-cell['mi'])<1e-12
    for j,(s,d) in enumerate(product(shifts,cuts)):
        for i in range(9):
            assert [int(a,5) for a in p[s,d,i]]==ref['edges'][i][j]
            for r,mask in enumerate((m,c)): assert mask[s,d,i]==ref['masks'][r][i][j]

def power(v): return math.prod(n**n for n in v if n)
def ratio(z):
    n=len(z)
    return Fraction(n**n*power(Counter(z).values()),
                    power(Counter(a for a,b in z).values())*power(Counter(b for a,b in z).values()))
def bits(q): return math.log2(q.numerator)-math.log2(q.denominator)
def table(p,m,s,order=tuple(range(9))):
    return [(int(p[s,d,i][0][1]),int(p[s,d,order[i]][1][1]))
            for d in cuts for i in range(9) if m[s,d,i]]
def baseline(p,m):
    z={s:table(p,m,s) for s in shifts}
    n={s:len(z[s]) for s in shifts}
    q={s:ratio(z[s]) for s in shifts}
    assert q[-1]**n[1]>q[1]**n[-1]
    return n,q

# Represent L*nats of MI by prime exponents of the count product,
# with L the lcm of all sample sizes. Bound ln(prime) by the series
# 2*atanh((p-1)/(p+1)); certify all nonzero comparisons by separation.
from functools import lru_cache
primes=(2,3,5,7,11,13,17,19,23,29,31,37,41,43)
unit=2**80

@lru_cache(None)
def log_lower(p):
    z=Fraction(p-1,p+1)
    term=2*z
    total=0
    k=1
    while True:
        total+=term/k
        term*=z*z
        k+=2
        if term*unit<k*(1-z*z):
            return int(total*unit) # error < 2 units

@lru_cache(None)
def code(q,factor):
    a,b=q.numerator,q.denominator
    e=[]
    for p in primes:
        k=0
        while a%p==0: k+=1; a//=p
        while b%p==0: k-=1; b//=p
        e.append(k*factor)
    assert a==b==1
    return tuple(e)

def sub(x,y): return tuple(a-b for a,b in zip(x,y))
@lru_cache(None)
def value(x): return sum(a*log_lower(p) for a,p in zip(x,primes) if a)
def certify(codes):
    keys=sorted(set(codes),key=value)
    for x,y in zip(keys,keys[1:]):
        assert value(y)-value(x)>2*sum(map(abs,sub(y,x)))
    return keys

def arm_a(p,m):
    n,q=baseline(p,m)
    strata=defaultdict(list)
    for i in range(9):
        strata[tuple(m[s,d,i] for s in shifts for d in cuts)].append(i)
    hist=Counter()
    l=math.lcm(*n.values())
    for parts in product(*(permutations(v) for v in strata.values())):
        order=dict(zip(sum(strata.values(),[]),sum(map(list,parts),[])))
        hist[tuple(code(ratio(table(p,m,s,order)),l//n[s]) for s in shifts)]+=1
    certify([z for row in hist for z in row])
    scores=Counter()
    for (a,b,c),w in hist.items():
        scores[sub(b,max(a,c,key=value))]+=w
    obs=sub(code(q[0],l//n[0]),code(q[-1],l//n[-1]))
    keys=certify(scores)
    tail=sum(scores[k] for k in keys[keys.index(obs):])
    total=sum(hist.values())
    return dict(total=total,tail=tail,tie=scores[obs],p=tail/total,levels=len(keys),
                t=bits(q[0])/n[0]-bits(q[-1])/n[-1],mi_triples=len(hist))

def dist(p,m,s):
    pooled=Counter({0:1})
    base=table(p,m,s)
    scale=ratio(base)/power(Counter(base).values())
    total=1
    for d in cuts:
        l,r=zip(*[(int(p[s,d,i][0][1]),int(p[s,d,i][1][1])) for i in range(9) if m[s,d,i]])
        assignments=set(permutations(r))
        total*=len(assignments)
        # One five-bit field per joint cell. Fewer than 32 votes per shift.
        assert len(base)<32
        block=Counter(sum(1<<(5*(5*a+b)) for a,b in zip(l,y)) for y in assignments)
        nxt=defaultdict(int)
        for u,w in pooled.items():
            for v,z in block.items(): nxt[u+v]+=w*z
        pooled=nxt
    scores=Counter()
    for code,w in pooled.items():
        scores[power((code>>(5*j))&31 for j in range(25))]+=w
    assert sum(scores.values())==total
    return {scale*k:w for k,w in scores.items()},[total,len(pooled),len(scores)]

def arm_b(p,c):
    n,q=baseline(p,c)
    laws={}; support={}
    for s in shifts:
        laws[s],support[s]=dist(p,c,s)
        assert q[s] in laws[s]
    tail=tie=0
    l=math.lcm(*n.values())
    obs=sub(code(q[0],l//n[0]),code(q[-1],l//n[-1]))
    limits={k:sub(code(k,l//n[0]),obs) for k in laws[0]}
    cdf={}
    for s in (-1,1):
        weights={code(k,l//n[s]):w for k,w in laws[s].items()}
        certify(list(weights)+list(limits.values()))
        keys=sorted(weights,key=value)
        cdf[s]=([value(k) for k in keys],list(accumulate((weights[k] for k in keys),initial=0)))
    for center,w in laws[0].items():
        inc=strict=w
        for s in (-1,1):
            limit=value(limits[center])
            keys,cum=cdf[s]
            inc*=cum[bisect_right(keys,limit)]
            strict*=cum[bisect_left(keys,limit)]
        tail+=inc
        tie+=inc-strict
    total=math.prod(t[0] for t in support.values())
    return dict(total=total,tail=tail,tie=tie,p=tail/total,support=support,
                t=bits(q[0])/n[0]-bits(q[-1])/n[-1])

if __name__=='__main__':
    start=time.perf_counter()
    p,m,c,removed=build(inputs())
    ref=json.loads((folder/'screen.json').read_text())['eye']
    check(p,m,c,ref)
    r=dict(removed=removed,A=arm_a(p,m),B=arm_b(p,c))
    for k in 'AB':
        assert r[k]['total']==ref[k]['effective']
        assert abs(r[k]['t']-ref[k]['t'])<1e-10
    r['seconds']=time.perf_counter()-start
    print(r)
    (folder/'exact.json').write_text(json.dumps(r,indent=1)+'\n')
