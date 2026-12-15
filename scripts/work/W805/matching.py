"""Check the disjoint insert premise before transferring any placement result."""
from common import *
import placements as P
from ctypes import CDLL, POINTER, c_int, c_char_p, c_ubyte
from time import perf_counter
from functools import lru_cache

dll = CDLL(str(TMP/"intervals.dylib"))
dll.marks.argtypes = [c_char_p,c_char_p]+[c_int]*6+[POINTER(c_ubyte),POINTER(c_int)]
dll.links.argtypes = [c_char_p,c_char_p]+[c_int]*5
PAIRS = list(combinations(range(9),2))


def fixed(rows,diag,m=44,pad=10,lo=50,verify=False):
    p,q,d = diag
    cells,counts = (c_ubyte*L[p])(),(c_int*2)()
    f=dll.marks(rows[p],rows[q],L[p],L[q],d,m,pad,lo,cells,counts)
    edges = {(p,a+1,q,a+d+1) for a,v in enumerate(cells) if v}
    if verify:
        opts = P.maps(rows,diag,m,pad,lo)
        assert P.shared(diag,opts,m)==edges
        n = sum(j==-1 for a,j in opts)
        assert tuple(counts)==(n,len(opts)-n)
        assert f==int(bool(n))+2*int(len(opts)>n)
    return edges,tuple(counts)


def links(rows,m=44,pad=10,lo=50):
    return {(p,q):dll.links(rows[p],rows[q],L[p],L[q],m,pad,lo) for p,q in PAIRS}


def direct(rows,m=44,pad=10,lo=50):
    # Compare start pairs with independent direct dictionaries. Check both
    # flags even if a different offset already works on the same pair.
    flags = {}
    for p,q in PAIRS:
        f=0
        for d in range(m+lo-1-L[p],L[q]-m-lo+2):
            if d:
                o = P.maps(rows,(p,q,d),m,pad,lo)
                if any(j==-1 for a,j in o):
                    f|=1
                if any(j>=0 for a,j in o):
                    f|=2
        flags[p,q]=f
    return flags


def pairings(items):
    if not items:
        yield ()
    else:
        for i in range(1,len(items)):
            for sub in pairings(items[1:i]+items[i+1:]):
                yield ((items[0],items[i]),)+sub


ALL = [s for left in range(9) for s in pairings([j for j in range(9) if j!=left])]
assert len(set(ALL))==len(ALL)==945


def maximum(edges):
    @lru_cache(None)
    def recurse(left):
        if not left:
            return 0
        v,rest = left[0],left[1:]
        return max([recurse(rest)]+[1+recurse(tuple(x for x in rest if x!=j))
                                    for j in rest if (v,j) in edges])
    return recurse(tuple(range(9)))


def report(flags):
    out = {}
    for k,name in enumerate(("uninterrupted","interrupted","either"),1):
        ed = {e for e,v in flags.items() if v&k}
        cnt = Counter(sum(p in ed for p in s) for s in ALL)
        n = maximum(ed)
        # Any partial pairing can be completed in the full nine-vertex graph.
        assert n==max(cnt)
        out[name] = dict(pairs=sorted(ed),maximum=n,perfect=cnt[4])
    return out


def controls():
    dist = defaultdict(Counter)
    for i in range(99):
        r = [bytes(row) for row in X.sample("N3",stream("matching","N3",i))[0]]
        f=links(r)
        if i<2:
            assert f==direct(r)
        for k,t in report(f).items():
            dist[k][t["maximum"]]+=1
    for lang,law in CELLS:
        for i in range(25):
            texts,key,plants,*_ = sample(lang,law,i,"matching")
            for arm,tx in zip(ARMS,texts):
                r=encode(law,key,tx,i==0)
                f=links(r)
                if i==0:
                    assert f==direct(r)
                for k,v in report(f).items():
                    dist[arm+"-"+k][v["maximum"]]+=1
                    if k==arm or (k=="either" and arm!="none"):
                        assert v["maximum"]==4 and all((p,q) in v["pairs"] for p,a,q,b,n,j in plants)
    return dict(dist)


def sensitivity(rows):
    hits = scan(rows)
    base,interior = choose(rows,hits)
    menu = []
    for lo in (1,50):
        for pad in (0,10):
            for m in range(25,49):
                f = links(rows,m,pad,lo)
                if (lo,pad,m)==(50,10,44) or m in (25,34,40,48):
                    assert f==direct(rows,m,pad,lo)
                t = report(f)
                keys=("either","interrupted","uninterrupted")
                common=set()
                for diag in P.diags(base):
                    e,c = fixed(rows,diag,m,pad,lo,True)
                    common.update(e)
                runs = list(I.runs(long_edges(common & base)))
                menu.append(dict(lo=lo,pad=pad,m=m,maximum=[t[k]["maximum"] for k in keys],
                                 n_pairs=len(t["either"]["pairs"]),perfect=t["either"]["perfect"],
                                 plain=runs,interior=list(I.runs(long_edges(common&interior)))))
    return menu


if __name__=="__main__":
    start=perf_counter()
    c=controls()
    print(c,flush=True)
    r = [bytes(row[1:]) for row in I.E]
    flags = links(r)
    for j in range(16):
        rng=stream("matching","alt",j)
        order = rng.sample(W.D,83) if j<8 else rng.sample(W.D[:74],74)+W.D[74:]
        perm = dict(zip(W.D,order))
        assert links([bytes(perm[g] for g in row) for row in r])==flags
    result = report(flags)
    print(result,flush=True)
    menu=sensitivity(r)
    for key,sub in groupby(menu,lambda s:(s["lo"],s["pad"])):
        print(key,[(t["m"],t["maximum"][0],len(t["plain"])) for t in sub],flush=True)
    save("matching.json",dict(controls=c,eye=result,menu=menu,seconds=round(perf_counter()-start,3)))
