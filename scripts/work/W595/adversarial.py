"""Exact controls for common lengths, common stocks, pair pruning and partition search."""
from itertools import product, permutations, combinations
from functools import lru_cache
import random
from words import literal
from solve import exact
from common import *

def stock_words():
    # Literal shuffled-block prefixes, independently indexed by consumed multiset.
    @lru_cache(None)
    def prefixes(remaining,n):
        if not n:return {()}
        if not remaining:remaining=(0,0,1,1,2,2)
        out=set()
        for order in set(permutations(remaining)):
            if n<=len(order):out.add(order[:n])
            else:out.update(order+tail for tail in prefixes((),n-len(order)))
        return out
    keys=[v for v in product(range(3),repeat=3) if sum(v)<6]
    domains=Counter()
    for i,counts in enumerate(keys):
        remain=tuple(a for a,n in enumerate(counts) for _ in range(2-n))
        for n in range(9):
            for w in prefixes(remain,n):domains[w]|=1<<i
    return keys,domains

def paired():
    keys,domains=stock_words()
    tiny=literal(3,2)
    pairs=literal(2,2)
    frequencies=Counter()
    example={}
    signatures={}
    bad={}
    for n in range(9):
        for w in product(range(3),repeat=n):
            d=domains[w]
            phase=0
            occupied=[]
            for cut in range(6):
                h=6-cut
                ok=all(max(Counter(w[j:j+6]).values())<=2 for j in range(h,n,6))
                v=tuple(w[:h].count(a) for a in range(3))
                ok=ok and max(v)<=2
                occupied.append(v if ok else ())
                if ok:phase|=1<<cut
                for i,skipped in enumerate(keys):
                    if sum(skipped)!=cut:continue
                    assert bool(d>>i&1)==(ok and all(x+y<=2 for x,y in zip(skipped,v)))
            assert phase==tiny[w]
            frequencies[d]+=1
            if d not in example:example[d]=(w,phase,occupied)
            subs=[pairs[tuple(int(x==j) for x in w if x in (i,j))] for i,j in combinations(range(3),2)]
            if set(w)==set(range(3)):
                if not phase and all(subs):bad.setdefault('free',w)
                if not phase&1 and all(s&1 for s in subs):bad.setdefault('zero',w)
                signatures.setdefault((phase,subs[0]),w)
    counts=Counter()
    witnesses={}
    for a,(u,p,first) in example.items():
        for b,(v,q,other) in example.items():
            same=any(c and e and sum(map(max,zip(c,e)))<=6-s
                     for s,(c,e) in enumerate(zip(first,other)))
            assert same==bool(a&b)
            key=''.join(str(int(x)) for x in (bool(p and q),bool(p&q),same))
            counts[key]+=frequencies[a]*frequencies[b]
            witnesses.setdefault(key,[u,v])
    assert sum(counts.values())==9841**2
    for (p,a),u in signatures.items():
        for (q,b),v in signatures.items():
            if p&q and not a&b:
                bad.setdefault('common_projection',[u,v,p,q,a,b])
    return dict(domains=len(frequencies),counts=counts,examples=witnesses,counterexamples=bad)

def partitions6(left,slots):
    if not left:
        if not slots:yield []
        return
    if not slots:return
    for n in (1,2,3):
        for tail in combinations(left[1:],n-1):
            row=(left[0],)+tail
            for other in partitions6([a for a in left if a not in row],slots-1):
                yield [row]+other

def six():
    tables={k:literal(k,2) for k in (1,2,3)}
    partitions={k:list(partitions6(list(range(6)),k)) for k in (2,3)}
    out=Counter()
    traps=Counter()
    seed=595333
    rng=random.Random(seed)
    for i in range(144):
        n=2+i%2
        if i%6<2:
            # Positive shuffled inventory, no assumed key passed to the solver.
            alphabet=list(range(6))
            rng.shuffle(alphabet)
            bodies=[]
            for b in range(4):
                first=alphabet[:3]*2
                second=alphabet[3:]*2
                rng.shuffle(first)
                rng.shuffle(second)
                bodies.append(first[:4]+second[:4])
        elif i%6<4:
            # Too many compulsory singleton signs for the chosen slots.
            bodies=[[a]*5+[(a+1)%6,(a+2)%6,(a+3)%6] for a in range(n)]
        else:
            bodies=[[rng.randrange(6) for _ in range(8)] for _ in range(4)]
        candidates={}
        for k in (1,2,3):
            for row in combinations(range(6),k):
                candidates[row]=[tables[k][tuple(row.index(x) for x in b if x in row)] for b in bodies]
        results=[]
        for f in (0,1):
            legal={r for r,l in candidates.items() if all(l if f else [s&1 for s in l])}
            raw=menu(bodies,f,6,3)
            assert {tuple(sorted(labels(c))) for c in raw}==legal
            ways=sum(all(r in legal for r in p) for p in partitions[n])
            check=exact(bodies,f,6,n,3)
            assert check['status']==('SAT' if ways else 'UNSAT')
            if ways:verify(bodies,check['cover'],f,6,n,3)
            if i%6<2:assert ways
            if 2<=i%6<4:assert not ways
            results.append(int(ways>0))
            if not ways and any(all(all(pair in legal for pair in combinations(r,2)) for r in p)
                                 for p in partitions[n]):traps[f]+=1
        out[''.join(map(str,results))]+=1
    return dict(seed=seed,cases=144,counts=out,pair_only_false=traps)

if __name__=='__main__':
    t=time.monotonic()
    a=paired()
    print(a,flush=True)
    b=six()
    print(b,flush=True)
    save('adversarial',dict(paired=a,six=b,seconds=time.monotonic()-t))
