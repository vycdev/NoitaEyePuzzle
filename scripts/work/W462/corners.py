"""Exact relative action counts using forbidden images and two bitset layouts."""
from collections import Counter
import json
from itertools import product
from time import perf_counter
from extend import OUT, P, V, load

T = list(product(range(5), repeat=3))
ALL = (1<<120)-1
MATCH = [[sum(1<<i for i,p in enumerate(P) if p[x]==y) for y in range(5)] for x in range(5)]


def bits(z):
    while z:
        a = z & -z
        yield a.bit_length()-1
        z ^= a


def solve(restrictions, v):
    # For p fixed, every active forbidden image yields a condition q[b]=y
    # AND r[c]=z. Accumulate all forbidden r into a 25-cell table.
    table = [[] for _ in range(5)]
    for x,y in restrictions:
        a,b,c = (T[x][i] for i in v)
        u,w,z = T[y]
        table[a].append((u,5*b+w,MATCH[c][z]))
    for i,p in enumerate(P):
        bad = [0]*25
        for a,t in enumerate(table):
            for u,cell,mask in t:
                if p[a]==u:
                    bad[cell] |= mask
        for j,(a,b,c,d,e) in enumerate(P):
            ok = ALL ^ (bad[a]|bad[5+b]|bad[10+c]|bad[15+d]|bad[20+e])
            for k in bits(ok):
                yield i,j,k


def wide_masks():
    # Flatten the whole Cartesian product for each vertex order. Generate
    # equality indicators by repetition of byte strings in lexicographic order.
    result = {}
    for axis,x,y in product(range(3),range(5),range(5)):
        if axis==2:
            block = sum((p[x]==y)<<i for i,p in enumerate(P)).to_bytes(15,'little')
            buf = block*14400
        else:
            width = 120**(2-axis)//8
            buf = b"".join(bytes([255*(p[x]==y)])*width for p in P)*120**axis
        result[axis,x,y] = int.from_bytes(buf,'little')
    return result


def wide(edges,v,masks):
    ok = (1<<120**3)-1
    for x,y in edges:
        a,b,c = (T[x][i] for i in v)
        i,j,k = T[y]
        ok &= ~(masks[0,a,i]&masks[1,b,j]&masks[2,c,k])
    # Small chunks keep extraction independent of the sparse solver.
    buf = ok.to_bytes(120**3//8,'little')
    for offset in range(0,len(buf),15):
        block = int.from_bytes(buf[offset:offset+15],'little')
        if block:
            for k in range(120):
                if block>>k&1:
                    yield (*divmod(offset//15,120), k)


def subgroup():
    # Only first digit has a zero slice, then only second has a 20 slice
    # in the full support. Preserve the partial last slab at 3xx.
    return {(0,i,j,k) for i,p in enumerate(P) if p[3:]==(3,4)
            for j,q in enumerate(P) if q[:2]==(0,1)
            for k,r in enumerate(P) if set(r[:3])=={0,1,2}}


def mapping(h):
    side,*keys = h
    return [sum(weight*P[k][digits[pos]] for weight,k,pos in zip((25,5,1),keys,V[side]))
            for digits in T]


def main(data,b,masks):
    panels = [p[b:] for p in data.values()]
    U,D = [{x for p in panels for side,x in p if side==s} for s in (0,1)]
    assert D==set(range(83)) and U==D-({27} if b else set())
    edges = Counter()
    for p in panels:
        for (s,x),(t,y) in zip(p,p[1:]):
            if s==t:
                assert x!=y
            else:
                edges[(y,x) if s else (x,y)] += 1
    compact,clean = set(),set()
    by_order = {}
    for vi,v in enumerate(V):
        ok = set(solve(edges,v))
        assert ok==set(wide(edges,v,masks))
        fits = set(solve(product(U,range(83,125)),v))
        by_order["".join(str(x+1) for x in v)] = dict(clean=len(ok),compact=len(fits),both=len(fits&ok))
        compact.update((vi,*g) for g in fits)
        clean.update((vi,*g) for g in ok)
    assert compact==subgroup() and len(compact)==432
    hist = Counter()
    witnesses = []
    for h in sorted(compact):
        a = mapping(h)
        assert set(a[:83])==D
        assert h==(0,0,0,0) or any(a[x]!=x for x in U)
        hits = []
        for name,p in zip(data,panels):
            seq = [x if side else a[x] for side,x in p]
            hits += [(name,i,x) for i,(x,y) in enumerate(zip(seq,seq[1:]),b) if x==y]
        assert (h in clean)==(not hits)
        assert len(hits)==sum(n for (x,y),n in edges.items() if a[x]==y)
        hist[len(hits)] += 1
        if h!=(0,0,0,0):
            witnesses.append((len(hits),[P[k] for k in h[1:]],hits))
    return dict(order_counts=by_order,compact=len(compact),clean=len(clean),
                both=len(compact&clean),absolute_0_82=432*len(compact),
                absolute_0_82_clean=432*len(compact&clean),
                compact_doubles=hist,nearest_wrong=min(witnesses))


if __name__=="__main__":
    start = perf_counter()
    data = load()
    masks = wide_masks()
    result = {f:main(data,b,masks) for b,f in enumerate(("raw","body"))}
    print(result)
    (OUT/"corners.json").write_text(json.dumps(result,sort_keys=True,indent=2)+"\n")
    print("seconds",perf_counter()-start)
