"""Remove fixed position restrictions and independently check the NC screen."""
from broad import *
from extra import audit, from_key

def checks():
    at=Counter()
    for lang,law in C.CELLS:
        for i in range(12):
            r,tx,key,size=from_key(lang,law,i,'W819-ends')
            ps=r.sample(range(9),8)
            plants=[]
            for j,(p,q) in enumerate(zip(ps[::2],ps[1::2])):
                while True:
                    a,b=(r.randrange(33,L[u]-43) for u in (p,q))
                    if a!=b:break
                seq=tx[p][a:a+44]
                x=[0,43,1,42][j]
                seq[x]=(seq[x]+r.randrange(1,size))%size
                tx[q][b:b+44]=seq
                if p>q:p,q,a,b=q,p,b,a
                plants.append((p,a+1,q,b+1,x+1,1))
                at[x]+=1
            z=C.encode(law,key,tx,True)
            s=MENU[i%4]
            g=convert(z,D,BASE,s)
            assert convert(g,D,BASE,s,True)==z
            o=checked(z,44,0,1)
            assert set(plants)<=set(o) and set(plants)<=set(audit(z,44,o))
    return at

def tally(opts):
    edges=tuple(sorted({(p,q) for p,a,q,b,j,nc in opts}))
    n=pairing(edges)
    if n>=3:assert report(opts)['disjoint']==n
    return n

def group2(mode,wire,prior,deadline):
    stop,start,width,kind=mode
    dist=[Counter() for _ in range(6)]
    counts=[0]*6
    best=[None]*6
    h=hashlib.sha256()
    for delay in ([4095] if stop==83 else range(4096)):
        if delay%32==0 and time.perf_counter()>deadline:raise TimeoutError()
        raw=decode(wire,mode,delay)
        assert raw is not None
        rows=bodies(raw)
        o=checked(rows,44,0,start)
        weaker=audit(rows,44,o)
        good=[v for v in o if v[-1]]
        choices=[o,weaker,good]
        choices+=[[t for t in values if min(t[1],t[3])>=50 and (not t[4] or 11<=t[4]<=34)]
                  for values in choices]
        for j,v in enumerate(choices):
            k=tally(v)
            dist[j][k]+=1
            counts[j]+=len(v)
            if not best[j] or k>best[j][0]:
                best[j]=[k,delay,report(v)['examples']]
        h.update(raw)
        h.update(struct.pack('<4I',*features(choices[3])))
    assert h.hexdigest()==prior['sha256']
    return dict(mode=mode,total=prior['total'],disjoint=dist,placements=counts,best=best,sha256=h.hexdigest())

if __name__=='__main__':
    t=time.perf_counter()
    meta={'controls':checks(),'groups':[]}
    print(meta,flush=True)
    wire=b''.join(map(bytes,I.E))
    for row in json.loads((OUT/'broad.json').read_text())['groups']:
        if row['mode'][2]!=82:
            assert row['legal']==0
            continue
        try:rec=group2(row['mode'],wire,row,t+1800)
        except TimeoutError:break
        print(row['mode'],rec['placements'],[max(d) for d in rec['disjoint']],time.perf_counter()-t,flush=True)
        meta['groups'].append(rec)
        meta['seconds']=time.perf_counter()-t
        save('relax.json',meta)
