"""Rescan for the necessary two-swap pattern without assuming any copy coordinates."""
from collections import Counter, defaultdict
from itertools import combinations
import json
from time import perf_counter

from inputs import CELLS,E,L,OUT,TMP,W,save


def changed(left,right,x):
    if x not in left or x not in right or left[x]==right[x]:
        return False
    return any(len({left[x],right[x],left[z],right[z]})==4 for z in left.keys() & right.keys())


def lags(rows):
    by_lag=defaultdict(list)
    for p,r in enumerate(rows):
        for d in range(1,6):
            by_lag[d].extend((p,i) for i in range(29,len(r)-5) if r[i]==r[i+d])
    hits=set()
    for block in by_lag.values():
        for (p,a),(q,b) in combinations(block,2):
            if p==q or a==b:
                continue
            x,y=rows[p],rows[q]
            u,v=x[a],y[b]
            l,m=x[a-29:a],y[b-29:b]
            if u not in l and v not in m:
                continue
            if not W.iso(l,m):
                continue
            r,s=x[a+1:a+6],y[b+1:b+6]
            if not W.iso(r,s):
                continue
            if changed(dict(zip(l,m)),dict(zip(r,s)),u) or changed(dict(zip(m,l)),dict(zip(s,r)),v):
                hits.add((p,a+1,q,b+1))
    return hits


def pattern(s):
    first={}
    return bytes(first.setdefault(x,i) for i,x in enumerate(s))


def alternate(rows):
    # Matching first-occurrence codes guarantee bijections. A second shared
    # source label is witnessed by comparing all left/right position pairs.
    groups=defaultdict(list)
    for p,row in enumerate(rows):
        for c in range(29,len(row)-5):
            r=row[c+1:c+6]
            if row[c] in r:
                left=row[c-29:c]
                mask=sum(1<<j for j,g in enumerate(r) if g==row[c])
                groups[pattern(left),pattern(r)].append((p,c,mask,row[c-29:c+6]))
    def witness(x,y):
        if x[29] not in x[:29]:
            return False
        j=x.index(x[29])
        if y[j]==y[29]:
            return False
        for k in range(30,35):
            if x[k] in x[:29]:
                i=x.index(x[k])
                if len({y[i],y[k],y[29],y[j]})==4:
                    return True
        return False
    hits=set()
    for group in groups.values():
        for (p,a,m,x),(q,b,n,y) in combinations(group,2):
            if p!=q and a!=b and m&n and (witness(x,y) or witness(y,x)):
                hits.add((p,a+1,q,b+1))
    return hits


def split(blob):
    rows=[]
    for n in L:
        rows.append(blob[:n])
        blob=blob[n:]
    assert not blob
    return rows


def one(rows,hits,tx=None):
    peaks=lags(rows)
    assert peaks==alternate(rows)
    diagonals={(p,q,b-a) for p,a,q,b,n,r in hits}
    selected=[(p,a,q,b) for p,a,q,b in peaks if (p,q,b-a) in diagonals]
    d=Counter(packets=1,any=int(bool(peaks)),breaks=len(peaks),
              any_hit=int(bool(selected)),on_hit=len(selected))
    if tx:
        for p,a,q,b in peaks:
            x,y=tx[p][a-30:a+5],tx[q][b-30:b+5]
            assert len(x)==len(y)==35
            if x[:29]==y[:29] and x[30:]==y[30:]:
                assert x[29]!=y[29]
                d["true"]+=1
    return d,sorted(peaks)


def reference(cell):
    g=json.loads((TMP/(cell+".json")).read_text())
    width=sum(L)
    table={}
    with (TMP/(cell+".bin")).open("rb") as f:
        for tag in ("ref","check"):
            values=Counter()
            for s,hits,ks in g[tag]:
                rows=split(f.read(width))
                tx=split(f.read(width)) if cell!="N3" else None
                record,peaks=one(rows,hits,tx)
                values.update(record)
            table[tag]=dict(values)
        assert not f.read(1)
    return table


if __name__=="__main__":
    start=perf_counter()
    results={cell:reference(cell) for cell in CELLS}
    hits=json.loads((OUT/"decision.json").read_text())["eye"]["hits"]
    obs,sites=one([bytes(r[1:]) for r in E],hits)
    print("eyes",obs,sites)
    assert (6,90,8,91) in sites
    for cell,g in results.items():
        print(cell,g["ref"],g["check"])
        for tab in g.values():
            tab["p_any"]=(1+tab["any"])/(1+tab["packets"])
            tab["p_any_hit"]=(1+tab["any_hit"])/(1+tab["packets"])
    save("selection.json",dict(eyes=sites,groups=results,seconds=perf_counter()-start))
    print("seconds",perf_counter()-start)
