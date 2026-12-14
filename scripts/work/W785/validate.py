"""Reconcile the compact results and check the fast threshold tests."""
from collections import Counter
from ctypes import CDLL, c_char_p, c_int
from itertools import combinations
from time import perf_counter
import json

from inputs import (CELLS,E,L,OUT,P,TMP,digest,rng_for,save)
from rediscover import native
from surgery import components, linked


def read(name):
    return json.loads((OUT/(name+".json")).read_text())


def test_graphs():
    rng=rng_for("tiny-components")
    counts=Counter()
    for _ in range(600):
        n=rng.randrange(4,10)
        pairs=list(combinations(range(n),2))
        edges=rng.sample(pairs,rng.randint(3,min(12,len(pairs))))
        needs=[rng.sample(pairs,rng.randint(1,min(6,len(pairs)))) for _ in range(rng.randint(1,8))]
        flat=[x for edge in edges for x in edge]
        spec=[z for row in needs for z in [len(row),*(v for e in row for v in e)]]
        methods=[native(n,len(edges),(c_int*len(flat))(*flat),len(needs),
                        (c_int*len(spec))(*spec),i) for i in [0,1]]
        choices={(x,1,y,1) for x,y in edges}
        feasible=False
        for discard in combinations(choices,3):
            # Monotonicity permits exactly three deletions here.
            lab=components(choices-set(discard))
            if all(any(not linked(lab,(x,1,y,1)) for x,y in span) for span in needs):
                feasible=True
                break
        assert methods==[int(feasible)]*2
        counts["feasible" if feasible else "infeasible"]+=1
    return dict(counts)


def validate_scan():
    fast=CDLL(str(TMP/"necessity.dylib")).baseline
    fast.argtypes=[c_char_p]
    fast.restype=c_int
    assert fast(b"".join(bytes(r[1:]) for r in E))==1
    assert sorted(h[:5] for h in read("decision")["eye"]["hits"])==[list(w) for w in P]
    count=success=0
    result=read("rediscover")
    for cell in CELLS:
        data=json.loads((TMP/(cell+".json")).read_text())
        with (TMP/(cell+".bin")).open("rb") as f:
            for tag in ("ref","check"):
                sub=result["cells"][cell][tag]
                assert sub.get("unknown",0)==0 and sub["n"]==len(data[tag])
                assert sub.get("extra",0)+sub.get("direct",0)==sub["ge4"]
                if cell!="N3":
                    assert sub["positive"]==sub["n"]
                for obs,hits,ks in data[tag]:
                    rows=f.read(sum(L))
                    expected=all(x>=y for x,y in zip(obs,[12,3,4]))
                    assert bool(fast(rows))==expected
                    count+=1
                    success+=expected
                    if cell!="N3":
                        f.read(sum(L))
            assert not f.read(1)
    return dict(n=count,positive=success)


def verify_bulk():
    entries={}
    for record in read("manifest")["cells"].values():
        entries.update(record["files"])
    for name,row in read("triangles")["cells"].items():
        entries[f"triple-{name}.json"]=row["manifest"]
    for row in read("conditional").values():
        if isinstance(row,dict):
            entries[row["name"]]=[row["bytes"],row["sha"]]
    for name,(size,h) in entries.items():
        assert (TMP/name).stat().st_size==size and digest(TMP/name)==h
    return dict(files=len(entries),total=sum(size for size,h in entries.values()))


def check_tables():
    d=read("decision")
    c=read("controls")
    assert d["verdict"]=="UNCLEAR" and not any(d["R_rejects_N"].values())
    assert all(v["valid"] for v in c.values())
    assert all(r["reject"]==(k[0]!="P") for k,r in d["tests"].items())
    assert all(x["4"]["valid"] and x["3"]["valid"] for x in read("triangles")["cells"].values())
    out={}
    for source in "PRN":
        s={}
        for tag in ("ref","check"):
            endpoint=read("endpoints")["cells"]
            selection=read("selection")["groups"]
            cells=[k for k in CELLS if k.startswith(source+"-")]
            row={k:sum((Counter(endpoint[cell][tag][k]) for cell in cells),Counter())
                 for k in ("ends","0","4")}
            row["selection"]={k:sum(selection[cell][tag].get(k,0) for cell in cells)
                              for k in ("any","any_hit","breaks","true")}
            assert row["selection"]["true"]==0
            s[tag]=row
        out[source]=s
    return out


if __name__=="__main__":
    start=perf_counter()
    report=dict(graphs=test_graphs(),scan=validate_scan(),bulk=verify_bulk(),aggregates=check_tables())
    report["seconds"]=perf_counter()-start
    save("validation.json",report)
    print(report["graphs"],report["scan"],report["bulk"],report["seconds"])
