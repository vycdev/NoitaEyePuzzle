"""B: independent prefix sums, inverse powers, prefix-source observer."""
def build(spec,mode,m,fault=None):
    n,a=spec['N'],spec['A']; src=spec['source']; law=spec['law']; name=spec['name']
    m.add('coord',1000*(len(src)+1)+10*n) # pays every prefix/list reconstruction
    digits=[]; old=[0]+src[:-1]
    for x,z in zip(src,old):
        d=x if law=='DIRECT' else (x-z+a)%a
        if law=='DIFF' and mode=='M1': d=(x+z)%a
        if law=='DIRECT' and mode=='M2': d=(1+x)%a
        digits.append(d); m.add('occ',1); m.add('coord',12)
    prefix=0; coords=[]
    for t,d in enumerate(digits,1):
        prefix+=d; coords.append((t+prefix)%n); m.add('coord',4)
    def label(q): return q if name=='identity' else (q*q*q+7)%n
    assert len({label(q) for q in range(n)})==n; m.add('coord',n)
    wires=[label(q) for q in coords]
    states=[[old[i],([0]+coords)[i],x,coords[i]] for i,x in enumerate(src)]
    # Multiplicative exponent inverse of cube for these literal prime fields.
    exponent=pow(3,-1,n-1)
    unlabelled=[y if name=='identity' else pow((y-7)%n,exponent,n) for y in wires]
    ds=[(q-r-1+n)%n for q,r in zip(unlabelled,[0]+unlabelled[:-1])]
    recovered=[]; cumulative=0
    for d in ds:
        cumulative+=d; recovered.append(cumulative%a if law=='DIFF' else d)
        m.add('occ',1); m.add('coord',12)
    invstates=[[([0]+recovered)[i],([0]+unlabelled)[i],x,unlabelled[i]] for i,x in enumerate(recovered)]
    rd=[x if law=='DIRECT' else (x-z)%a for x,z in zip(recovered,[0]+recovered[:-1])]
    rp=[]; acc=0
    for t,d in enumerate(rd,1):
        acc+=d; rp.append((t+acc)%n); m.add('occ',1); m.add('coord',12)
    replay=dict(b=rd,q=rp,y=[label(q) for q in rp],state=[
        [([0]+recovered)[i],([0]+rp)[i],x,rp[i]] for i,x in enumerate(recovered)])
    expected=[x if law=='DIRECT' else (x-z)%a for x,z in zip(src,[0]+src[:-1])]
    obs=dict(inverse=all(d<a for d in ds) and recovered==src,replay=replay['y']==wires,
             nodouble=len(wires)<2 or all(wires[i-1]!=wires[i] for i in range(1,len(wires))),
             original_action=expected==digits)
    m.add('occ',2); m.add('coord',20*len(src)+n)
    return dict(spec=spec,physical=dict(b=digits,q=coords,y=wires,state=states),
                inverse=dict(source=recovered,b=ds,state=invstates,valid=all(d<a for d in ds)),
                replay=replay,observer=obs)

def finish(rows,m):
    pairs=[]
    keys=sorted({(r['spec']['N'],r['spec']['A'],r['spec']['name'],r['spec']['law']) for r in rows if r['spec']['pair']})
    for n,a,name,law in keys:
        group=[r for r in rows if (r['spec']['N'],r['spec']['A'],r['spec']['name'],r['spec']['law'])==(n,a,name,law) and r['spec']['pair']]
        z=next(r for r in group if r['spec']['role']=='zero'); w=next(r for r in group if r['spec']['role']=='wrap')
        start=-8
        pairs.append(dict(N=n,A=a,name=name,law=law,h=(n+a-2)//(a-1),
                          clocks=list(range(len(z['spec']['source'])-7,len(z['spec']['source'])+1)),
                          wire_equal=z['physical']['y'][start:]==w['physical']['y'][start:],
                          source_different=z['spec']['source'][start:]!=w['spec']['source'][start:]))
        m.add('occ',1); m.add('coord',100*len(rows)+1000)
    summary={'rows':len(rows),'events':0,'epsilon':0,'bad':0,'inverse_bad':0,'action_bad':0,'replay_bad':0,'doubles':0}
    for r in rows:
        size=len(r['spec']['source']); o=r['observer']
        summary['events']+=size; summary['epsilon']+=int(size==0); summary['bad']+=int(False in o.values())
        for key,flag in [('inverse_bad','inverse'),('action_bad','original_action'),('replay_bad','replay'),('doubles','nodouble')]:
            summary[key]+=int(not o[flag])
        m.add('occ',9); m.add('coord',12)
    return pairs,summary
