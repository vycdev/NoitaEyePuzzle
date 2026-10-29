#!/usr/bin/env python3
"""Independent pull-deck and inverse-location machines for synthetic dose keys."""

def check_key(k):
    n=len(k['deck']); read=k['read']; A=len(read)
    if sorted(k['deck'])!=list(range(n)) or len(set(read))!=A or any(not 0<=p<n for p in read):
        raise ValueError('invalid deck or readers')
    if len(k['actions'])!=A or any(sorted(u)!=list(range(n)) for u in k['actions']):
        raise ValueError('invalid actions')
    if not A<n: raise ValueError('missing spare')
    return n,A,next(p for p in range(n) if p not in read)

def reader(k,h):
    r=k['read']; A=len(r)
    return [r[(sum(h)-a)%A] for a in range(A)] if k['id']=='LF4' else r

def forward(k,seq,decode=False):
    n,A,spare=check_key(k); deck=k['deck'][:]; last=None; h=[0,0,0]; out=[]; states=[]
    for v in seq:
        r=reader(k,h); bank=deck[:]; loc=deck.index(last) if last is not None else -1
        active=loc in r
        if active: bank[loc],bank[spare]=bank[spare],bank[loc]
        if decode:
            if v not in [bank[p] for p in r]: raise ValueError('unreadable face')
            a=next(i for i,p in enumerate(r) if bank[p]==v)
        else: a=v
        if not isinstance(a,int) or not 0<=a<A: raise ValueError('invalid letter')
        c=bank[r[a]]
        if c==last: raise ValueError('double output')
        states.append({'deck':deck[:], 'last':last, 'reader':r[a], 'nominal_hit':last is not None and deck[r[a]]==last,
                       'guard_swap':active, 'changed_emission':bank[r[a]]!=deck[r[a]], 'a':a,'c':c})
        out.append(a if decode else c);deck=[deck[p] for p in k['actions'][a]];last=c
        if k['id']=='LF4':h=h[1:]+[a]
    return out,states

def scatter(k,seq,decode=False):
    n,A,spare=check_key(k); inv=[]
    for act in k['actions']:
        m=[None]*n
        for destination,source in enumerate(act):m[source]=destination
        inv.append(m)
    pos=[None]*n
    for site,face in enumerate(k['deck']):pos[face]=site
    last=None;h=[0,0,0];out=[];states=[]
    for v in seq:
        r=reader(k,h); view=pos[:]; loc=pos[last] if last is not None else -1; active=loc in r
        if active:
            other=pos.index(spare);view[last],view[other]=spare,loc
        if decode:
            if v not in range(n) or view[v] not in r: raise ValueError('unreadable face')
            a=r.index(view[v])
        else:a=v
        if not isinstance(a,int) or not 0<=a<A: raise ValueError('invalid letter')
        c=view.index(r[a])
        if c==last:raise ValueError('double output')
        states.append({'pos':pos[:], 'last':last, 'reader':r[a], 'nominal_hit':last is not None and pos[last]==r[a],
                       'guard_swap':active, 'changed_emission':view.index(r[a])!=pos.index(r[a]), 'a':a,'c':c})
        out.append(a if decode else c);pos=[inv[a][p] for p in pos];last=c
        if k['id']=='LF4':h=h[1:]+[a]
    return out,states

def verify(k,pt,ct):
    if len(pt)!=len(ct):raise ValueError('length')
    a,s=forward(k,pt); b,t=scatter(k,pt); c,_=forward(k,ct,True);d,_=scatter(k,ct,True)
    if a!=ct or b!=ct or c!=pt or d!=pt:raise ValueError('physical mismatch')
    for x,y in zip(s,t):
        if any(x[z]!=y[z] for z in ('last','reader','nominal_hit','guard_swap','changed_emission','a','c')):raise ValueError('state disagreement')
        if any(y['pos'][face]!=site for site,face in enumerate(x['deck'])):raise ValueError('deck/location disagreement')
    return s
