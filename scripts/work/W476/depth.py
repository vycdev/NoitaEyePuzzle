"""Replication depth at fixed and balanced exposure. No Eye tail values used."""
import itertools as it
import math
from time import perf_counter
from follow import Engine,seed,inputs,OUT,json,PAIRS,summary

DEPTH=[1,2,4,8,16]


def distance_table(hist):
    def entropy(y):
        n=sum(y)
        return math.log2(n)-sum(k*math.log2(k) for k in y if k)/n
    result=[]
    for h in hist:
        ent=[entropy(x) for x in h]
        d=[]
        for i,j in PAIRS:
            a,b=h[i],h[j]
            n,m=sum(a),sum(b)
            mid=entropy([x*m+y*n for x,y in zip(a,b)])
            d.append(math.sqrt(max(0.,mid-(ent[i]+ent[j])/2)))
        result.append(d)
    return result


def sequence(engine,f,b,windows,d,arm,k):
    rng=seed(arm,k)
    labels=list(range(9)) if d is None else [x[d] for x in f]
    sets={v:set(rng.sample(range(83),41)) for v in sorted(set(labels))}
    pools={v:list(range(83))+sorted(s)*2 for v,s in sets.items()}
    hist=[[[0]*83 for i in labels] for _ in range(2)]
    record=[]
    # Map each clock to a mutable counter or None for a masked observation.
    paths=[]
    for i,(row,label) in enumerate(zip(b,labels)):
        if arm.startswith("balance"):
            counts=[sum(len(x[h]) for x in windows)//9 for h in range(2)]
            path=[hist[0][i]]*counts[0]+[hist[1][i]]*counts[1]
        else:
            path=[None]*(len(row)-24)
            for h in range(2):
                for t in windows[i][h]:
                    path[t-24]=hist[h][i]
        paths.append((row[23],pools[label],path))
    for rep in range(1,17):
        for last,pool,path in paths:
            for counter in path:
                y=rng.choice(pool)
                while y==last:
                    y=rng.choice(pool)
                if counter is not None:
                    counter[y]+=1
                last=y
        if rep in DEPTH:
            record.append(engine.test(distance_table(hist)))
    # The stationary rank masses are w_i (165-w_i) / 26814.
    # JS divergence scales exactly with the size of the symmetric difference.
    p,q=486/26814,164/26814
    scale=(p*math.log2(2*p/(p+q))+q*math.log2(2*q/(p+q)))/2
    limit=[math.sqrt(scale*len(sets[labels[i]]^sets[labels[j]])) for i,j in PAIRS]
    record.append(engine.test([limit]))
    return record


def main():
    start=perf_counter()
    f,b,w=inputs()
    engine=Engine(f)
    support=[tuple(map(len,x)) for x in w]
    matches=sum(all(support[i]==support[j] for i,j in enumerate(p)) for p in it.permutations(range(9)))
    out=dict(conditional=matches,totals=list(map(sum,zip(*support))),
             ideal=[engine.test([[float(f[i][d]!=f[j][d]) for i,j in PAIRS]]) for d in range(3)])
    for arm in ("depth","balance"):
        for d in (0,1,2,None):
            a=arm+("null" if d is None else str(d))
            rows=[sequence(engine,f,b,w,d,arm+"null" if d is None else arm,
                           j if d is None else 3*j+d) for j in range(256)]
            out[a]=[summary(v,d,.05) for v in zip(*rows)]
            out[a][-1]["tied_winners"]=sum(
                sum(t>=max(v[-1]["values"])-1e-12 for t in v[-1]["values"])>1 for v in rows)
            print(a,[x["both"] for x in out[a]],flush=True)
    out["seconds"]=perf_counter()-start
    (OUT/"depth.json").write_text(json.dumps(out,indent=2)+"\n")


if __name__=="__main__":
    main()
