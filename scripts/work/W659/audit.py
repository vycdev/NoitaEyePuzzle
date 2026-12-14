"""Independent simulation audit. One 64-bit limb per flip in wide integers."""
from base import *
from random import Random
from math import comb,lcm
from itertools import combinations
from collections import defaultdict

U=sum(1<<(64*i) for i in range(9999))
def columns(tag):
    seed=int(hashlib.sha256(('W635|flip-'+tag+'-E|0').encode()).hexdigest(),16)
    rng=Random(seed)
    words=[rng.getrandbits(64) for _ in range(9999)]
    return [int.from_bytes(b''.join(((w>>i)&1).to_bytes(8,'little') for w in words),'little')
            for i in range(64)]

def tail(groups,cols):
    scale=lcm(*(len(g) or 1 for g in groups))
    x=[sum(g)*scale//(len(g) or 1) for g in groups]
    assert sum(map(abs,x))<2**63
    # Positive side after flip minus positive side before flip, plus a guard bit.
    # This is half the signed difference with each lane offset by 2^63.
    word=U*((1<<63)-sum(x))+sum(a*b for a,b in zip(x,cols))
    return bin(word & (U<<63)).count('1'),sum(x)*(lcm(*range(1,35))//scale)

def tables(c,r):
    order=sorted(range(len(r)),key=lambda j:(-r[j],j))[:34]
    pairs=list(combinations(range(83),2))
    freq=[tuple(sorted((c[a],c[b]))) for a,b in pairs]
    buckets=defaultdict(list)
    for j,key in enumerate(freq): buckets[key].append(j)
    def distance(x,y): return max(x[0],y[0])-min(x[0],y[0])+abs(x[1]-y[1])
    ready=[]
    for p in order:
        bydist=defaultdict(list)
        for f,group in buckets.items():
            bydist[distance(f,freq[p])].extend(group)
        candidates=[]
        for d in sorted(bydist):
            candidates+=sorted(bydist[d],key=lambda q:(abs(r[q]-r[p]),q))
            if len(candidates)>300: break
        ready.append((p,candidates[:301]))
    available=set(order)
    edges=[]
    while len(available)>1:
        d,g,p,q=min((distance(freq[p],freq[q]),abs(r[p]-r[q]),p,q)
                   for p,q in combinations(sorted(available),2) if abs(r[p]-r[q])<=49) if any(
                    abs(r[p]-r[q])<=49 for p,q in combinations(available,2)) else (3,0,0,0)
        if d>2: break
        available.difference_update((p,q))
        edges.append((p,q))
    return ready,edges

def flags(tag,d,i,key):
    seed=int(hashlib.sha256(('W659|primary|%d|%s|%d'%(d,tag,i)).encode()).hexdigest(),16)
    g=Random(seed)
    pool=list(key)
    byletter=defaultdict(list)
    for j in range(83):
        k=g.randrange(len(pool))
        byletter[pool[k]].append(j)
        pool[k]=pool[-1]
        pool.pop()
    return {3403-comb(83-a,2)+b-a-1 for ids in byletter.values() for a,b in combinations(ids,2)}

def checktag(tag):
    tick=time.monotonic()
    cols=columns(tag)
    packets=[(k,v['E'][1],*tables(*v['D'])) for k,v in graphs(tag)]
    receipts=load(OUT/('draws-'+tag+'.json'))['rows']
    assert len(receipts)==1000
    for d,rec in enumerate(receipts):
        gs=[[],[]]
        for i,(k,e,order,edges) in enumerate(packets):
            same=flags(tag,d,i,k)
            blocked=same.copy()
            choices=[]
            for p,prefs in order:
                if p in same:
                    q=next(v for v in prefs if v not in blocked)
                    blocked.add(q)
                    choices.append(e[p]-e[q])
            gs[0].append(choices)
            gs[1].append([(e[p]-e[q])*(int(p in same)-int(q in same)) for p,q in edges
                          if (p in same)!=(q in same)])
        for group,row in zip(gs,rec):
            assert [*tail(group,cols),sum(map(len,group)),group.count([])]==row
    print(tag,time.monotonic()-tick,flush=True)
    return receipts

def validate(k,n,bounds,m=2):
    # Evaluate exact integer tails at both sides of endpoints on a 1e-10 grid.
    h=10**10
    for v,x in [(k,bounds[1]),(n-k,1-bounds[0])]:
        if v==n:
            assert x==1
            continue
        def above(a):
            b=h-a
            term=b**n
            s=term
            for i in range(v):
                term=term*(n-i)*a//((i+1)*b)
                s+=term
            return 40*m*s>h**n
        assert above(round(x*h)-1) and not above(round(x*h)+1)

def step(row):
    keep=[(v['ge']+1,-1) for k,v in load(OLD/'summary.json')['tests'].items() if k[-1]!='E']
    mask=0
    for a,(p,j) in enumerate(sorted(keep+[(v+1,i) for i,v in enumerate(row)])):
        if (12-a)*p>500: break
        if j>=0: mask|=1<<j
    # The four fixed B tests clear even at .05/12 and C cannot clear .05.
    assert bool(mask)==(min(row)<62)
    return mask

if __name__=='__main__':
    tic=time.monotonic()
    data=[checktag(tag) for tag in CELLS]
    primary=load(OUT/'primary.json')
    masks=[]
    for j,name in enumerate(('original','blind')):
        rows=[step([a[j][0] for a in block]) for block in zip(*data)]
        info=primary[name]
        assert [rows.count(i) for i in range(16)]==info['masks']
        validate(1000-rows.count(0),1000,info['interval'])
        masks.append(rows)
    assert sum(x*y!=0 for x,y in zip(*masks))==primary['both']
    save('audit',dict(seconds=time.monotonic()-tic,signTests=8000,completeFamilies=2000,
         assignments=512000,intervals=2))
