"""Follow-up 6. Recovered geometry of overlaps on aligned triples."""
from collections import Counter, defaultdict
from itertools import combinations, product
import json
import sys
import time
from functools import lru_cache

from inputs import (A, CELLS, E, L, OUT, SOURCES, TMP, V, W, constraints, digest, preflight,
                    rng_for, save)
from surgery import EDGES, components, linked
from experiment import direct, metrics, sample, scan, score
from replay import check_one, independent

U = [r for r in json.loads((OUT/"gaps.json").read_text())["free"]["cuts"] if r["passes"]]
Z = json.loads((OUT/"extend.json").read_text())
assert len(U)==2 and len(Z["examples"])==Z["count"]==6
MASKS = {f"{tag}{i}":tuple(map(tuple,r["remove"])) for tag,recs in (("U",U),("V",Z["examples"]))
         for i,r in enumerate(recs)}
for name,mask in MASKS.items():
    SOURCES[name]=[(None,*e,1) for e in sorted(EDGES-set(mask))]
MENU = [f"{s}-{law}-{lang}" for law in ("NC50","NC100") for lang in ("EN","FI")
        for s in ("U","V","P","R","N")]


def precheck():
    preflight()
    for name,drop in MASKS.items():
        for k in product(range(1,5),repeat=3):
            eq,neq=constraints(name,k+(1,))
            lab=components(eq)
            assert all(not linked(lab,e) for e in neq|set(drop))
            # The late component is separate from header and fork positions.
            assert all(all(a>=33 for p,a in lab.get(e[:2],())) for e in drop)


def two_cover(hits):
    events=defaultdict(Counter)
    for p,a,q,b,n,_ in hits:
        ev=events[p,q,b-a]
        ev[a]+=1
        ev[a+n]-=1
    spans=defaultdict(list)
    for key,ev in events.items():
        v=0
        for c in sorted(ev):
            if v<2<=v+ev[c]:
                left=c
            if v>=2>v+ev[c]:
                spans[key].append((left,c))
            v+=ev[c]
    return spans


def triangle(hits):
    cover=two_cover(hits)
    best=0
    witnesses=[]
    for (p,q,d),ab in cover.items():
        for (u,r,f),ac in cover.items():
            if u!=p or r<=q:
                continue
            bc=cover.get((q,r,f-d))
            if not bc:
                continue
            for (a,b),(c,e),(g,h) in product(ab,ac,bc):
                start=max(a,c,g-d)
                stop=min(b,e,h-d)
                if stop>start and stop-start>=best:
                    if stop-start>best:
                        best=stop-start
                        witnesses=[]
                    witnesses.append((p,start,q,start+d,r,start+f,best))
    return best,witnesses


def literal(hits,tx=None):
    counts=Counter()
    for p,a,q,b,n,_ in hits:
        counts.update((p,a+i,q,b+i) for i in range(n))
    cells={e for e,v in counts.items() if v>=2}
    adj=defaultdict(list)
    for p,a,q,b in cells:
        adj[p,a].append((q,b))
    tri=set()
    for (p,a),other in adj.items():
        for (q,b),(r,c) in combinations(sorted(other),2):
            if (q,b,r,c) in cells:
                tri.add((p,a,q,b,r,c))
    best=0
    for p,a,q,b,r,c in tri:
        length=1
        while (p,a+length,q,b+length,r,c+length) in tri:
            length+=1
        best=max(best,length)
    unequal=sum(tx[p][a-1]!=tx[q][b-1] for p,a,q,b in cells) if tx else 0
    return best,len(cells),unequal


def check_small():
    testhits=[]
    for p,a,q,b in [(0,2,1,6),(0,2,2,9),(1,6,2,9)]:
        testhits.extend([(p,a,q,b,25,3),(p,a+9,q,b+9,25,3)])
    assert triangle(testhits)[0]==literal(testhits)[0]==16
    testhits[-1]=(1,15,2,19,25,3)
    assert triangle(testhits)[0]==literal(testhits)[0]==0


def draw(cell,part,rng,verify):
    source,law,lang=cell.split("-")
    if source in ("U","V"):
        tag=rng.choice([name for name in MASKS if name[0]==source])
        drop=MASKS[tag]
    else:
        tag=source
        drop=()
    for attempt in range(1,501):
        rows,tx,ks,fails=sample(f"{tag}-{law}-{lang}",rng,verify)
        if all(tx[p][a-1]!=tx[q][b-1] for p,a,q,b in drop):
            break
    else:
        raise RuntimeError((cell,part,tag))
    hits=scan(rows)
    h,o,m=metrics(hits)
    t,w=triangle(hits)
    tt,covered,unequal=literal(hits,tx)
    assert t==tt
    blob=b"".join(map(bytes,rows))
    assert check_one(blob,[[h,o,m],list(map(list,hits))])==(h,o,m)
    return (h,o,m,t),tag,attempt,covered,unequal


def run(cell):
    t0=time.perf_counter()
    meta={}
    dest=TMP/f"triple-{cell}.json"
    for part,n in [("ref",10000),("check",1000)]:
        rng=rng_for("triple",cell,part)
        hist=Counter()
        masks=Counter()
        retries=Counter()
        allcells=unmatched=0
        for i in range(n):
            values,tag,tries,covered,unequal=draw(cell,part,rng,part=="ref" and i<50)
            hist[values]+=1
            masks[tag]+=1
            retries[tries]+=1
            allcells+=covered
            unmatched+=unequal
        meta[part]=dict(hist=[[*k,v] for k,v in sorted(hist.items())],masks=masks,
                        attempts=dict(retries),double_cells=allcells,unequal=unmatched)
    dest.write_text(json.dumps(meta,sort_keys=True,separators=(",",":"))+"\n")
    print(cell,round(time.perf_counter()-t0,3),flush=True)


def get(cell):
    path=TMP/f"triple-{cell}.json"
    data=json.loads(path.read_text())
    for k,n in [("ref",10000),("check",1000)]:
        data[k]["hist"]={tuple(r[:4]):r[4] for r in data[k]["hist"]}
        assert sum(data[k]["hist"].values())==n
    data["manifest"]=[path.stat().st_size,digest(path)]
    return data


def ref_values(hist):
    return [sorted(v[i] for v,n in hist.items() for _ in range(n)) for i in range(4)]


def evaluation(ref,obs,width):
    result=score(ref[:width],obs[:width])
    expected=min(min(col.count(x) + sum(v<x for v in col),sum(v>=x for v in col))
                 for col,x in zip(ref[:width],obs[:width]))
    assert result["reject"] == (2*width*(1+expected)*100<=10001)
    return result


def compare():
    hits=scan([r[1:] for r in E])
    t,w=triangle(hits)
    assert literal(hits)[0]==t
    obs=metrics(hits)+(t,)
    print(obs,w)
    data={c:get(c) for c in MENU}
    n3=json.loads((TMP/"N3.json").read_text())
    n3t=Counter()
    for _,h,_ in n3["ref"]:
        val=triangle(h)[0]
        assert val==literal(h)[0]
        n3t[val]+=1
    result=dict(eyes=obs,witnesses=w,N3_hist=dict(n3t),cells={})
    for cell,g in data.items():
        h=g["ref"]["hist"]
        ref=ref_values(h)
        tags=[other for other in MENU if other[1:]==cell[1:]]
        entry={"manifest":g["manifest"],"ref":{k:v for k,v in g["ref"].items() if k!="hist"}}
        entry["T"]=dict(Counter(ref[3]))
        entry["H"]=dict(Counter(ref[0]))
        entry["all_ge"]=sum(n for v,n in h.items() if all(a>=b for a,b in zip(v,obs)))
        for width in (3,4):
            test=evaluation(ref,obs,width)
            rejected={}
            for other in tags:
                check=data[other]["check"]["hist"]
                count=sum(n for x,n in check.items() if score(ref[:width],x[:width])["reject"])
                intervals=[(r[15],r[-16]) if width==3 else (r[11],r[-12]) for r in ref[:width]]
                # For n=10000 reject at tail count <=15 for 3, <=11 for 4.
                assert count==sum(n for x,n in check.items()
                                  if any(u<a or u>b for u,(a,b) in zip(x,intervals)))
                rejected[other[0]]=count
            entry[str(width)]=dict(test=test,checks=rejected,valid=rejected[cell[0]]<=20)
        result["cells"][cell]=entry
        print(cell,entry["all_ge"],test["tails"],test["adjusted"],rejected)
    save("triangles.json",result)


if __name__=="__main__":
    check_small()
    if sys.argv[1]=="generate":
        precheck()
        start=time.perf_counter()
        for cell in MENU:
            run(cell)
        print("seconds",time.perf_counter()-start)
    elif sys.argv[1]=="compare":
        compare()
