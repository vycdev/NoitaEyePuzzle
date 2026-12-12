"""Fixed common designs. No evaluation packet is needed to freeze them."""
from plants import OUT,TMP,t,get,depths,coord,perf_counter,np
from itertools import combinations
from random import Random
from collections import defaultdict, Counter
import sys

def rep(x):
    p,c=divmod(x,25)
    return next((25*q+c for q in range(p) if depths[q,p]>c),x)

def edge(a,b):
    return tuple(sorted((rep(a),rep(b))))

nodes=sorted(set(map(rep,range(225))))
forks={edge(a*25+d,b*25+d) for (a,b),d in depths.items()}
pairs=[ij for ij in combinations(nodes,2) if ij not in forks]
idx={ij:k for k,ij in enumerate(pairs)}
a,b=np.array(pairs).T
assert len(nodes)==116
def clocks(ij):
    return tuple(sorted(i%25+1 for i in ij))

def load(split):
    records=t.load(OUT/f'{split}_menus.json')['records']
    src,rows=zip(*(get(r['p']) for r in records))
    assert [len(r) for r in rows]==[x['D'] for x in records]
    return np.stack(src),rows

def matrix(split):
    s,rows=load(split)
    d=np.array(list(map(len,rows)))
    truth=s[:,a]==s[:,b]
    # Concatenate competitor bits with zero padding to packet byte boundaries.
    blocks=[]
    for src,r in zip(truth,rows):
        blocks.append(np.packbits((r.T[a]==r.T[b])!=src[:,None],axis=1,bitorder='little'))
    x=np.concatenate(blocks,axis=1)
    del blocks
    masks=[int.from_bytes(row,'little') for row in x]
    lengths=(d+7)//8
    whole=[int.from_bytes(b'\xff'*int(n),'little') << (8*int(k))
           for n,k in zip(lengths,lengths.cumsum()-lengths)]
    return truth,d,masks,whole

def summary(truth,d,masks,whole,major):
    individual=np.array([v.bit_count() for v in masks])
    eligible=np.maximum(truth.sum(axis=0),len(d)-truth.sum(axis=0))>=228
    conditional=np.zeros(len(pairs),int)
    for k in np.flatnonzero(eligible):
        good=truth[:,k]==major[k]
        # At 95% consistency a qualifying prediction has to be the majority.
        sign=truth[:,k].sum()>len(d)/2
        if sign!=major[k]:good=~good
        conditional[k]=(masks[k]&~sum(whole[j] for j in np.flatnonzero(~good))).bit_count()
    result=dict(D=int(d.sum()),eligible=int(eligible.sum()),eligible_same=int((eligible&(truth.sum(0)>=228)).sum()),
                max_same=int(truth.sum(0).max()))
    for name,x in [('truth',individual),('pred',conditional)]:
        order=np.argsort(-x,kind='stable')
        prefix=x[order].cumsum()
        result[name]=dict(top9=[[int(i),int(x[i])] for i in order[:9]],
                          bound=int(prefix[8]),first_possible=int(np.searchsorted(prefix,(9*d.sum()+9)//10)+1)
                          if 10*prefix[-1]>=9*d.sum() else None)
    return result

def choose(truth,masks,whole,major,penalty):
    lost=[]
    if penalty:
        for misses in (truth!=major).T:
            lost.append(sum(whole[i] for i in np.flatnonzero(misses)))
    used=[]
    kills=loss=0
    trace=[]
    for _ in range(9):
        def score(i):
            v=kills|masks[i]
            return (v&~(loss|lost[i])).bit_count() if penalty else v.bit_count()
        values=[-1 if i in used else score(i) for i in range(len(pairs))]
        i=values.index(max(values))
        used.append(i)
        kills|=masks[i]
        if penalty:loss|=lost[i]
        trace.append(dict(k=i,pair=[coord(x) for x in pairs[i]],same=int(truth[:,i].sum()),
                          predict=bool(major[i]),objective=values[i],ties=values.count(values[i])))
    return used,trace

def controls(used,seed,physical):
    groups=defaultdict(list)
    for ij in (combinations(range(225),2) if physical else pairs):
        k=idx.get(edge(*ij))
        if k is not None:groups[clocks(ij)].append(k)
    rng=Random(seed)
    menu=[]
    for _ in range(199):
        pools={c:v.copy() for c,v in groups.items()}
        design=[]
        for i in used:
            pool=pools[clocks(pairs[i])]
            design.append(pool.pop(rng.randrange(len(pool))))
        menu.append(design)
    return menu

def train():
    start=perf_counter()
    truth,d,masks,whole=matrix('train')
    major=truth.sum(0)>len(d)//2
    freeze=dict(nodes=nodes,forks=sorted(forks),eligible=len(pairs),same_counts=truth.sum(0).tolist(),
                majority=major.astype(int).tolist(),designs={},traces={})
    for j,key in enumerate(['primary','penalized']):
        used,trace=choose(truth,masks,whole,major,j)
        freeze['traces'][key]=trace
        freeze['designs'][key]=[used]+controls(used,514 if not j else 5141,False)+controls(used,5142+j,True)
        print(key,trace,flush=True)
    t.save(OUT/'freeze.json',freeze)
    t.save(OUT/'train_bound.json',dict(summary=summary(truth,d,masks,whole,major),seconds=perf_counter()-start))
    print(t.digest(OUT/'freeze.json'),perf_counter()-start)

if __name__=='__main__':train()
