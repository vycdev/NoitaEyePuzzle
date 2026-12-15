"""W805 fixed decision. Run controls, then score the eyes."""
from common import *
from time import perf_counter
import json
import platform

RULES = ("plain","interior")


def packet(rows,tx,plants,arm):
    hits = scan(rows)
    edges = choose(rows,hits)
    assert edges==verify_filter(rows,hits,tx)
    pairs = dict(zip(RULES,edges))
    event,detail = holes(rows,hits,pairs,tx)
    return hits,pairs,event,detail


def practice(lang,law):
    start = perf_counter()
    totals = {a:{k:Counter() for k in (*RULES,"loss","holes","summary")} for a in ARMS}
    events = []
    draws_used = Counter()
    hash_stream = hashlib.sha256()
    for i in range(1000):
        texts,key,plants,draws,retries = sample(lang,law,i)
        draws_used["retries"]+=retries
        for p,a,q,b,j in draws:
            draws_used["c50_target"]+=b==50
            draws_used["equal_starts"]+=a==b
        for arm,tx in zip(ARMS,texts):
            bag = totals[arm]
            rows = encode(law,key,tx,i<25)
            hash_stream.update(b"".join(rows))
            hash_stream.update(b"".join(map(bytes,tx)))
            hits,pairs,event,detail = packet(rows,tx,plants,arm)
            bag["summary"].update(dict(hits=len(hits),has_hit=int(bool(hits)),physical=int(i<25),
                                       c50_equal=int(tx[0][49]==tx[1][49])))
            bag["holes"].update(event)
            if detail:
                events.append([i,arm,detail])
            scored = []
            for name,edges in pairs.items():
                answer = score(edges,tx,masks(plants,arm))
                assert check_score(edges,tx,plants,arm)==tuple(answer[k] for k in ("pairs","wrong","useful_copies"))
                bag[name].update(answer)
                scored.append(answer)
            base,narrow = scored
            for k in ("nonempty","useful","error","wrong","pairs","useful_copies","correct_in"):
                assert base[k]>=narrow[k]
                bag["loss"][k]+=base[k]-narrow[k]
            for k in ("clean","safe_useful"):
                bag["loss"][k+"_lost"]+=base[k] and not narrow[k]
                bag["loss"][k+"_gained"]+=narrow[k] and not base[k]
            if base["error"] and not narrow["error"]:
                bag["loss"]["error_to_empty" if not narrow["nonempty"] else "error_to_clean"]+=1
                bag["loss"]["error_to_safe_useful"]+=narrow["safe_useful"]
            if base["useful"] and not narrow["useful"]:
                bag["loss"]["useful_to_empty"]+=int(not narrow["nonempty"])
    g,h,n = (totals[a]["interior"] for a in ARMS)
    tests = dict(use=g["useful"]>=200, interrupted=0<20*g["error"]<=g["nonempty"] or
                 (not g["error"] and g["nonempty"]>0), uninterrupted=h["nonempty"]>0 and
                 20*h["error"]<=h["nonempty"], halved=2*g["error"]<=totals["interrupted"]["plain"]["error"],
                 none=n["nonempty"]<=10)
    return dict(arms=totals,tests=tests,events=events,draws=draws_used,
                sha256_rows_then_letters=hash_stream.hexdigest(),seconds=round(perf_counter()-start,3))


def n3():
    results = {k:Counter() for k in (*RULES,"holes")}
    for i in range(99):
        rows,_,_,_ = X.sample("N3",stream("N3",i))
        hits,pairs,event,detail = packet(rows,None,[],"N3")
        results["holes"].update(event)
        for k,edges in pairs.items():
            results[k].update(dict(packets=1,nonempty=int(bool(edges)),hits=len(hits),
                                   pairs=len(edges),runs=len(list(I.runs(edges)))))
    return results


def table(edges):
    def one(run):
        p,a,q,b,n=run
        e=I.expand([run])
        return dict(first=[NAMES[p],a,NAMES[q],b],last=[a+n-1,b+n-1],shift=b-a,length=n,
                    in_repair=len(e & I.RE))
    return dict(runs=[one(r) for r in I.runs(edges)],pairs=len(edges),shared=len(edges & I.RE),
                extra=list(I.runs(edges-I.RE)),omitted=list(I.runs(I.RE-edges)))


def eye():
    rows = [r[1:] for r in I.E]
    hits,pairs,event,detail = packet(rows,None,[],"eye")
    assert sorted(h[:5] for h in hits)==I.P
    assert X.scan(rows,True)==hits
    support,veto = hit_data(rows,hits)
    rng = stream("invariance")
    for j in range(16):
        if j<8:
            alt = [r[1:] for r in W.relabelled(rng)]
        else:
            deck = rng.sample(W.D[:74],74)+W.D[74:]
            rename = dict(zip(W.D,deck))
            alt = [[rename[g] for g in r] for r in rows]
            assert deck[74:]==[r[0] for r in I.E]
        assert packet(alt,None,[],"eye")== (hits,pairs,event,detail)
    return dict(hits=hits,holes=event,detail=detail,head_and_label_replays=16,
                depths=Counter(support.values()),veto=len(veto),veto_in_trim=len(veto & support.keys()),
                veto_qualified=sum(e in veto and d>=2 for e,d in support.items()),
                **{k:table(v) for k,v in pairs.items()})


def main():
    start = perf_counter()
    inputs = I.check_inputs()
    inputs.update(python=platform.python_version(),small=X.controls(),settings=len(I.preflight()["N"]))
    inputs["scripts"]={p.name:digest(p) for p in (OLD/name for name in
          ("scan.cpp","seed.cpp","selection.py","endpoints.py","inputs.py","experiment.py","replay.py"))}
    save("inputs.json",inputs)
    cases = {}
    for lang,law in CELLS:
        name = lang+"-"+law
        g = cases[name] = practice(lang,law)
        print(name,g["seconds"],g["tests"],flush=True)
        for arm in ARMS:
            print(arm, [tuple(g["arms"][arm][k][v] for v in ("nonempty","error","useful","wrong","pairs"))
                        for k in RULES],flush=True)
        save(name+".json",g)
    controls = n3()
    obs = eye()
    passed = all(all(v["tests"].values()) for v in cases.values())
    decision = "NOTHING" if not obs["interior"]["pairs"] else ("TOOL" if passed else "UNCLEAR")
    print("N3",controls,"eyes",obs,decision,flush=True)
    save("decision.json",dict(n3=controls,eye=obs,passed=passed,verdict=decision,
                             seconds=round(perf_counter()-start,3)))


if __name__=="__main__":
    main()
