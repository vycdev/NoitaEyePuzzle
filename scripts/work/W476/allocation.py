"""Paired random reassignment of the nine panel exposure profiles."""
from time import perf_counter
from follow import Engine,seed,inputs,OUT,baseline,summary,json
from depth import distance_table
from separation import histograms


def layouts(f,b,w,d,k):
    rng=seed("allocationnull" if d is None else "allocation",k)
    labels=list(range(9)) if d is None else [x[d] for x in f]
    pools={v:list(range(83))+sorted(rng.sample(range(83),41))*2 for v in sorted(set(labels))}
    order=list(range(9))
    side=order.copy()
    for parity in range(2):
        a=side[parity::2]
        rng.shuffle(a)
        side[parity::2]=a
    free=order.copy()
    rng.shuffle(free)
    designs=(order,side,free)
    highest=max(map(len,b))
    packets=[[] for _ in designs]
    for i,label in enumerate(labels):
        streams=[b[a[i]][:24] for a in designs]
        while min(map(len,streams))<highest:
            x=rng.choice(pools[label])
            for seq in streams:
                if x!=seq[-1] and len(seq)<highest:
                    seq.append(x)
        for out,a,seq in zip(packets,designs,streams):
            out.append(seq[:len(b[a[i]])])
    for packet,a in zip(packets,designs):
        yield packet,[w[i] for i in a]


def passed(row):
    return max(row["values"])>1e-12 and row["counts"][0]<=18144 and row["counts"][1]<=144


if __name__=="__main__":
    start=perf_counter()
    f,b,w=inputs()
    engine=Engine(f)
    out={"baseline":engine.test(baseline(w))}
    for d in (0,1,2,None):
        data=[]
        for j in range(512):
            k=j if d is None else 3*j+d
            data.append([engine.test(distance_table(histograms(x,u))) for x,u in layouts(f,b,w,d,k)])
        rows=[]
        for i,col in enumerate(zip(*data)):
            stat=summary(col,d,.05)
            stat["gain"]=sum(passed(v[i]) and not passed(v[0]) for v in data)
            stat["loss"]=sum(not passed(v[i]) and passed(v[0]) for v in data)
            assert stat["both"]==sum(passed(x) for x in col)
            rows.append(stat)
        out[str(d)]=rows
        print(d,[(r["both"],r["gain"],r["loss"]) for r in rows],flush=True)
    out["seconds"]=perf_counter()-start
    (OUT/"allocation.json").write_text(json.dumps(out,indent=2)+"\n")
