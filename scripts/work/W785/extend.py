"""Minimum deletion keeping R with local single-change constraints."""
from collections import Counter, defaultdict
from functools import lru_cache
from itertools import combinations, product
from time import perf_counter

from gaps import test
from inputs import E, RE, W, conflicts, runs, save
from surgery import EDGES, components, linked, obligations

LATE = frozenset(e for e in EDGES if e[0]>=4)
BLOCK = components(LATE)
PARTS = sorted(set(BLOCK.values()),key=sorted)


def implied(labels):
    return {(p,a,q,b) for group in set(labels.values())
            for (p,a),(q,b) in combinations(sorted(group),2) if p!=q and a!=b}


def gap_list(edges,missing):
    lab = components(edges)
    eq = implied(lab)
    for p,a,q,b,n in runs(eq):
        u,v=a+n,b+n
        right=0
        while (p,u+1+right,q,v+1+right) in eq:
            right+=1
        if not right:
            continue
        e=(p,u,q,v)
        must = e in missing
        if not must:
            joined = components(edges|{e})
            must = any(linked(joined,m) for m in missing)
        d=test(p,u,q,v,n,right)
        same=W.iso(E[p][a:u+right+1],E[q][b:v+right+1])
        yield e,n,right,d,must,same


def fail(cut,needs):
    labels=components(LATE-cut)
    for span in needs:
        if all(linked(labels,e) for e in span):
            return span
    for (p,a,q,b),l,r,d,must,same in gap_list(LATE-cut,cut):
        if d>2 and (must or not same):
            return [(p,a+t,q,b+t) for t in range(-l,r+1)]
    return None


def routes():
    # Build every local separation by selecting a subset of optional links.
    options = {}
    for block in PARTS:
        edges={e for e in LATE if e[:2] in block}
        optional=sorted(edges-RE)
        options[block]=[]
        for n in range(1,len(optional)+1):
            for cut in combinations(optional,n):
                keep=components(edges-set(cut))
                if not any(linked(keep,e) for e in cut):
                    options[block].append(frozenset(cut))
    return options


def branch(needs,deadline):
    choices=routes()
    seen=set()
    found=set()
    best=10
    def visit(cut):
        nonlocal best
        if perf_counter()>=deadline:
            raise TimeoutError
        if len(cut)>best or cut in seen:
            return
        seen.add(cut)
        witness=fail(cut,needs)
        if witness is None:
            found.add(cut)
            best=min(best,len(cut))
            return
        # A larger cut must modify at least one component in this interval.
        if len(cut)==best:
            return
        more=set()
        for e in witness:
            for local in choices.get(BLOCK.get(e[:2]),[]):
                new=cut|local
                if len(new)>len(cut) and len(new)<=best:
                    more.add(new)
        for new in sorted(more,key=lambda s:(len(s),sorted(s))):
            visit(new)
    visit(frozenset())
    return Counter(map(len,seen)), {c for c in found if len(c)==best}


def partitions(seq):
    # Restricted growth strings.
    if not seq:
        yield {}
        return
    for prior in partitions(seq[:-1]):
        for i in range(max(prior.values(),default=-1)+2):
            yield {**prior,seq[-1]:i}


def partition_choices(block,needs):
    edges={e for e in LATE if e[:2] in block}
    out={}
    for part in partitions(sorted(block)):
        cut=frozenset(e for e in edges if part[e[:2]]!=part[e[2:]])
        if cut&RE or cut in out:
            continue
        lab=components(edges-cut)
        mask=0
        for i,span in enumerate(needs):
            if any(e[:2] in block and not linked(lab,e) for e in span):
                mask|=1<<i
        out[cut]=mask
    return list(out.items())


def independent(needs,bound,deadline):
    # Enumerate Cartesian products of partitions up to cost bound. The
    # suffix DP prunes only if even the cheapest completion is too costly.
    opts=[partition_choices(block,needs) for block in PARTS]
    opts=sorted([row for row in opts if len(row)>1],key=lambda row:-max(mask for cut,mask in row))
    full=(1<<len(needs))-1
    @lru_cache(maxsize=None)
    def lower(i,covered):
        if covered==full:
            return 0
        if i==len(opts):
            return 1000
        return min(len(local)+lower(i+1,covered|mask) for local,mask in opts[i])
    good=set()
    checked=Counter()
    def visit(i,cut,covered):
        if perf_counter()>=deadline:
            raise TimeoutError
        if len(cut)+lower(i,covered)>bound:
            return
        if i<len(opts):
            for local,mask in opts[i]:
                visit(i+1,cut|local,covered|mask)
            return
        checked[len(cut)]+=1
        assert covered==full
        direct=LATE-cut
        eq=implied(components(direct))
        assert not any(conflicts(E,r) for r in runs(eq))
        if all(d<=2 or (same and not must) for e,l,r,d,must,same in gap_list(direct,cut)):
            good.add(cut)
    visit(0,frozenset(),0)
    return checked,good


if __name__=="__main__":
    start=perf_counter()
    needs,parts,active=obligations()
    rgaps=list(gap_list(frozenset(RE&LATE),frozenset()))
    print("R",rgaps,flush=True)
    tested,solutions=branch(needs,start+120)
    dt=perf_counter()-start
    print("branch",tested,len(solutions),dt,flush=True)
    bound=min(map(len,solutions),default=10)
    checked,alt=independent(needs,bound,perf_counter()+120)
    assert solutions==alt
    data=[dict(remove=sorted(sol),gaps=list(gap_list(LATE-sol,sol))) for sol in sorted(solutions,key=sorted)]
    print("partitions",checked,len(alt),perf_counter()-start)
    print(data[:1])
    save("extend.json",dict(R=rgaps,bound=bound,branch=tested,checked=checked,
                            count=len(data),examples=data[:30],seconds=perf_counter()-start))
