"""Two independently implemented physical engines; no historical code."""

def naming(spec):
    n=spec['N']; return list(range(n)) if spec['name']=='identity' else list(range(n-1,-1,-1))

def primary_base(word,spec):
    n=spec['N']; amax=spec['A']; h=n//2; d=naming(spec); ds=[d[:]]; out=[]
    for a in word:
        out.append(d[a])
        d=d[h:]+d[:h]
        if a: b=(a+1)%amax; d[a],d[b]=d[b],d[a]
        ds.append(d[:])
    return out,ds

def primary_inverse(wire,spec,law):
    seq=wire if law=='B' else wire[::-1]
    n=spec['N']; h=n//2; d=naming(spec); out=[]
    for y in seq:
        a=d.index(y)
        if a>=spec['A']: return None
        out.append(a); d=d[h:]+d[:h]
        if a: b=(a+1)%spec['A']; d[a],d[b]=d[b],d[a]
    return out if law=='B' else out[::-1]

def primary_forward(word,spec,initial):
    d=initial[:]; ds=[d[:]]; out=[]; h=spec['N']//2
    for a in word:
        if a: b=(a+1)%spec['A']; d[a],d[b]=d[b],d[a]
        d=d[-h:]+d[:-h]; ds.append(d[:]); out.append(d[a])
    return dict(initial=initial,decks=ds,wire=out)

def primary(spec,law,fault='none'):
    w=spec['w']; inp=w[:] if law=='B' or fault=='omit_input' else w[::-1]
    if law=='E' and fault=='fixed_reset':
        f=primary_forward(w,spec,naming(spec)); raw=f['wire']; ds=f['decks']
        wire=raw[:]; q=[d[:] for d in ds]; inp=w[:]; kind='pre_inverse'
    else:
        raw,ds=primary_base(inp,spec); kind='post'
        wire=raw[:] if law=='B' or fault=='omit_output' else raw[::-1]
        q=[d[:] for d in (ds if law=='B' else ds[::-1])]
    dec=primary_inverse(wire,spec,law)
    if dec is None: re=None
    else:
        re,_=primary_base(dec if law=='B' else dec[::-1],spec)
        if law=='E': re=re[::-1]
    return dict(**spec,law=law,wire=wire,q=q,decoded=dec,reencrypted=re,
                trace=dict(input=inp,raw=raw,decks=ds,kind=kind),
                forward=primary_forward(w,spec,q[0]) if law=='E' else None)

def secondary_base(word,spec):
    n=spec['N']; amax=spec['A']; h=n//2
    loc=list(range(n)) if spec['name']=='identity' else list(range(n-1,-1,-1))
    decks=[]; wire=[]
    for t in range(len(word)+1):
        d=[None]*n
        for label,slot in enumerate(loc): d[slot]=label
        decks.append(d)
        if t==len(word): break
        a=word[t]; wire.append(loc.index(a)); updated=[]
        for slot in loc:
            s=(slot-h)%n
            if a:
                b=(a+1)%amax
                if s==a: s=b
                elif s==b: s=a
            updated.append(s)
        loc=updated
    return wire,decks

def secondary_inverse(wire,spec,law):
    n=spec['N']; h=n//2; loc=list(range(n))
    if spec['name']=='reversal': loc=loc[::-1]
    recovered=[]
    for label in (wire if law=='B' else reversed(wire)):
        reader=loc[label]
        if not 0<=reader<spec['A']: return None
        recovered.append(reader)
        for y in range(n):
            v=(loc[y]-h)%n
            if reader and v in (reader,(reader+1)%spec['A']):
                v=(reader+1)%spec['A'] if v==reader else reader
            loc[y]=v
    return recovered if law=='B' else recovered[::-1]

def secondary_forward(word,spec,initial):
    n=spec['N']; loc=[0]*n
    for slot,label in enumerate(initial): loc[label]=slot
    states=[initial[:]]; out=[]
    for a in word:
        for label in range(n):
            s=loc[label]
            if a and s in (a,(a+1)%spec['A']): s=(a+1)%spec['A'] if s==a else a
            loc[label]=(s+n//2)%n
        d=[0]*n
        for label,slot in enumerate(loc): d[slot]=label
        states.append(d); out.append(loc.index(a))
    return dict(initial=initial,decks=states,wire=out)

def secondary(spec,law,fault='none'):
    assert fault=='none'
    w=spec['w']; inp=w[:] if law=='B' else list(reversed(w))
    raw,ds=secondary_base(inp,spec); wire=raw[:] if law=='B' else list(reversed(raw))
    q=ds[:] if law=='B' else list(reversed(ds)); dec=secondary_inverse(wire,spec,law)
    if dec is None: re=None
    else:
        re,_=secondary_base(dec if law=='B' else list(reversed(dec)),spec)
        if law=='E': re=list(reversed(re))
    return dict(**spec,law=law,wire=wire,q=q,decoded=dec,reencrypted=re,
                trace=dict(input=inp,raw=raw,decks=ds,kind='post'),
                forward=secondary_forward(w,spec,q[0]) if law=='E' else None)
