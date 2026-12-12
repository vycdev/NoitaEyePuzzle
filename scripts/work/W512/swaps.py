"""Transpositions at unchanged physical clocks. Local decision threshold two."""
from itertools import product, permutations, combinations
from collections import Counter
import json
from time import perf_counter
from price import OUT, atlas, shape
from gaps import graph, merge, wheel, verify


def moves(w,far):
    identity=list(range(w))
    for i,j in combinations(range(w),2):
        if not far and j!=i+1:
            continue
        x=identity.copy()
        x[i],x[j]=x[j],x[i]
        for skip in [-1]+list(identity):
            yield [(i,j)],skip,[(a,b) for a,b in enumerate(x) if a!=skip]
        if not far:
            for t in range(w-1):
                if t==i or t<i-1:
                    continue  # double undo or duplicate commuting order
                y=x.copy()
                y[t],y[t+1]=y[t+1],y[t]
                yield [(i,j),(t,t+1)],-1,list(enumerate(y))


def tiny():
    counts=Counter()
    for s in sorted(set(shape(seq) for seq in product(range(4),repeat=4))):
        k=max(s)+1
        sets={}
        for p in range(17):
            W=list(wheel(p,4,7))
            vals=[tuple(W[i].index(x[v]) for i,v in enumerate(s)) for x in permutations(range(7),k)]
            for order in permutations(range(4)):
                for w in (3,4):
                    key=(p,order[:w])
                    sets[key]={tuple(v[i] for i in order[:w]) for v in vals}
        menus={tuple(z) for far in [False,True] for _,_,z in moves(4,far)}
        for p,q in product(range(17),repeat=2):
            l,r=list(wheel(p,4,7)),list(wheel(q,4,7))
            for z in menus:
                a,b=zip(*z)
                actual=not sets[p,a].isdisjoint(sets[q,b])
                edges=[(s[i],k+s[j],r[j][0]-l[i][0]) for i,j in z]
                sol=graph(edges,k,7,counts)
                assert bool(sol)==actual
                if sol:
                    verify(s,k,l,r,sol,z)
                counts['tiny']+=1
    return counts


def search(s,a,b,fixed,far,stats):
    w,k=len(s),max(s)+1
    table=[]
    for p in range(17):
        q=(p+b-a)%17
        record=dict(p=p,q=q,before=fixed[p]['cost'],after=fixed[p]['cost'])
        table.append(record)
        if record['before']<2:
            continue
        L,H=list(wheel(p,w,83)),list(wheel(q,w,83))
        for swaps,skip,pairs in moves(w,far):
            price=len(swaps)+(skip>=0)
            if price>=record['after']:
                continue
            edges=[(s[i],k+s[j],H[j][0]-L[i][0]) for i,j in pairs]
            sol=graph(edges,k,83,stats)
            check=[(s[i],k+s[j],L[i].index(0)-H[j].index(0)) for i,j in pairs]
            assert bool(sol)==merge(check,k,83)
            if sol:
                x,y=verify(s,k,L,H,sol,pairs)
                for i,j in swaps:
                    y[i],y[j]=y[j],y[i]
                assert all(x[i]==y[i] or i==skip for i in range(w))
                record.update(after=price,swaps=swaps,skip=skip,witness=sol)
    for r in table:
        if r['after']>2:
            r['after']=None
    return table


def main():
    start=perf_counter()
    report={'tiny':tiny()}
    print(report,perf_counter()-start,flush=True)
    stats=Counter()
    legs=iter(atlas())
    for row in json.loads((OUT/'prices.json').read_text()):
        pid,m,a,x=next(legs)
        _,n,b,y=next(legs)
        assert row['id']==pid
        report[pid]={}
        for far in [False,True]:
            table=search(shape(x),a,b,row['cells'],far,stats)
            report[pid]['far' if far else 'adjacent']=table
            passes=[r['after'] for r in table if r['after'] is not None]
            print(pid,far,len(passes),min(passes,default=None),round(perf_counter()-start,3),flush=True)
            if passes:
                break
    report.update(stats=stats,seconds=perf_counter()-start)
    print(stats,report['seconds'])
    (OUT/'swaps.json').write_text(json.dumps(report,separators=(',',':'))+'\n')


if __name__=='__main__':
    main()
