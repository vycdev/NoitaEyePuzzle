"""Small proofs for all rearrangements. Check them with raw scalar sums."""
from itertools import combinations
import json
from math import comb
import period as P
import replay as R
import trial as T
import returns as U


def atoms(xs,k,b,r,S):
    L=len(k)
    total=sum(k)
    for panel,x in enumerate(xs):
        for i,j in U.pairs(x):
            start=i if r else j
            a,c=start%L,(j+1)%L
            turns=(j+1)//L-start//L
            lo,hi=(0,j-i-1) if r else (len(set(x[i+1:j])),)*2
            edge=tuple(sorted((a,c)))
            allowed={s for s in P.options(k)[abs(c-a)] if not P.conflict(
                b,lo,hi,turns*total+(s if a<c else -s),83,S)}
            yield (panel,i,j),edge,allowed


def conflict(rows):
    domains={}
    for _,edge,v in rows:
        domains[edge]=domains.get(edge,v)&v
        if not domains[edge]:
            return True
    if len(domains)==3:
        first,hyp,last=sorted(domains)
        return not any(x+y in domains[hyp] for x in domains[first] for y in domains[last])
    return False


def prune(rows):
    chosen=rows[:]
    for row in rows[::-1]:
        subset=[q for q in chosen if q!=row]
        if conflict(subset):
            chosen=subset
    assert conflict(chosen)
    return chosen


def find(xs,k,b,r,S):
    rows=list(atoms(xs,k,b,r,S))
    groups={}
    for row in rows:
        groups.setdefault(row[1],[]).append(row)
    choices=[prune(g) for g in groups.values() if conflict(g)]
    if not choices:
        for i,j,h in combinations(range(len(k)),3):
            g=sum([groups.get(p,[]) for p in [(i,j),(i,h),(j,h)]],[])
            if conflict(g):
                choices.append(prune(g))
    if choices:
        return min(choices,key=lambda w:(len(w),sum(t-s for (_,s,t),_,_ in w)))
    return []


def independent(w,xs,k,b,r,S):
    # Generate allowed shifts explicitly, using only gap and endpoint phase.
    n=len(k)
    D={}
    for (p,i,j),edge,allowed in w:
        x=xs[p]
        assert x[i]==x[j] and x[i] not in x[i+1:j]
        edge_rank=82*b
        if r:
            positions=range(83-(j-i),83) if b else range(j-i)
            length=j-i+1
        else:
            d=len(set(x[i+1:j]))
            positions=[82-d if b else d]
            length=1
        q,h=divmod(length,n)
        end=(j+1)%n
        wrap=end<h
        assert edge==tuple(sorted((end,(end-h)%n)))
        opts=set()
        for subset in combinations(k,h):
            z=sum(subset)
            if any((y-q*sum(k)-z)%83 in S for y in positions):
                opts.add(sum(k)-z if wrap else z)
        assert opts==allowed
        D[edge]=D.get(edge,opts)&opts
    if len(D)==3:
        a,c,d=sorted(D)
        assert not {t-s for t in D[c] for s in D[a]}&D[d]
    else:
        assert any(not v for v in D.values())
    return [[list(e),sorted(v)] for e,v in D.items()]


def main():
    report=[]
    for h,(key,e,r) in enumerate(T.menu(T.KEYS)):
        k=tuple(map(T.A.index,key))
        b=int(e=='back')
        xs=R.inputs()
        S=frozenset(U.SETS[2])
        w=find(xs,k,b,r,S)
        proof=independent(w,xs,k,b,r,S)
        print(h,[t for t,_,_ in w],proof)
        report.append(dict(events=[[t,edge,sorted(v)] for t,edge,v in w],intersection=proof))
    (T.DEST/'witness.json').write_text(json.dumps(report)+'\n')

if __name__=='__main__':
    main()
