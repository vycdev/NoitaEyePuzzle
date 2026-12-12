"""Finite equal-length Levenshtein screen, two independent graph checks."""
from itertools import product, permutations
from time import perf_counter
from collections import Counter
import json
from price import OUT, atlas, offsets, shape
from wheelcheck import wheel
from conflicts import run


def graph(edges,k,n,stats):
    adj=[[] for _ in range(2*k)]
    for u,v,d in edges:
        adj[u].append((v,d))
        adj[v].append((u,-d))
    seen={}
    chunks=[]
    for root in range(2*k):
        if root in seen:
            continue
        chunk=[root]
        seen[root]=0
        sites=(set(),set())
        for u in chunk:
            h=sites[u//k]
            if seen[u] in h:
                stats['duplicate']+=1
                return
            h.add(seen[u])
            for v,d in adj[u]:
                target=(seen[u]+d)%n
                if v not in seen:
                    seen[v]=target
                    chunk.append(v)
                elif seen[v]!=target:
                    stats['cycle']+=1
                    return
        chunks.append(chunk)
    chunks.sort(key=len,reverse=True)
    used=[set(),set()]
    out=[None]*(2*k)

    def pack(i):
        if i==len(chunks):
            return True
        chunk=chunks[i]
        for shift in range(n if i else 1):
            if any((seen[u]+shift)%n in used[u//k] for u in chunk):
                continue
            for u in chunk:
                out[u]=(seen[u]+shift)%n
                used[u//k].add(out[u])
            if pack(i+1):
                return True
            stats['backtrack']+=1
            for u in chunk:
                used[u//k].remove(out[u])
        return False

    if pack(0):
        stats['sat']+=1
        return out
    stats['packing_failure']+=1


def merge(edges,k,n):
    # Reversed edges, incremental fusion in the opposite coordinate gauge.
    groups=[{u:0} for u in range(2*k)]
    for u,v,d in reversed(edges):
        a,b=groups[u],groups[v]
        shift=(b[v]-a[u]-d)%n
        if a is b:
            if shift:
                return False
            continue
        for t,r in a.items():
            b[t]=(r+shift)%n
            groups[t]=b
        if len({(t//k,r) for t,r in b.items()})!=len(b):
            return False
    return True


def distance(x,y):
    last=list(range(len(y)+1))
    for i,a in enumerate(x):
        row=[i+1]
        for j,b in enumerate(y):
            row.append(min(row[-1]+1,last[j+1]+1,last[j]+(a!=b)))
        last=row
    return last[-1]


def verify(s,k,L,H,wit,alignment):
    x=[L[i].index(wit[c]) for i,c in enumerate(s)]
    y=[H[i].index(wit[k+c]) for i,c in enumerate(s)]
    assert len(set(wit[:k]))==len(set(wit[k:]))==k
    assert all(x[i]==y[j] for i,j in alignment)
    assert all(L[i][x[i]]==wit[c] and H[i][y[i]]==wit[k+c] for i,c in enumerate(s))
    return x,y


def omissions(w,i,j):
    return [(u,v) for u,v in zip([a for a in range(w) if a!=i],[b for b in range(w) if b!=j])]


def tiny():
    start=perf_counter()
    stats=Counter()
    for s in sorted(set(shape(t) for t in product(range(4),repeat=4))):
        k=max(s)+1
        # Independently tabulate sets of input triples on either leg.
        sets={}
        for p,i in product(range(17),range(4)):
            W=list(wheel(p,4,7))
            sets[p,i]={tuple(W[t].index(X[c]) for t,c in enumerate(s) if t!=i)
                       for X in permutations(range(7),k)}
        for p,q in product(range(17),repeat=2):
            L,H=list(wheel(p,4,7)),list(wheel(q,4,7))
            for i,j in product(range(4),repeat=2):
                align=omissions(4,i,j)
                edges=[(s[a],s[b]+k,H[b][0]-L[a][0]) for a,b in align]
                sol=graph(edges,k,7,stats)
                assert bool(sol)==(not sets[p,i].isdisjoint(sets[q,j]))
                if sol:
                    verify(s,k,L,H,sol,align)
                    assert merge(edges,k,7)
                stats['checks']+=1
    print(stats,perf_counter()-start,flush=True)
    return dict(stats=stats,seconds=perf_counter()-start)


def scan(s,p,q,all_gaps,stats,allow_one=False):
    w,k=len(s),max(s)+1
    U,V=offsets(w)[p],offsets(w)[q]
    L,H=list(wheel(p,w,83)),list(wheel(q,w,83))
    result=dict(count=0,internal=0)
    for i,j in product(range(w),repeat=2):
        align=omissions(w,i,j)
        if allow_one:
            choices=range(w-1)
        else:
            choices=[-1]
        for sub in choices:
            keep=align if sub<0 else align[:sub]+align[sub+1:]
            edges=[(s[a],s[b]+k,V[b]-U[a]) for a,b in keep]
            sol=graph(edges,k,83,stats)
            # Generate matched coordinates again from a shift on a single
            # surviving index, reading offsets from rotating lists.
            check=[]
            for a in range(w):
                if a==i:
                    continue
                rank=a-int(a>i)
                b=rank+int(rank>=j)
                if rank!=sub:
                    check.append((s[a],s[b]+k,L[a].index(0)-H[b].index(0)))
            if sol is None:
                # A failed merge proves impossibility independently.
                assert not merge(check,k,83)
                continue
            assert merge(check,k,83)
            x,y=verify(s,k,L,H,sol,keep)
            if result['count']==0:
                dist=distance(x,y)
                assert dist<=2+int(allow_one)
                result.update(first=[i,j,sub],witness=sol,distance=dist)
            result['count']+=1
            result['internal']+=int(0<i<w-1 and 0<j<w-1)
            if not all_gaps:
                return result
    return result


def main():
    report={'tiny':tiny()}
    start=perf_counter()
    fixed=json.loads((OUT/'prices.json').read_text())
    resets=json.loads((OUT/'resets.json').read_text())['pairs']
    legs=iter(atlas())
    mats={}
    stats=Counter()
    for row in fixed:
        pid,m,a,x=next(legs)
        _,n,b,y=next(legs)
        s=shape(x)
        assert row['id']==pid
        best=row['cells'][row['best']]['cost']
        matrix=[[c<=2 for c in r] for r in resets[pid]['origin_costs']]
        data={}
        for p,q in product(range(17),repeat=2):
            u,v=(p-a)%17,(q-b)%17
            if best<=2 and matrix[u][v]:
                continue
            res=scan(s,p,q,best>2,stats)
            if res['count']:
                matrix[u][v]=True
            data[p,q]=res
        mats[pid]=matrix
        pair=dict(before=best,after=best,origin_pass=sum(map(sum,matrix)),tested=len(data))
        if best>2:
            actual=[data[p,(p+b-a)%17] for p in range(17)]
            pair.update(phase_pass=sum(r['count']>0 for r in actual),
                        total=sum(r['count'] for r in actual),
                        internal=sum(r['internal'] for r in actual),
                        interior_phases=sum(r['internal']>0 for r in actual),
                        all_phase_pass=sum(r['count']>0 for r in data.values()),
                        equal_pass=sum(data[p,p]['count']>0 for p in range(17)))
            if pair['phase_pass']:
                pair['after']=2
            elif best==4:
                for p in range(17):
                    q=(p+b-a)%17
                    extra=scan(s,p,q,False,stats,True)
                    if extra['count']:
                        pair.update(extra=[p,extra],after=3)
                        break
        print(pid,pair,round(perf_counter()-start,3),flush=True)
        pair['tested_cells']={f'{p},{q}':r for (p,q),r in data.items() if r['count']}
        report[pid]=pair
    report.update(stats=stats,seconds=perf_counter()-start)
    print(stats,report['seconds'],flush=True)
    (OUT/'gaps.json').write_text(json.dumps(report,separators=(',',':'))+'\n')
    run(mats,'gap_conflicts')


if __name__=='__main__':
    main()
