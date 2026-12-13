from sat import *
from subsets import subsets
from frontier import trade

def alternate(g,base,rng):
    # Exchange clique entries for common neighbors.
    q=base[:]
    for _ in range(10):
        rng.shuffle(q)
        n=rng.randrange(1,6)
        mask=sum(1<<v for v in g)
        for v in q[n:]:mask&=g[v]
        new=q[n:]
        while mask:
            v=rng.choice(list(bits(mask)))
            new.append(v)
            mask&=g[v]
        if len(new)>=len(q):q=new
    return q

def close(frame,t):
    start=time.perf_counter()
    x=[s[t:] for s in inputs()]
    d={int(k):v for k,v in json.loads((TMP/(frame+'_partial.json')).read_text()).items()}
    for m,xs in subsets(x):
        item=d[m]
        q,groups=item['clique'],item['groups']
        g,p=events(xs)
        if len(groups)>len(q) and 'rup' not in item:
            if frame=='payload':
                if m==417:
                    sol,proof=cdcl(cnf(g,q,31),2500)
                    assert sol
                    groups=[[v] for v in q]
                    for v in g:
                        if v not in q:
                            groups[next(i for i in range(31) if 1+v*31+i in sol)].append(v)
                else:
                    found,proof=json.loads((TMP/f'branch{m}.json').read_text())
                    if found:groups=found
                    else:
                        scale,w=proof
                        item['weights']=[scale,w]
                        if m==390:
                            # Restriction of the body coloring is legal on payloads.
                            groups=json.loads((OUT/'body_exact.json').read_text())['costs'][str(m)]['groups']
                            groups=[[v for v in c if v in g] for c in groups]
                        assert sum(w.values())>(len(groups)-1)*scale
                item.update(groups=groups,lo=len(groups))
                verify(xs,q,groups)
                continue
            rng=seed(frame+'close',m)
            for i in range(60):
                a=alternate(g,q,rng)
                try:d[m]=exact(xs,dict(clique=a,groups=groups),m)
                except TimeoutError:continue
                print(frame,m,i,len(d[m]['groups']),flush=True)
                break
            else:raise TimeoutError(m)
        verify(xs,d[m]['clique'],d[m]['groups'])
        assert len(d[m]['groups'])==d[m]['lo']
    front=trade({m:v['lo'] for m,v in d.items()})
    print(frame,front,Counter(len(v.get('rup',[])) for v in d.values()),time.perf_counter()-start,flush=True)
    (OUT/(frame+'_exact.json')).write_text(json.dumps(dict(costs=d,front=front),separators=(',',':'))+'\n')
if __name__=='__main__':
    close('body',0)
    close('payload',1)
