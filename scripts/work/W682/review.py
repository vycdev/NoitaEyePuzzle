"""Cross-check compact receipts and apply the one-break consequence of B."""
import hashlib
from collections import Counter
from itertools import product, combinations
import json
import sys

from screen import OUT, PANELS, ROOT, scalar, save, primary


def read(name):
    return json.loads((OUT/(name+".json")).read_text())


def aliases(extra,a,b):
    # Multiplication by -1 modulo p complements every F/R bucket.
    # This holds over the full orbit, not generally at the two literal resets.
    if extra=="82":
        from filtered import setup
    elif extra=="Middle":
        from middle import middle as setup
    else:
        from cycle import setup
    count=82 if extra=="82" else 83
    seen={}
    words=set()
    for (key,w),x,y in zip(setup(False),a["cases"],b["cases"]):
        assert list(key)==x["key"]==y["key"] and len(w)==x["length"]
        words.add(w)
        canonical=min(w,tuple(count-1-i for i in w))
        record=(x["depth"],y["depth"],x["roots"],y["roots"])
        assert seen.setdefault(canonical,record)==record
    assert len(words)==a["unique"]==b["unique"]
    return len(seen)


def cycles(extra):
    from cycle import order
    proof=json.loads(json.dumps(order()))
    pieces = {p: [[], []] for p in PANELS}
    summaries = []
    for mode in "FR":
        a,b = [read(name+extra+mode) for name in ("orbit","reverse")]
        for key in ("coverage","moments","limit","gap","unique","controls"):
            assert a[key] == b[key]
        for res in (a,b):
            if extra!="82":
                assert res["order"]==proof
            assert res["coverage"]==2147483646 and res["gap"]<=res["limit"]<=4096
            assert len(res["cases"])==(40 if extra=="82" else 90)
            assert all(0<r["peak"]<=100000 and r["roots"]>0 for r in res["cases"])
        for x,y in zip(a["cases"],b["cases"]):
            assert x["key"]==y["key"] and x["length"]==y["length"]
            assert (x["depth"]==x["length"])==(y["depth"]==y["length"])
            if extra!="82":
                start, end = pieces[x["key"][0]]
                # Orbit works in increasing PM time. Reversed target means
                # its partial match is a suffix of the actual panel.
                u,v = (x,y) if x["key"][-1]==1 else (y,x)
                start.append(u["depth"])
                end.append(v["depth"])
        classes=aliases(extra,a,b)
        for res in (a,b):
            summaries.append(dict(sampler=mode, distinct=res["unique"], complement_classes=classes, gap=res["gap"],
                         max_nodes=max(r["peak"] for r in res["cases"]),
                         depths=[min(r["depth"] for r in res["cases"]),
                                 max(r["depth"] for r in res["cases"])],
                         complete=sum(r["depth"]==r["length"] for r in res["cases"])))
    return summaries,pieces


def breaks():
    b,pieces=cycles("")
    result=[]
    rows=primary()
    assert rows==scalar.rows()
    for name,row in zip(PANELS,rows):
        n=len(row)-16
        left,right=pieces[name]
        assert len(left)==len(right)==20
        bound=max(0,n-max(left)-max(right))
        ok1={i for depth in left for i in range(depth+1)}
        ok2={n-i for depth in right for i in range(depth+1)}
        allpairs=Counter(j-i for i in range(n+1) for j in range(i,n+1)
                         if i in ok1 and j in ok2)
        assert min(allpairs)==bound
        result.append(dict(panel=name,n=n,prefix=max(left),suffix=max(right),
                           exempt_at_least=bound,restart_only=allpairs[0]))
    save("breaks.json",dict(cycles=b,panels=result))
    print(result)


def small_covers():
    # Explicitly enumerate all possible pieces without the long-tape scanner.
    allowed={""}
    for v in ("010212","212001"):
        for n in range(1,len(v)+1):
            for path in combinations(range(len(v)),n):
                if all(len(set(v[i:j+1]))<=2 for i,j in zip(path,path[1:])):
                    allowed.add("".join(v[i] for i in path))
    def optimal(v):
        best=[0]
        for j in range(1,len(v)+1):
            best.append(1+min(best[i] for i in range(j) if v[i:j] in allowed))
        return best[-1]
    def ends(v):
        return (max(i for i in range(len(v)+1) if v[:i] in allowed),
                min(i for i in range(len(v)+1) if v[i:] in allowed))
    counts=Counter()
    for n in range(1,8):
        for text in product("012",repeat=n):
            w="".join(text)
            k=optimal(w)
            counts[k]+=1
            a,b=ends(w)
            if a>=b:
                assert k==(1 if w in allowed else 2)
            else:
                center=w[a:b]
                assert k==2+optimal(center)
                i,j=ends(center)
                assert (k<=4)==(i>=j)
    return counts


def recheck_middle():
    summary,parts=cycles("Middle")
    costs=[]
    for r in read("breaks")["panels"]:
        panel=r["panel"]
        n=r["exempt_at_least"]
        left,right=parts[panel]
        assert len(left)==len(right)==20
        assert max(left)<=n and max(right)<=n
        a,b=max(left),max(right)
        complete=sum(p==n for p in left)
        assert complete==sum(q==n for q in right)
        inner_lower=1 if complete else (2 if a+b>=n else 3)
        inner_upper=1 if complete else (2 if a+b>=n else 2+n-a-b)
        # Each pair of settings can contribute a cut where both pieces fit.
        cuts={i for i in range(n+1) for l in left for h in right if i<=l and n-i<=h}
        assert bool(cuts)==(a+b>=n)
        assert ((0 in cuts) and (n in cuts))==bool(complete)
        costs.append(dict(panel=panel,inner_length=n,prefix=a,suffix=b,
                          full=complete,legal_cuts=len(cuts),
                          min_restarts=inner_lower+1,max_needed=inner_upper+1))
    save("restarts.json",dict(cycles=summary,panels=costs,tiny=small_covers()))
    print("G",summary,costs)


def verify():
    e,_=cycles("82")
    b,_=cycles("")
    for key in ("F","R"):
        s=read("support"+key)
        t=read("threads"+key)
        assert s["data"]==t["data"] and s["controls"]==t["controls"]
    main=read("screen")
    assert len(main["cases"])==96 and not main["read"]
    assert all(len(c["panels"])==9 and c["packet_paths"]==0 for c in main["cases"])
    panels=[p for c in main["cases"] for p in c["panels"]]
    assert all(p["paths"]==0 for p in panels)
    assert sum(p["nodes"] for p in panels)==1232
    assert len(read("plants")["paths"])==192
    bounds=read("bounds")["cases"]
    assert len(bounds)==72 and sum(len(r["panels"]) for r in bounds)==648
    display=read("read82")["receipts"]
    assert len(set(m["sha256"] for m in display))==len(display)==24
    assert sum(m["chars"] for m in display)==23424
    # j for first 66, in absolute time, independently of chart.
    positions={}
    for mode in "FR":
        indices=[next(t for t in range(n+1,n+4097)
                      if scalar.bucket(scalar.state(t),mode)==66) for n in (9,82)]
        assert indices[0]==indices[1]
        positions[mode]=indices[0]
    sources={}
    for name in ("messages.json","trigrams.csv"):
        data=(ROOT/"data/derived"/name).read_bytes()
        sources[name]=dict(bytes=len(data),sha256=hashlib.sha256(data).hexdigest())
    print("B",b,"E",e,"first 66",positions)
    save("review.json",dict(inputs=sources, direct_first_66=positions,B=b,E=e))
    sizes=[p.stat().st_size for p in OUT.iterdir() if p.is_file()]
    assert max(sizes)<1024**2 and sum(sizes)<5*1024**2
    print(len(sizes),"files",max(sizes),"max",sum(sizes),"total")


if __name__=="__main__":
    breaks()
    if "--breaks-only" not in sys.argv:
        recheck_middle()
        verify()
