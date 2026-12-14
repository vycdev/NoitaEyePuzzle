"""Audit disjoint conflicts on the 365 distinct registered comparisons."""
from collections import defaultdict
import subprocess
from capacity import rng_for
from copycheck import geometry,planted,link
from joined import scalar
from literalchart import schedule
from screen import R,KEYS,OUT,eyes,tables,it,json,time


def coord(pt):
    return pt[0]*150+pt[1]


def validate(cert,edges,points,physical,n):
    used=set()
    for item in cert:
        ids={v for i in item for v in points[i]} if physical else set(item)
        assert ids.isdisjoint(used)
        used.update(ids)
        if n==83:
            assert not scalar([edges[i] for i in item])
        else:
            assert not any(all(p[edges[i][1]]==edges[i][2][p[edges[i][0]]] for i in item)
                           for p in it.permutations(range(n)))


def execute(batch):
    data=[str(len(batch))]
    for n,edges,points in batch:
        data.append(f'{n} {len(edges)}')
        for (x,y,f,g),(i,j) in zip(edges,points):
            assert [g[z] for z in f]==list(range(n))
            data.append(' '.join(map(str,[x,y,i,j,*f])))
    res=subprocess.run(['generated/work_W649/packing'],text=True,check=True,
                       input='\n'.join(data)+'\n',stdout=subprocess.PIPE,timeout=850)
    lines=iter(res.stdout.splitlines())
    for n,edges,points in batch:
        answer=[]
        for physical in [False,True]:
            values=iter(map(int,next(lines).split()))
            a,b=next(values),next(values)
            cert=[[next(values) for _ in range(next(values))] for j in range(max(a,b))]
            assert next(values,None) is None
            validate(cert,edges,points,physical,n)
            answer.append([a,b,cert])
        yield answer
    assert next(lines,None) is None


def cost_table(masks,points,physical):
    moves=defaultdict(int)
    for i,mask in enumerate(masks):
        for k in mask:
            for v in (points[k] if physical else [k]):
                moves[v]|=1<<i
    options=set(moves.values())
    cost=[0]
    for mask in range(1,1<<len(masks)):
        bit=mask&-mask
        cost.append(1+min(cost[mask&~m] for m in options if m&bit))
    return cost


def row_bounds(masks,edges,costs,ok):
    full=(1<<len(masks))-1
    allowed=sum(1<<i for i,s in enumerate(masks) if ok(s))
    individual=[c[full^allowed] for c in costs]
    best=[c[full] for c in costs]
    subset=allowed
    while subset:
        losses=[c[full^subset] for c in costs]
        if any(v<w for v,w in zip(losses,best)):
            required=set().union(*(s for i,s in enumerate(masks) if subset>>i&1))
            if ok(required):
                best=list(map(min,zip(best,losses)))
        subset=(subset-1)&allowed
    assert all(v>=w for v,w in zip(best,individual))
    return individual,best


def tiny(rng):
    cases=[]
    for rep in range(120):
        n=2+rep%5
        labels=[rng.randrange(n) for _ in range(9)]
        points=[tuple(rng.sample(range(9),2)) for _ in range(2+rep%7)]
        edges=[]
        for i,j in points:
            f=rng.sample(range(n),n)
            edges.append((labels[i],labels[j],f,[f.index(x) for x in range(n)]))
        cases.append((n,edges,points))
    for (n,edges,points),certs in zip(cases,execute(cases)):
        masks=[set(rng.sample(range(len(points)),rng.randint(1,len(points)))) for _ in range(4)]
        costs=[cost_table(masks,points,p) for p in (False,True)]
        bad=[{i for i,(a,b,f,g) in enumerate(edges) if p[b]!=f[p[a]]}
             for p in it.permutations(range(n))]
        ok=lambda s:any(s.isdisjoint(errors) for errors in bad)
        _,row=row_bounds(masks,edges,costs,ok)
        for phys in [0,1]:
            if phys:
                optimum=next(k for k in range(10) if any(ok(
                    {j for j,t in enumerate(points) if set(t).isdisjoint(drop)})
                    for drop in it.combinations(range(9),k)))
            else:
                optimum=min(map(len,bad))
            assert max(row[phys],len(certs[phys][2]))<=optimum
            for mask,v in enumerate(costs[phys]):
                assert (v==0)==(mask==0)


def main():
    start=time.perf_counter()
    rng=rng_for('packing')
    tiny(rng)
    packet,_,_=eyes()
    rows=list(geometry().values())
    previous=json.loads((OUT/'copy.json').read_text())['minimum']
    out={k+str(j):[] for k in KEYS for j in range(10)}
    for g,group in enumerate([rows[:5],rows[5:]]):
        pairs=sorted(set(it.chain.from_iterable(group)))
        masks=[{pairs.index(pt) for pt in row} for row in group]
        points=[tuple(map(coord,pt)) for pt in pairs]
        coords=sorted(set(it.chain.from_iterable(pairs)))
        costs=[cost_table(masks,points,p) for p in (False,True)]
        for idx,key in enumerate(KEYS):
            base=tables(key)[0]
            batch=[]
            for j in range(10):
                enc,dec=schedule(key,j,base)
                batch.append((83,[link(packet,p,enc,dec) for p in pairs],points))
            enc,dec=schedule(key,idx%10,base)
            chart=rng.sample(R,83)
            fake=[[chart[enc[t][v]] for t,v in enumerate(line)]
                  for line in planted(packet,pairs,rng)]
            changed=set(rng.sample(coords,12))
            for corrupt in [False,True]:
                if corrupt:
                    for i,t in changed:
                        fake[i][t]=(fake[i][t]+1)%83
                batch.append((83,[link(fake,p,enc,dec) for p in pairs],points))
            for j,certs in enumerate(execute(batch)):
                edges=batch[j][1]
                def ok(indices):
                    return scalar([edges[i] for i in indices])
                individual,best=row_bounds(masks,edges,costs,ok)
                final=[max(len(v[2]),b) for v,b in zip(certs,best)]
                if j>=10:
                    limits=[sum(not changed.isdisjoint(p) for p in pairs),12] if j==11 else [0,0]
                    assert all(x<=y for x,y in zip(final,limits))
                else:
                    name=key+str(j)
                    assert all(ok(s)==bool(previous[name][i+(5 if g else 0)])
                               for i,s in enumerate(masks))
                    out[name].append([individual,best,final,certs])
            if time.perf_counter()-start>850:
                raise TimeoutError
            print(g,key,flush=True)
    for mode in 'CS':
        rows=[v for k,v in out.items() if k[3]==mode]
        print(mode)
        for unit in (0,1):
            print([(min(x),max(x)) for x in zip(*[[a[2][unit],b[2][unit],a[2][unit]+b[2][unit]]
                                                for a,b in rows])])
    elapsed=time.perf_counter()-start
    print(elapsed)
    (OUT/'packing.json').write_text(json.dumps(dict(bounds=out,seconds=elapsed),
                                               separators=(',',':'))+'\n')

if __name__=='__main__':
    main()
