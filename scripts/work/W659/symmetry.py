"""Simultaneous exchange of rank pairs and fresh-sign simulations."""
from sim import *
from collections import defaultdict, Counter
from array import array
from fractions import Fraction
from audit import validate

def witness(edges):
    # A rank's incident pair slots must all be sent to their opposite slots.
    sig=[0]*83
    for j,(p,q) in enumerate(edges):
        for h,pair in enumerate((p,q)):
            for u in t.PAIRS[pair]:
                sig[u]|=1<<(2*j+h)
    buckets=defaultdict(list)
    for i,s in enumerate(sig): buckets[s].append(i)
    mask=sum(1<<(2*j) for j in range(len(edges)))
    perm=list(range(83))
    for s,src in list(buckets.items()):
        rev=((s&mask)<<1)|((s>>1)&mask)
        dst=buckets.get(rev,[])
        if len(src)!=len(dst): return None
        for a,b in zip(src,dst): perm[a]=b
    assert sorted(perm)==list(range(83)) and all(perm[perm[i]]==i for i in perm)
    for p,q in edges:
        assert {perm[i] for i in t.PAIRS[p]}==set(t.PAIRS[q])
        assert {perm[i] for i in t.PAIRS[q]}==set(t.PAIRS[p])
    return perm

def symmetric(c,r):
    top=sorted(t.select(r))
    freq={j:sorted(c[a] for a in t.PAIRS[j]) for j in top}
    candidates=[]
    for p,q in combinations(top,2):
        a,b=freq[p]
        u,v=freq[q]
        d=abs(a-u)+abs(b-v)
        if d<=2 and abs(r[p]-r[q])<=49:
            candidates.append((d,abs(r[p]-r[q]),p,q))
    used=set()
    keep=[]
    for _,_,p,q in sorted(candidates):
        if p in used or q in used: continue
        if witness(keep+[(p,q)]) is not None:
            used.update([p,q])
            keep.append((p,q))
    return keep,witness(keep)

def prepare(tag):
    data=cache(tag)
    structures=[]
    packets=[]
    for key,c,r,e,order,pool in data:
        keep,perm=symmetric(c,r)
        structures.append(dict(blind=len(pool),possible=witness(pool) is not None,
                               symmetric=keep,permutation=perm))
        packets.append((key,e,order,pool,keep,perm))
    save('witness-'+tag,structures)
    return packets

def signs(tag,d):
    seed=int.from_bytes(hashlib.sha256(f'W659|flips|{d}|{tag}'.encode()).digest(),'big')
    g=Random(seed)
    raw=array('Q',(g.getrandbits(64) for _ in range(9999)))
    return B.from_buffer(raw)

def alt_tail(bits,x):
    total=sum(x)
    return sum(sum(v if word&(1<<i) else -v for i,v in enumerate(x))>=total for word in bits)

def trial(tag,packets,d):
    x=[[],[],[]]
    sizes=[[],[],[]]
    for i,(key,e,order,pool,keep,perm) in enumerate(packets):
        lab=labels(key,tag,i,d,'fresh')
        oriented=blind(keep,lab)
        if d<20 or d%1000==0:
            swapped=blind(keep,[lab[a] for a in perm])
            assert swapped==[(q,p) for p,q in oriented]
        for j,lst in enumerate((placebo.fast(order,lab),blind(pool,lab),oriented)):
            sizes[j].append(len(lst))
            x[j].append(sum(e[p]-e[q] for p,q in lst)*(M//(len(lst) or 1)))
    bits=signs(tag,d)
    row=[]
    for a,v in zip(x,sizes):
        assert sum(map(abs,a))<2**63
        ge=lib.tail(bits,X(*a))
        if d<20: assert ge==alt_tail(bits,a)
        row.append((ge,sum(a),sum(v),64-v.count(0)))
    return row

def run_fresh(n=20000):
    tic=time.monotonic()
    report={}
    tails=[[[] for _ in range(n)] for _ in range(3)]
    for j,tag in enumerate(CELLS):
        start=time.monotonic()
        packets=prepare(tag)
        structs=load(OUT/('witness-'+tag+'.json'))
        counts=[[0,0,0] for _ in range(3)]
        hashrows=hashlib.sha256()
        for d in range(n):
            row=trial(tag,packets,d)
            hashrows.update(str(row).encode())
            for h,(ge,x,pairs,keys) in enumerate(row):
                tails[h][d].append(ge)
                counts[h][0]+=x
                counts[h][1]+=pairs
                counts[h][2]+=keys
        report[tag]=dict(seconds=time.monotonic()-start,
            swappable=sum(a['possible'] for a in structs),
            edges=[sum(a['blind'] for a in structs),sum(len(a['symmetric']) for a in structs)],
            metrics=[[x/(64*M*199*n),p/n,k/n] for x,p,k in counts],
            digest=hashrows.hexdigest())
        print(tag,report[tag],flush=True)
    calls=[]
    for group in tails:
        masks=[]
        for row in group:
            mask=0
            for index,(ge,j) in enumerate(sorted((ge,j) for j,ge in enumerate(row))):
                if (ge+1)*(8-index)>500: break
                mask|=1<<j
            assert bool(mask)==(min(row)<62)
            masks.append(mask)
        assert decide(group[:100])==masks[:100]
        calls.append(masks)
    for name,masks in zip(['original','blind','symmetric'],calls):
        info=ci(n-masks.count(0),n,3)
        info['cell']=[sum(bool(c&(1<<j)) for c in masks) for j in range(4)]
        info['byMask']=[masks.count(i) for i in range(16)]
        validate(info['k'],n,info['interval'],3)
        report[name]=info
        print(name,info,flush=True)
    report['paired']=[sum(1 for a,b,c in zip(*calls) if (bool(a)+2*bool(b)+4*bool(c))==i) for i in range(8)]
    report['seconds']=time.monotonic()-tic
    save('fresh',report)

if __name__=='__main__': run_fresh()
