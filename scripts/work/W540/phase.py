"""Enumerate relative phase choices by indexed joins and independent bitsets."""
from collections import Counter, defaultdict
from itertools import product,combinations
import time
import json
from .gaps import WORDS, ORDER, Domain, bits
from .screen import OUT, eyes
from .replay import physical, windows

PHASE = list(product((1,-1),range(3)))


def cert(bodies):
    block = [w for p,w in windows(bodies,9)]
    first = Counter((w[0],w[4],w[6]) for w in block)
    second = Counter((w[0],w[1],w[6]) for w in block if w[1]==w[7])
    return [len(block),sum(second.values()),len(first),len(second),
            sum(first[t]*c for t,c in second.items())]


def build(bodies,strict):
    # Independent extraction, endpoints inclusive in the traversal direction.
    candidates = []
    for word in WORDS:
        pos = []
        for n,b in bodies.items():
            for a in range(len(b)):
                for d in (-1,1):
                    end = a+d*(len(word)-1)
                    if 0<=end<len(b):
                        x = tuple(b[a+d*i] for i in range(len(word)))
                        if all((x[i]==x[j]) if word[i]==word[j] and (j-i)%3==0
                               else (not strict or x[i]!=x[j])
                               for i,j in combinations(range(len(word)),2)):
                            pos.append((n,d,min(a,end),max(a,end),x))
        index = defaultdict(list)
        for rec in pos:
            for i,y in enumerate(rec[-1]):
                index[i,y].append(rec)
        candidates.append((pos,index))
    return candidates


def search(pool,settings,strict,disjoint,ordered):
    tags = [[(c,(u*j+v)%3) for j,c in enumerate(w)] for w,(u,v) in zip(WORDS,settings)]
    def visit(i,chosen,bound):
        if i==len(ORDER):
            return True
        j = ORDER[i]
        t = tags[j]
        allrows,ix = pool[j]
        rr = min([allrows]+[ix[k,bound[c]] for k,c in enumerate(t) if c in bound],key=len)
        for n,d,a,b,x in rr:
            if any(bound[c]!=v for c,v in zip(t,x) if c in bound):
                continue
            if disjoint and any(n==m and a<=e and b>=s for h,m,f,s,e in chosen):
                continue
            if ordered and any(n!=m or d!=f or (j-h)*(a-s)*d<=0 for h,m,f,s,e in chosen):
                continue
            nxt = {**bound,**dict(zip(t,x))}
            if strict and len(set(nxt.values()))!=len(nxt):
                continue
            if visit(i+1,chosen+[(j,n,d,a,b)],nxt):
                return True
        return False
    return visit(0,[],{})


def accelerated(bodies,settings):
    ds = []
    for j,w in enumerate(WORDS):
        variants = [(i,[(c,(p+k*d)%3) for k,c in enumerate(w)])
                    for i,(d,p) in enumerate(PHASE if j else PHASE[:1])]
        ds.append(Domain(j,bodies,True,variants))
    # Evaluate position restrictions using precomputed endpoint masks.
    adjacent = {}
    for i,j in combinations(ORDER,2):
        here = {}
        for n,a,d,s,w,k in ds[i].items:
            here.setdefault((n,a,d),0)
        bypanel = defaultdict(list)
        for x,(n,a,d,s,w,k) in enumerate(ds[j].items):
            bypanel[n,d].append((a,x))
        for n,a,d in here:
            here[n,a,d] = sum(1<<x for b,x in bypanel[n,d] if (j-i)*(b-a)*d>0)
        adjacent[i,j] = [(m,m & here[item[:3]]) for item in ds[i].items
                          for m in [ds[j].compatible(item,True)]]
    def visit(todo,mask,ordered):
        if len(todo)==1:
            return bool(mask[todo[0]])
        i = todo[0]
        for x in bits(mask[i]):
            nxt = {j:mask[j]&adjacent[i,j][x][ordered] for j in todo[1:]}
            if all(nxt.values()) and visit(todo[1:],nxt,ordered):
                return True
        return False
    for setting in settings:
        mask = {j:ds[j].edges[PHASE.index(k)] for j,k in enumerate(setting)}
        yield [visit(ORDER,mask,o) for o in (0,1)]


def main():
    b,_ = eyes()
    out = {'cert':cert(b)}
    print(out,flush=True)
    toy = dict(a=[66,1,2,3,4,5,6,7,8,9],b=[66,1,5,10,11,12,13,7,5,14])
    assert cert(toy)[-1]>0
    toy['b'][8]=15
    assert cert(toy)[-1]==0
    pools = [build(b,m) for m in [False,True]]
    prev = json.loads((OUT/'gaps.json').read_text())
    for strict,pool in enumerate(pools):
        feasible = []
        for choice in product('LR',repeat=5):
            setting = [(1,0) if k=='L' else (-1,(len(w)-1)%3) for k,w in zip(choice,WORDS)]
            if search(pool,setting,strict,strict,False):
                feasible.append(''.join(choice))
                if not strict:
                    out['forward_disjoint'] = search(pool,setting,False,True,False)
        assert feasible==prev[str(bool(strict))]['feasible']
    settings = [((1,0),)+r for r in product(PHASE,repeat=4)]
    fast = list(accelerated(physical()[0],settings))
    print('fast',Counter(map(tuple,fast)),flush=True)
    for k,res in zip(settings,fast):
        assert res==[search(pools[1],k,True,True,o) for o in (0,1)]
    out['feasible'] = [[PHASE.index(t) for t in s] for s,r in zip(settings,fast) if r[0]]
    out['ordered'] = [[PHASE.index(t) for t in s] for s,r in zip(settings,fast) if r[1]]
    (OUT/'phase.json').write_text(json.dumps(out)+'\n')
    print(out['forward_disjoint'],len(out['feasible']),len(out['ordered']))


if __name__=='__main__':
    start = time.perf_counter()
    main()
    print(time.perf_counter()-start)
