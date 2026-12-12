"""Check whether raw matches rely on repeats, and preserve local transitions."""
from run import *
from controls import EulerReference,ProtectionReplay,load_atlas


def legs(h):
    i,s,j,t,n=h
    return {(p,k) for p,z in [(i,s),(j,t)] for k in range(z,z+n)}


def packing(hits):
    if len(hits)>15:
        return None
    sets=list(map(legs,hits))
    def solve(todo):
        if not todo:
            return 0
        a,*rest=todo
        return max(solve(rest),1+solve([b for b in rest if a.isdisjoint(b)]))
    return solve(sets)


def registered(h,atlas):
    i,s,j,t,n=h
    return [k for k,((a,u,v),(b,x,y)) in atlas.items()
            if (i,j,t-s)==(a,b,x-u) and s<=u<v<=s+n]


def measure(rows,rep,atlas):
    raw,hits=rep.check(rows)
    within=[h for h in raw if h[0]==h[2]]
    stats=[]
    meta={}
    repeat=Counter(screens(rows,h)[0] for h in hits)
    for mask,key in enumerate(["raw","repeat","literal","both"]):
        def keep(h):
            r,l=screens(rows,h)
            return (not mask&1 or r>=3) and (not mask&2 or 4*l<=h[-1])
        x=list(filter(keep,hits))
        y=list(filter(keep,within))
        stats.extend(score(x)+[len(set((h[0],h[2]) for h in x)),len(y)])
        meta[key]=[len(set().union(*map(legs,x))),len(set().union(*map(legs,y))),
                   sum(not registered(h,atlas) for h in x)]
    meta.update(pack=packing(hits),repeat_hist=repeat,zero=repeat[0],
                registered=[registered(h,atlas) for h in hits])
    return stats,meta


def main():
    start=time.monotonic()
    rows=load_corpus()
    rep=Replay()
    atlas,replayed=load_atlas()
    masks=[set(range(24)) for row in rows]
    euler=EulerReference(rows,masks,support=True)
    verify=ProtectionReplay(rows,{})
    eye,meta=measure(rows,rep,atlas)
    assert sorted(sum(meta["registered"],[]))==sorted(k for k,((_,s,e),_) in atlas.items() if e-s>=30)
    ref=json.loads((OUT/"primary.json").read_text())["reference"]
    results={}
    design=[]
    for arm in ["N","Euler"]:
        mat=[]
        extra=defaultdict(list)
        counts=Counter()
        for case in range(999):
            packet=draw(rows,arm,case) if arm=="N" else euler.draw(rng(arm,case))
            if arm=="Euler":
                verify.verify(packet)
            moved=sum(x!=y for a,b in zip(rows,packet) for x,y in zip(a,b))
            extra["movement"].append(moved)
            values,m=measure(packet,rep,atlas)
            if arm=="N":
                assert values[:2]==ref[case][:2] and values[3]==ref[case][3]
            counts.update(m["repeat_hist"])
            for key in ["pack","zero","raw","repeat","literal","both"]:
                val=m[key]
                if isinstance(val,list):
                    for tag,item in zip(["cells","within_cells","residual"],val):
                        extra[key+"_"+tag].append(item)
                else:
                    extra[key].append(val)
            mat.append(values)
        results[arm]=dict(repeats=counts,aux={k:Counter(v) if None not in v else
                           Counter(-1 if x is None else x for x in v) for k,v in extra.items()},
                          zero_sufficient=sum(v>=eye[0] for v in extra["zero"]),
                          cases_at_least_five=sum(v[0]>=eye[0] for v in mat))
        design.append(mat)
    rep.close()
    tests=tails(eye*2,[a+b for a,b in zip(*design)])
    for arm,off in [("N",0),("Euler",16)]:
        results[arm]["tests"]=tests[off:off+16]
        print(arm,results[arm]["repeats"],results[arm]["zero_sufficient"])
        for t in tests[off:off+16]:
            print(t["observed"],round(t["mean"],4),t["maximum"],t["p"],t["holm"])
    elapsed=time.monotonic()-start
    print(meta,elapsed)
    (OUT/"structure.json").write_text(json.dumps(dict(
        eye=meta,results=results,seconds=elapsed,inventory=euler.inventory))+"\n")


if __name__=="__main__":
    main()
