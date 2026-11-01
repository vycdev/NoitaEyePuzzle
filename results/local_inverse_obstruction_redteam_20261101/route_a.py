"""A: chronological state, dictionary inverse, direct replay and observer."""
def physical(src,n,a,name,law,mode,m,fault=None):
    rho=[q if name=='identity' else (q**3+7)%n for q in range(n)]
    m.add('coord',n)
    assert len(set(rho))==n
    s=0; p=1 if fault=='reset' else 0
    bs=[]; qs=[]; ys=[]; states=[]
    for i,x in enumerate(src):
        m.add('occ',1); m.add('coord',12)
        b=(x-s)%a if law=='DIFF' else x
        if mode=='M1' and law=='DIFF': b=(x+s)%a
        if mode=='M2' and law=='DIRECT': b=(x+1)%a
        if fault=='action' and i==0: b=(b+1)%a
        q=(p+1+b)%n
        y=rho[q]
        if fault=='naming': y=(y+1)%n
        states.append([s,p,x,q]); bs.append(b); qs.append(q); ys.append(y)
        s=x; p=q
    return dict(b=bs,q=qs,y=ys,state=states)

def inverse(ys,n,a,name,law,m,fault=None):
    reverse={q if name=='identity' else (q**3+7)%n:q for q in range(n)}
    m.add('coord',n)
    s=0; p=0; out=[]; ds=[]; states=[]; valid=True
    for i,y in enumerate(ys):
        m.add('occ',1); m.add('coord',12)
        q=reverse[y]; d=(q-p-1)%n
        if d>=a: valid=False
        x=(s+d)%a if law=='DIFF' else d
        if fault=='inverse' and i==0: x=(x+1)%a
        states.append([s,p,x,q]); out.append(x); ds.append(d); s=x; p=q
    return dict(source=out,b=ds,state=states,valid=valid)

def build(spec,mode,m,fault=None):
    m.add('occ',1)
    src=spec['source']; n=spec['N']; a=spec['A']; name=spec['name']; law=spec['law']
    m.add('coord',1000*(len(src)+1)+10*n) # inclusive list/state/comparison overhead
    phy=physical(src,n,a,name,law,mode,m,fault)
    inv=inverse(phy['y'],n,a,name,law,m,fault)
    replay=physical(inv['source'],n,a,name,law,'original',m)
    previous=0; original=[]
    for x in src:
        m.add('coord',4); original.append((x-previous)%a if law=='DIFF' else x); previous=x
    obs=dict(inverse=inv['valid'] and inv['source']==src,
             replay=replay['y']==phy['y'],nodouble=all(x!=y for x,y in zip(phy['y'],phy['y'][1:])),
             original_action=original==phy['b'])
    m.add('coord',4*len(src)); m.add('occ',1)
    return dict(spec=spec,physical=phy,inverse=inv,replay=replay,observer=obs)

def finish(rows,m):
    pairs=[]
    groups={}
    for row in rows:
        m.add('occ',1)
        s=row['spec']
        if s['pair']:
            groups.setdefault((s['N'],s['A'],s['name'],s['law']),{})[s['role']]=row
    for (n,a,name,law),g in sorted(groups.items()):
        z,w=g['zero'],g['wrap']; h=(n+a-2)//(a-1)
        yt=z['physical']['y'][h:]; wt=w['physical']['y'][h:]
        pairs.append(dict(N=n,A=a,name=name,law=law,h=h,clocks=list(range(h+1,h+9)),
                          wire_equal=yt==wt,source_different=z['spec']['source'][h:]!=w['spec']['source'][h:]))
        m.add('occ',1); m.add('coord',40)
    summary=dict(rows=len(rows),events=sum(len(r['spec']['source']) for r in rows),
                 epsilon=sum(not r['spec']['source'] for r in rows),
                 bad=sum(not all(r['observer'].values()) for r in rows),
                 inverse_bad=sum(not r['observer']['inverse'] for r in rows),
                 action_bad=sum(not r['observer']['original_action'] for r in rows),
                 replay_bad=sum(not r['observer']['replay'] for r in rows),
                 doubles=sum(not r['observer']['nodouble'] for r in rows))
    m.add('occ',8*len(rows)); m.add('coord',8*len(rows))
    return pairs,summary
