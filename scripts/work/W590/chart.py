"""Circular-interval capacity bounds. Does not construct a relabelling or a key."""
from bounds import TRIPLES, BANKS
from trial import *
from collections import Counter
import itertools as it


def ceil(n,d):
    return -(-n//d)


def groups(wires):
    g = [Counter() for _ in range(6)]
    for w in wires:
        for i,x in enumerate(w):
            g[i%100%7%6][x]+=1
    return g


def subsets(g):
    return {f:sorted(sum((g[i] for i in f),Counter()).values(),reverse=True)
            for s in range(1,len(g)+1) for f in map(frozenset,it.combinations(range(len(g)),s))}


def excess(rows,k,budget,audit):
    # Each row has capacity at least k. Spend the remaining total capacity on
    # the biggest marginal gains, even if they require inconsistent gaps.
    pool = [c for row in rows for c in row[k:]]
    v = sum(sorted(pool,reverse=True)[budget:])
    if audit:
        # Count uncovered levels above any possible set of chosen labels.
        levels = Counter(pool)
        partial = total = 0
        for j in range(max(levels,default=0),0,-1):
            partial+=levels[j]
            total+=max(0,partial-budget)
        assert v==total
    return v


def evaluate(g,m,ks,offsets,audit=False):
    h = len(g)
    freq = subsets(g)
    orders = [(0,)+tail for tail in it.permutations(range(1,h)) if tail[0]<tail[-1]]
    fixed = tuple(sorted(range(h),key=offsets.__getitem__))
    out = []
    for order in orders+[fixed]:
        need = max(map(len,g))
        best=[0]*len(ks)
        for s in range(1,h+1):
            sets = [frozenset((order*2)[i:i+s]) for i in range(h)]
            rows = [freq[f] for f in sets]
            if order is fixed:
                starts=[offsets[i] for i in order]
                more=starts+[m+x for x in starts]
                spans=[more[i+s-1]-more[i] for i in range(h)]
                assert sum(spans)==(s-1)*m
                need=max(need,max(len(x)-u for x,u in zip(rows,spans)))
                for j,k in enumerate(ks):
                    v=sum(sum(x[k+u:]) for x,u in zip(rows,spans))
                    if audit:
                        # Direct union of actual arcs can only tighten this.
                        for f,u in zip(sets,spans):
                            assert len({(offsets[i]+z)%m for i in f for z in range(k)})<=k+u
                    best[j]=max(best[j],ceil(v,s))
            else:
                need=max(need,ceil(sum(map(len,rows))-(s-1)*m,h))
                for j,k in enumerate(ks):
                    best[j]=max(best[j],ceil(excess(rows,k,(s-1)*m,audit),s))
        out.append([need]+best)
    single=[max(map(len,g))]+[sum(sum(freq[frozenset([i])][k:]) for i in range(h)) for k in ks]
    res=[single,list(map(min,zip(*out[:-1]))),out[-1]]
    for a,b,c in zip(*res):
        assert a<=b<=c
    return res


def tiny():
    # m=5, h=3, one nonempty subset of labels per phase. Independently
    # enumerate all charts and offsets, using multiplicities 1 and 2.
    count=0
    m=5
    ks=[1,2,3,4,5]
    for i in range(12):
        gen=rng('chart',i)
        g=[Counter(gen.choices(range(m),k=7)) for _ in range(3)]
        offsets=gen.sample(range(m),3)
        lower=evaluate(g,m,ks,offsets,True)
        free=[100]*m
        known=[100]*m
        for chart in it.permutations(range(m)):
            for dif in it.product(range(m),repeat=2):
                start=(0,)+dif
                loss=[sum(v for z,row in zip(start,g) for x,v in row.items()
                          if (chart[x]-z)%m>=k) for k in ks]
                free=list(map(min,zip(free,loss)))
                if list(dif)==[(x-offsets[0])%m for x in offsets[1:]]:
                    known=list(map(min,zip(known,loss)))
                count+=1
        for row,v in zip(lower[1:],(free,known)):
            assert row[0]<=1+v.index(0) and all(a<=b for a,b in zip(row[1:],v))
    return count


def main():
    start=time.perf_counter()
    count=tiny()
    assert BANKS['L']=={x%83 for x in range(-15,30)}
    assert SHIFT[0]==SHIFT[6]
    wires=load()[2]
    allsets=[wires]+[[wires[i] for i in ids] for ids in TRIPLES]
    tab=[]
    for packet in allsets:
        g=groups(packet)
        for i,c in enumerate(g):
            assert c==Counter(v for w in packet for start in range(0,len(w),100)
                              for t,v in enumerate(w[start:start+100]) if 'ENDGAME'[t%7]=='ENDGAM'[i])
        tab.append(evaluate(g,83,[30,45],SHIFT[:6],True))
    for j in range(4):
        gen=rng('relabel',j)
        chart=gen.sample(range(83),83)
        w=[[chart[(gen.randrange(30)+SHIFT[t%100%7])%83] for t in range(n)] for n in SIZES]
        assert evaluate(groups(w),83,[30,45],SHIFT[:6])[-1][1:]==[0,0]
    best=[list(map(min,zip(*r))) for r in zip(*tab[1:])]
    result=dict(toy=count,all=tab[0],triple=best,seconds=time.perf_counter()-start)
    print(result)
    (OUT/'chart.json').write_text(json.dumps(result,indent=1)+'\n')


if __name__=='__main__':
    main()
