"""Anonymous copies under panel-specific starting letters."""
from capacity import rng_for
from copycheck import geometry,planted,support
from literalchart import schedule
from screen import R,KEYS,OUT,eyes,it,json,tables,time


def paths(edges):
    # At most one outgoing and one incoming edge per label after deduplication.
    outgoing={}
    incoming={}
    for a,b,f,g in edges:
        assert outgoing.setdefault(a,(b,[]))[0]==b and incoming.setdefault(b,a)==a
        outgoing[a][1].append(f)
    visited=set()
    for root in sorted(set(outgoing)-set(incoming))+sorted(outgoing):
        if root in visited:
            continue
        chain=[]
        a=root
        while a in outgoing and a not in visited:
            visited.add(a)
            a,actions=outgoing[a]
            chain.append(actions)
        loop=a==root
        assert loop or a not in outgoing
        for x in R:
            y=x
            used={x}
            for offset,actions in enumerate(chain):
                z=actions[0][y]
                if any(f[y]!=z for f in actions[1:]):
                    break
                if loop and offset==len(chain)-1:
                    if z!=x:
                        break
                elif z in used:
                    break
                used.add(z)
                y=z
            else:
                break
        else:
            return False
    return True


def compatible(group):
    domains={i:set(range(10)) for pair in group for i in pair}
    size=-1
    while size!=sum(map(len,domains.values())):
        size=sum(map(len,domains.values()))
        for (i,j),allowed in group.items():
            opts={(x,y) for x,y in allowed if x in domains[i] and y in domains[j]}
            domains[i]&={x for x,y in opts}
            domains[j]&={y for x,y in opts}
    ok=all(domains.values())
    count=0
    for tup in it.product(range(10),repeat=len(domains)):
        vals=dict(zip(domains,tup))
        if all((vals[i],vals[j]) in allowed for (i,j),allowed in group.items()):
            assert all(x in domains[i] for i,x in vals.items())
            count+=1
    assert ok or count==0
    return ok,count


def main():
    start=time.perf_counter()
    rng=rng_for('starts')
    packet,_,_=eyes()
    rows=list(geometry().values())
    old=json.loads((OUT/'copy.json').read_text())['minimum']
    out={}
    for key in KEYS:
        base=tables(key)[0]
        schedules=[schedule(key,p,base) for p in range(10)]
        plain=planted(packet,sum(rows,[]),rng)
        phases=[rng.randrange(10) for _ in plain]
        chart=rng.sample(R,83)
        fake=[[chart[schedules[phases[i]][0][t][x]] for t,x in enumerate(row)]
              for i,row in enumerate(plain)]
        profiles=[]
        groups=[{},{}]
        for no,pairs in enumerate(rows):
            i,j=pairs[0][0][0],pairs[0][1][0]
            options=set()
            for a,b in it.product(range(10),repeat=2):
                front,inv=schedules[a]
                back,rev=schedules[b]
                edges=[]
                for (_,t),(_,u) in pairs:
                    f=[back[u][x] for x in inv[t]]
                    g=[front[t][x] for x in rev[u]]
                    edges.append((packet[i][t],packet[j][u],f,g))
                ok=paths(edges)
                assert ok==(min(support(edges))>0)
                if a==b:
                    assert ok==bool(old[key+str(a)][no])
                if ok:
                    options.add((a,b))
                if (a,b)==(phases[i],phases[j]):
                    control=[(fake[i][t],fake[j][u],f,g)
                             for ((_,t),(_,u)),(_,_,f,g) in zip(pairs,edges)]
                    assert min(support(control))>0
                    assert all(f[chart.index(x)]==chart.index(y) for x,y,f,g in control)
                    if len({x for x,y,f,g in control})==len({y for x,y,f,g in control})==len({(x,y) for x,y,f,g in control}):
                        assert paths(control)
            profiles.append(len(options))
            d=groups[int(no>=5)]
            d[i,j]=options & d.get((i,j),options)
        out[key]=[profiles,[compatible(g) for g in groups]]
        print(key,out[key][1],flush=True)
    elapsed=time.perf_counter()-start
    print(elapsed)
    (OUT/'starts.json').write_text(json.dumps(dict(bounds=out,seconds=elapsed))+'\n')

if __name__=='__main__':
    main()
