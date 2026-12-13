"""Every retained mask, including cases where all cross-list overlaps are ties."""
from collections import defaultdict, Counter
from functools import lru_cache
from itertools import combinations
from math import comb
from time import process_time as cpu
from loss import flat,load,save,forward,minimal,bits

NEW=(44,45,50)
OLD=tuple(c for c in range(54) if c not in NEW)
END=54

class Diagram:
    """Ordered binary decisions: low=keep, high=erase. Nodes 0 and 1 are terminals."""
    def __init__(self):
        self.nodes=[(END,0,0),(END,1,1)]
        self.index={}
        self.combine=lru_cache(250000)(self.apply)
        self.term=lru_cache(100000)(self.build)

    def node(self,c,lo,hi):
        if lo==hi: return lo
        key=(c,lo,hi)
        if key not in self.index:
            if len(self.nodes)>=1500000: raise TimeoutError
            self.index[key]=len(self.nodes)
            self.nodes.append(key)
        return self.index[key]

    def apply(self,op,x,y):
        if op=='union':
            if x==1 or y==1: return 1
            if not x or x==y: return y
            if not y: return x
        else: # x and not y
            if not x or y==1 or x==y: return 0
            if not y: return x
        a,p,q=self.nodes[x]
        b,r,s=self.nodes[y]
        if a<b: r=s=y
        if b<a: p=q=x
        return self.node(min(a,b),self.combine(op,p,r),self.combine(op,q,s))

    def build(self,d):
        if not d: return 1
        b=d&-d
        return self.node(b.bit_length()-1,0,self.term(d-b))

    def any(self,ds):
        u=0
        for d in ds: u=self.combine('union',u,self.term(d))
        return u

    def export(self,roots):
        used={0:0,1:1}
        out=[]
        def visit(u):
            if u not in used:
                c,x,y=self.nodes[u]
                a,b=visit(x),visit(y)
                used[u]=len(out)+2
                out.append((c,a,b))
            return used[u]
        return dict(roots=[visit(r) for r in roots],nodes=out)

    def totals(self,r):
        @lru_cache(None)
        def walk(u,i):
            if u<2:
                return tuple(u*comb(len(OLD)-i,k) for k in range(len(OLD)-i+1))
            c,a,b=self.nodes[u]
            if OLD[i]<c: a=b=u
            else: assert OLD[i]==c
            return tuple(x+y for x,y in zip(walk(a,i+1)+(0,),(0,)+walk(b,i+1)))
        return walk(r,0)

def features(sig,selected,fixed):
    # Anchor fresh labels visible on the selected new cells. For other fresh
    # labels retain only equality edges. Seven bit planes encode values 0..86.
    label={}
    key=tuple(g if g in fixed else label.setdefault(g,83+len(label))
              for g in (sig[c] for c in selected))
    return key,tuple(label.get(sig[c],sig[c]) for c in OLD)

def encode(row,fixed):
    abstract=defaultdict(list)
    planes=[0]*7
    for c,v in zip(OLD,row):
        if v<83 and v not in fixed:
            abstract[v].append(c)
            v=86
        for k in range(7):
            if v>>k&1: planes[k]|=1<<c
    eq=frozenset((1<<a)|(1<<b) for group in abstract.values() for a,b in combinations(group,2))
    return tuple(planes),eq

@lru_cache(200000)
def delta(x,y):
    # The xor of equality relations matters only on cells not already erased.
    d=0
    for p,q in zip(x[0],y[0]): d|=p^q
    residual=[e for e in x[1]^y[1] if not e&d]
    if not residual: return (d,)
    pool=(d,)
    for e in residual:
        a=e&-e
        pool=minimal({r|b for r in pool for b in ((0,) if r&e else (a,e-a))})
    return pool

def classify(records,fixed,part,roots,start):
    selected=[c for j,c in enumerate(NEW) if not part>>j&1]
    erased=sum(1<<c for j,c in enumerate(NEW) if part>>j&1)
    offered=defaultdict(set)
    omitted=defaultdict(set)
    cache={}
    for i,obs in enumerate(records):
        for sig in obs:
            key,row=features(sig,selected,fixed)
            if i>=8 and key not in offered: continue
            if row not in cache: cache[row]=encode(row,fixed)
            x=cache[row]
            if i<8: offered[key].add((i,x))
            else: omitted[key].add(x)
        if cpu()-start>1480: raise TimeoutError
    f=Diagram()
    cross=false=0
    pairs=set()
    for key,options in offered.items():
        others=omitted.get(key)
        if not others: continue
        if cpu()-start>1480: raise TimeoutError
        for i,x in sorted(options):
            off=minimal({d for y in others for d in delta(x,y)})
            tie=minimal({d for j,y in options if i!=j for d in delta(x,y)})
            if (off,tie) in pairs: continue
            pairs.add((off,tie))
            shared=f.any(off)
            cross=f.combine('union',cross,shared)
            single=f.combine('diff',shared,f.any(tie))
            false=f.combine('union',false,single)
    expected=f.any([d&~erased for d in roots if not (d&sum(1<<c for c in selected))])
    assert expected==cross
    protected=f.combine('diff',cross,false)
    counts=[f.totals(r) for r in (cross,false,protected)]
    assert all(x==y+z for x,y,z in zip(*counts))
    model=f.export([cross,false])
    stats=dict(part=part,buckets=len(offered),pairs=len(pairs),allocated=len(f.nodes),
               reachable=len(model['nodes']),counts=counts)
    print(part,len(pairs),len(f.nodes),len(model['nodes']),list(map(sum,counts)),cpu()-start,flush=True)
    return stats,model

def main():
    start=cpu()
    p=load('inputs.json')
    text,wire,moves=p['text'],p['wire'],p['offers']+p['off']
    fixed=set(flat(wire))
    free=sorted(set(range(83))-fixed)
    data,_=forward(text,wire,moves,OLD,free)
    loss=load('loss.json')['cross']
    roots=[r[0] for r in loss['clauses']]
    out=dict(parts=[],models=[])
    totals=[[0]*55 for _ in range(3)]
    try:
        for part in range(8):
            stats,model=classify(data,fixed,part,roots,start)
            out['parts'].append(stats)
            out['models'].append(model)
            for k,counts in enumerate(stats['counts']):
                for j,v in enumerate(counts): totals[k][j+part.bit_count()]+=v
    except TimeoutError:
        out['status']='UNKNOWN'
    else:
        assert all(totals[0][j]+loss['totals'][54-j]==comb(54,j) for j in range(55))
        assert next(i for i,v in enumerate(totals[2]) if v)==len(load('ties.json')['best']['erase'])
        out.update(status='EXHAUSTED',totals=totals)
    out['cpu']=cpu()-start
    print(out['status'],list(map(sum,totals)),out['cpu'])
    import json
    if len(json.dumps(out))>=1000000:
        del out['models']
    save('classification.json',out)

if __name__=='__main__': main()
