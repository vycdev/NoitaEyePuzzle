"""Measure ambiguity of the inserted signs using positions alone."""
from time import perf_counter
from collections import Counter
import json
from scan import WORDS,OUT,PANELS,tokens,code
from replay import raw,spelling,pairset
from skip import eligible,blocks


def check_costs(x,z):
    chosen = set(z)
    ranks = {x[i] for i in z}
    collisions = [x[i] for i in range(z[0],z[-1]+1) if i not in chosen and x[i] in ranks]
    hist = Counter(x[z[0]:z[-1]+1])
    selected = Counter(x[i] for i in z)
    assert (len(collisions),len(set(collisions)))==(
        sum(hist[c]-k for c,k in selected.items()),sum(hist[c]>k for c,k in selected.items()))
    return len(collisions),len(set(collisions))


def minima(t,x,flush,reverse):
    slots = eligible(t)
    best = [1000,1000]
    witnesses = [None,None]
    count = 0
    bound = [1000,1000]
    full = [0]*83
    for i,c in enumerate(x):
        full[c] |= 1<<i
    def update(q,v,z):
        if v<best[q]:
            best[q] = v
            witnesses[q] = z[:]
    for seq in blocks(t,x):
        if len(set(x[i] for i in seq))!=len(set(t[i] for i in slots)):
            continue
        z = [-1]*len(t)
        for i,k in zip(slots,seq):
            z[i] = k
        if flush=='prefix' and z[0]!=0:
            continue
        fixed = {x[i] for i in seq}
        selected = sum(1<<i for i in seq)
        rank_mask = sum(full[c] for c in fixed)
        a,b = seq[0],len(x)-1 if flush=='suffix' else seq[-1]
        lower = ((1<<(b+1))-(1<<a))&rank_mask&~selected
        bound[0] = min(bound[0],bin(lower).count('1'))
        bound[1] = min(bound[1],sum(bool(lower&full[c]) for c in fixed))
        missing = [i for i,v in enumerate(z) if v<0]
        if reverse:
            missing.reverse()
        freq = Counter(x[i] for i in seq)
        weight = {}
        for end in range(seq[-1],len(x)):
            hist = Counter(x[z[0]:end+1])
            base = [hist[c]-k for c,k in freq.items()]
            weight[end] = sum(base),sum(q>0 for q in base),[hist[c]-1 for c in range(83)]
        candidates = {}
        for i in missing:
            lo = max([i]+[k+i-j for j,k in zip(slots,seq) if j<i])
            hi = min([len(x)-len(t)+i]+[k+i-j for j,k in zip(slots,seq) if j>i])
            if i==len(t)-1 and flush=='suffix':
                lo = len(x)-1
            candidates[i] = [p for p in range(lo,hi+1) if x[p] not in fixed]
        used = set()
        def visit(k,mask,extra,loss,mixed):
            nonlocal count
            if k==len(missing):
                count += 1
                if reverse:
                    update(0,loss,z)
                    update(1,mixed,z)
                else:
                    skip = ((1<<(z[-1]+1))-(1<<z[0])) & extra & ~mask
                    update(0,bin(skip).count('1'),z)
                    update(1,sum(bool(skip&full[c]) for c in fixed)+sum(bool(skip&full[c]) for c in used),z)
                return
            i = missing[k]
            for p in candidates[i]:
                if (i and z[i-1]>=p) or (i+1<len(t) and 0<=z[i+1]<=p):
                    continue
                c = x[p]
                if c in used:
                    continue
                z[i] = p
                used.add(c)
                if reverse:
                    w,b,increment = weight[z[-1]]
                    penalty = increment[c]
                    visit(k+1,0,0,(w if k==0 else loss)+penalty,(b if k==0 else mixed)+(penalty>0))
                else:
                    visit(k+1,mask|(1<<p),extra|full[c],0,0)
                used.remove(c)
                z[i] = -1
        visit(0,selected,rank_mask,0,0)
    for k,w in enumerate(witnesses):
        if w is not None:
            assert pairset(t)==pairset([x[i] for i in w]) and check_costs(x,w)[k]==best[k]
    return dict(count=count,lower=bound,best=best)


def main():
    start = perf_counter()
    for r in range(24):
        t = tokens(WORDS,r%2,r//2%2)
        seq = code(t)
        z = list(range(0,len(t)*2,2))
        x = [v for i,c in enumerate(seq) for v in (c,60+i%20)]
        assert check_costs(x,z)==(0,0)
        x[1] = seq[5]
        assert check_costs(x,z)==(1,1)
    y = raw()
    parts = json.loads((OUT/'skip.json').read_text())['table']
    results = {}
    for key,stats in parts.items():
        if not stats[2]:
            continue
        j = PANELS.index(key[3:])
        x = y[j][1:]
        m,s = map(int,key[:2])
        for flush in ['free','suffix' if j==5 else 'prefix']:
            a = minima(tokens(WORDS,m,s),x,flush,False)
            b = minima(spelling(WORDS,m,s),x,flush,True)
            assert a==b
            if flush=='free':
                assert a['count']==stats[2]
            results[key+'-'+flush] = a
            print(key,flush,a,flush=True)
    results['seconds'] = perf_counter()-start
    (OUT/'filler.json').write_text(json.dumps(results,indent=1)+'\n')

if __name__=='__main__':
    main()
