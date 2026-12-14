"""Cross-panel compatibility of the remaining P06-P18 conjunction."""
from collections import defaultdict
from copycheck import geometry,planted,support
from capacity import rng_for
from literalchart import schedule
from screen import R,OUT,eyes,tables,it,json,time


def pairs_ok(edges):
    groups=defaultdict(list)
    for a,b,f,g in edges:
        groups[min(a,b),max(a,b)].append(f if a<=b else g)
    for (a,b),fs in groups.items():
        if len(fs)==1 and a!=b:
            continue
        if not any((a==b)==(fs[0][x]==x) and all(f[x]==fs[0][x] for f in fs[1:]) for x in R):
            return False
    return True


def scalar(edges):
    links=defaultdict(list)
    for a,b,f,g in edges:
        links[a].append((b,f))
        links[b].append((a,g))
    todo=set(links)
    while todo:
        root=max(todo,key=lambda x:len(links[x]))
        for x in R:
            stack=[root]
            seen={root:x}
            used={x}
            valid=True
            while stack and valid:
                a=stack.pop()
                for b,f in links[a]:
                    z=f[seen[a]]
                    if b in seen:
                        if z!=seen[b]:
                            valid=False
                            break
                    elif z in used:
                        valid=False
                        break
                    else:
                        seen[b]=z
                        used.add(z)
                        stack.append(b)
            if valid:
                todo.difference_update(seen)
                break
        else:
            return False
    return True


def main():
    start=time.perf_counter()
    rng=rng_for('joined')
    packet,_,_=eyes()
    rows=geometry()
    pooled=sorted(set(it.chain.from_iterable(v for k,v in rows.items() if int(k[1:])>=6)))
    ids=[4,6,7,8]
    base=tables('BVLS')[0]
    sched=[schedule('BVLS',p,base) for p in range(10)]
    maps=[]
    for (i,t),(j,u) in pooled:
        maps.append((i,t,j,u,[[([b[u][x] for x in inv[t]],[a[t][x] for x in rev[u]])
                            for b,rev in sched] for a,inv in sched]))
    def build(data,phases):
        return [(data[i][t],data[j][u],*pairs[phases[i]][phases[j]]) for i,t,j,u,pairs in maps]

    for _ in range(24):
        plain=planted(packet,pooled,rng)
        chart=rng.sample(R,83)
        phases=[rng.randrange(10) for _ in plain]
        fake=[[chart[sched[phases[i]][0][t][x]] for t,x in enumerate(row)]
              for i,row in enumerate(plain)]
        edges=build(fake,phases)
        assert pairs_ok(edges) and scalar(edges) and min(support(edges))
    first=both=0
    for tup in it.product(range(10),repeat=4):
        edges=build(packet,dict(zip(ids,tup)))
        ok=pairs_ok(edges)
        first+=ok
        passed=ok and min(support(edges))>0
        assert passed==scalar(edges)
        both+=passed
    result=dict(pairs=len(pooled),first=first,components=both,seconds=time.perf_counter()-start)
    print(result)
    (OUT/'joined.json').write_text(json.dumps(result)+'\n')

if __name__=='__main__':
    main()
