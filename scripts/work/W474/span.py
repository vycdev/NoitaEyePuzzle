"""Reject entire linear spans using dependencies between panels. No weights fitted."""
from collections import Counter
import json
import time

from screen import OUT, load, physical
from subsets import columns, modes
from replay import layout


def designs():
    for m in modes():
        if m[0] in (3,4,5):
            for mask in range(1,1<<m[0]):
                yield m,mask
    for tail in ("all","full"):
        for mask in range(1,4):
            yield (2,"edges","left",tail),mask


def row(x,w,mode,mask,alt):
    if mode[1]=="edges":
        c = []
        for j,length in enumerate(w):
            z = length if j else length-2
            c.extend([0]+[-1]*(z-2)+[1] if length==26 or mode[-1]=="all" else [-1]*z)
    else:
        c = columns(w,mode)
    totals = {i:0 for i in range(mode[0]) if mask>>i & 1}
    n = 0
    for r,v in zip(c,x):
        if r in totals:
            totals[r] += (-v if alt and n%2 else v)
            n += 1
    return [n%83]+[z%83 for z in totals.values()]


def independently(x,w,mode,mask,alt):
    if mode[1]=="edges":
        line = []
        for start in range(-2,len(x),26):
            sub = x[max(0,start):start+26]
            if mode[-1]=="all" or start+26<=len(x):
                line.extend([(0,sub[0]),(1,sub[-1])])
    else:
        line = layout(x,w,mode)
    picked = [(r,v) for r,v in line if (1<<r)&mask]
    return [len(picked)%83]+[
        sum(v*(-1)**(alt*j) for j,(r,v) in enumerate(picked) if i==r)%83
        for i in range(mode[0]) if mask & (1<<i)]


def dependencies(mat):
    # Row reduction on [features | identity], without any checks as columns.
    pivots = {}
    out = []
    for i,features in enumerate(mat):
        vec = features+[int(i==j) for j in range(len(mat))]
        for j in range(len(features)):
            if not vec[j]:
                continue
            if j not in pivots:
                inv = pow(vec[j],-1,83)
                pivots[j] = [v*inv%83 for v in vec]
                break
            vec = [(a-vec[j]*b)%83 for a,b in zip(vec,pivots[j])]
        else:
            out.append(vec[len(features):])
    return out


def rank(cols):
    # Pivot on the final nonzero coordinate, eliminate without division.
    basis = {}
    for c in cols:
        v = list(c)
        while any(v):
            j = max(i for i,a in enumerate(v) if a)
            if j not in basis:
                basis[j] = v
                break
            w = basis[j]
            v = [(a*w[j]-b*v[j])%83 for a,b in zip(v,w)]
    return len(basis)


def dot(a,b):
    return sum(i*j for i,j in zip(a,b))%83


def run():
    start = time.perf_counter()
    panels,chart,xs,ws,heads = load()
    px,pw,ph = physical(panels,chart)
    report = []
    hist = Counter()
    for mode,mask in designs():
        for alt in (False,True):
            mat = [row(x,w,mode,mask,alt) for x,w in zip(xs,ws)]
            check = [independently(x,w,mode,mask,alt) for x,w in zip(px,pw)]
            assert check==mat
            target_plant = [sum((5*j+1)*v for j,v in enumerate(r))%83 for r in check]
            record = [mode,mask,int(alt)]
            for t,target in enumerate([*zip(*heads),target_plant]):
                witness = None
                for n in range(6,10):
                    left = dependencies(mat[:n])
                    cols = list(zip(*check[:n]))
                    assert len(left)+rank(cols)==n
                    ref = [pair[t] for pair in ph[:n]] if t<2 else target_plant[:n]
                    assert all(not dot(w,c) for w in left for c in cols)
                    witness = next((w for w in left if dot(w,target[:n])),None)
                    assert bool(witness)==(rank(cols+[ref])>rank(cols))
                    if witness:
                        assert dot(witness,ref)
                        break
                if t==2:
                    assert witness is None
                else:
                    hist[t,len(witness or [])]+=1
                    record.append(witness)
            report.append(record)
    seconds = time.perf_counter()-start
    print(len(report),hist,seconds)
    print([a for a in report if None in a][:10])
    (OUT/"span.json").write_text(json.dumps(dict(seconds=seconds,records=report))+"\n")


if __name__=="__main__":
    run()
