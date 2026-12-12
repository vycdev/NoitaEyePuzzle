"""Balanced block designs that minimize total pairwise overlap."""
from itertools import combinations
from time import perf_counter
from follow import seed,inputs,OUT,Engine,summary,json
from depth import distance_table


def blocks(m):
    if m==3:
        table=list(combinations(range(m),2))*13+[(0,1)]+[(0,)]*14+[(1,)]*14+[(2,)]*15
    else:
        assert m==5
        table=list(combinations(range(m),3))*4+list(combinations(range(m),2))*4
        table.remove((0,1,2))
        table.extend([(0,1),(0,2),(1,2),(3,4)])
    assert len(table)==83
    assert all(sum(i in e for e in table)==41 for i in range(m))
    overlaps=[sum(i in e and j in e for e in table) for i,j in combinations(range(m),2)]
    a,r=divmod(m*41,83)
    assert sum(overlaps)==83*a*(a-1)//2+r*a
    assert max(overlaps)-min(overlaps)==1
    return table


def case(f,b,w,d,k,null):
    rng=seed("separatednull" if null else "separated",k)
    ranks=list(range(83))
    rng.shuffle(ranks)
    names=sorted({x[d] for x in f})
    rng.shuffle(names)
    design=blocks(len(names))
    pools={v:ranks+sorted(r for r,e in zip(ranks,design) if i in e)*2 for i,v in enumerate(names)}
    labels=list(f)
    if null:
        rng.shuffle(labels)
    result=[]
    for frame,row in zip(labels,b):
        x=row[:24]
        while len(x)<len(row):
            a=rng.choice(pools[frame[d]])
            if x[-1]!=a:
                x.append(a)
        result.append(x)
    return result


def histograms(b,w):
    out=[]
    for h in range(2):
        part=[]
        for row,u in zip(b,w):
            c=[0]*83
            for t in u[h]: c[row[t]]+=1
            part.append(c)
        out.append(part)
    return out


if __name__=="__main__":
    start=perf_counter()
    f,b,w=inputs()
    engine=Engine(f)
    out={}
    for null in (False,True):
        arm="null" if null else "shared"
        out[arm]=[]
        for d in range(3):
            rows=[engine.test(distance_table(histograms(case(f,b,w,d,3*j+d,null),w))) for j in range(256)]
            s=summary(rows,None if null else d,.05)
            if not null:
                s["winner"]=sum(v['values'][d]>=max(v['values'])-1e-12 for v in rows)
            print(arm,d,s,flush=True)
            out[arm].append(s)
    out["seconds"]=perf_counter()-start
    (OUT/"separation.json").write_text(json.dumps(out,indent=2)+"\n")
