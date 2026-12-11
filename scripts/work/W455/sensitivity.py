"""Outer bounds and full panel-order enumeration. No p-value optimization."""
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import combinations, permutations
from time import perf_counter
import screen as sc
from replay import position_law, tail


def unordered(r):
    return tuple(sorted((r.x,r.y)))


def bound(data):
    grouped = defaultdict(list)
    for r in data:
        if r.x!=r.y:
            grouped[unordered(r)].append(r)
    count = Counter(len(g) for g in grouped.values())
    feasible = []
    for xy,group in grouped.items():
        if len(group)>=4:
            for t in combinations(group,4):
                if len({s for r in t for s in r.edge})==8:
                    feasible.append(dict(pair=xy,edges=[r.edge for r in t]))
    return dict(hist=dict(count),max_count=max(count),four_disjoint=feasible)


def split_proof(rr,upper):
    # A four-edge type needs exactly one training edge. Every window
    # containing that edge must either stay out of training, contribute
    # multiple edges, or force a more frequent competitor.
    proofs = []
    for case in upper['four_disjoint']:
        p = case['pair']
        assert sum(unordered(r)==p for r in sc.unique(rr))==4
        for w in sorted({r.w for r in rr if unordered(r)==p}):
            labels = Counter((r.x,r.y) for r in rr if r.w==w and r.x!=r.y)
            n = sum(m for pair,m in labels.items() if tuple(sorted(pair))==p)
            blockers = [pair for pair,m in labels.items() if m>=2 and tuple(sorted(pair))!=p]
            assert n>1 or blockers
            proofs.append(dict(pair=p,w=w,contributed=n,stronger_if_single=blockers if n==1 else []))
    return proofs


def orders(rr):
    tr,te = sc.split(rr,True)
    panels = sorted({s[0] for r in rr for s in r.edge})
    assert len(panels)==7
    hist,learned = Counter(),Counter()
    for seq in permutations(panels):
        rank = {p:i for i,p in enumerate(seq)}

        def orient(r):
            return (r.x,r.y) if rank[r.a[0]]<rank[r.b[0]] else (r.y,r.x)

        counts = Counter(orient(r) for r in tr if r.x!=r.y)
        pair = min(counts,key=lambda p:(-counts[p],p))
        learned[pair]+=1
        hits = [r for r in te if orient(r)==pair]
        wrong = sum(orient(r)[0]==pair[0] and orient(r)!=pair for r in te)
        hist[len(hits),wrong,bool(sc.witness(hits))]+=1
    available = Counter(unordered(r) for r in tr)
    candidates = Counter(unordered(r) for r in te if unordered(r) in available)
    return dict(total=sum(hist.values()),by_hits_wrong_support=[[*k,v] for k,v in sorted(hist.items())],
                learned=[[*k,v] for k,v in sorted(learned.items())],
                potential=[[*k,v] for k,v in sorted(candidates.items())])


def cuts(rr,layout):
    # A single identity makes the exact upper tail either one or the early
    # fraction in the identity's window. Check every possible prefix length.
    only, = [r for r in rr if r.x==r.y]
    n = layout[only.w-1][-1]
    fractions = sorted({Fraction(j,m) for *_,m in layout for j in range(m+1)})
    laws = []
    for f in fractions:
        sample = [r._replace(last=r.k>=int(f*layout[r.w-1][-1])) for r in rr]
        p = tail(position_law(sc.blocks(sample)),sc.position(sample)[1][0])
        assert p==(Fraction(int(f*n),n) if int(f*n)>only.k else 1)
        laws.append((p,f))
    p,f = min(laws)
    return dict(cuts=len(laws),minimum=str(p),first_cut=str(f))


def main():
    start = perf_counter()
    v,layouts = sc.inputs()
    out = {}
    for key,layout in layouts.items():
        rr = sc.rows(v,layout)
        distinct = sc.unique(rr)
        out[key] = dict(undirected=bound(distinct),orders=orders(rr),cuts=cuts(distinct,layout))
        out[key]['split_proof']=split_proof(rr,out[key]['undirected'])
        print(key,out[key])
    sc.save('sensitivity.json',out,start)


if __name__=='__main__':
    main()
