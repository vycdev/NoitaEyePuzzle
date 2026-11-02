"""Exact full-action support deduction for the P874 outer bank enumeration.

If two connected action-support components have sizes14/13, they must be
X/Y: a14-site connected component cannot fit in13-site Y. They fill both
pools. Therefore X is exactly the first14 sorted readers. Only the remaining
13 readers and cyclic origin need enumeration. No key/answer is consulted.
"""
from arc_tied_935_common import *
import itertools

def full_support(fixed,n=83,a=27):
    rows=fixed.get('actions_partial',{})
    if len(rows)!=a:return None
    edge={}
    for row in rows.values():
        for p,q in enumerate(row):
            if p!=q:edge.setdefault(p,set()).add(q);edge.setdefault(q,set()).add(p)
    cs=[];seen=set()
    for p in sorted(edge):
        if p in seen:continue
        comp={p};todo=[p];seen.add(p)
        while todo:
            for q in edge[todo.pop()]:
                if q not in seen:seen.add(q);comp.add(q);todo.append(q)
        cs.append(comp)
    if sorted(map(len,cs))!=[13,14]:return None
    X=next(c for c in cs if len(c)==14);Y=next(c for c in cs if len(c)==13)
    if any((x+1)%n in X for x in X):return None
    return sorted(X),sorted(Y)

def support_banks(fixed,fallback):
    if len(fixed.get('read_partial',{}))==27:
        yield [fixed['read_partial'][str(j)] for j in range(27)];return
    pools=full_support(fixed)
    if pools is None:
        yield from fallback(fixed);return
    X,Y=pools;Y=set(Y);known={int(j):v for j,v in fixed.get('read_partial',{}).items()}
    # Last reader cannot be adjacent across the circular boundary to min(X).
    allowed=[q for q in range(X[-1]+2,83) if q not in Y and (q+1)%83!=X[0]]
    def extend(tail,start):
        need=13-len(tail)
        if not need:
            bank=X+tail
            if sorted(q for q in range(83) if q not in bank)[:13]!=sorted(Y):return
            for origin in range(27):
                r=bank[origin:]+bank[:origin]
                if all(r[j]==v for j,v in known.items()):yield r
            return
        for i in range(start,len(allowed)):
            if len(allowed)-i<need:break
            q=allowed[i]
            if tail and q<tail[-1]+2:continue
            yield from extend(tail+[q],i+1)
    yield from extend([],0)
