#!/Users/vycdev/eyeloop/venv/bin/python
"""Actual physical mutation probes using deterministic supplied artificial keys."""
import copy, json, random
from physical import transform
r=random.Random(645000000); n=83; count=27
rail=list(range(0,82,2)); other=[i for i in range(n) if i not in rail]
perms=[]; tapes=[]
for a in range(count):
    x=r.sample(rail,6); y=r.sample(other,6); pairs=list(zip(x[::2],x[1::2]))+list(zip(y[::2],y[1::2])); tapes.append(pairs)
    t=list(range(n))
    for i,j in pairs: t[i],t[j]=t[j],t[i]
    perms.append([(t[i]+1)%n for i in range(n)])
k={'deck':r.sample(range(n),n),'read':rail[:count],'S':[(i+1)%n for i in range(n)],'actions':perms,'kind':'RAIL','d':3,'guard':False,'spare':82}
seq=[r.randrange(count) for _ in range(200)]
baseline=transform(k,seq)[0]
def altered(mode):
    deck=k['deck'][:]; q=[-1]*3; out=[]
    for a in seq:
        shift=sum(v+1 for v in q if v>=0)
        if mode=='unshifted_queue': shift=sum(v for v in q if v>=0)
        out.append(deck[2*((a+shift)%41)])
        old=q.pop(0); q.append(a)
        if mode=='immediate_commit': old=a
        if old<0: act=k['S']
        elif mode=='wrong_composition':
            t=list(range(n))
            for x,y in tapes[old]: t[x],t[y]=t[y],t[x]
            act=[t[(i+1)%n] for i in range(n)]
        elif mode=='wrong_rail':
            t=list(range(n)); x,y=rail[0],other[0]; t[x],t[y]=t[y],t[x]
            act=[(t[i]+1)%n for i in range(n)]
        else: act=k['actions'][old]
        deck=[deck[p] for p in act]
    return out
res={mode:sum(a!=b for a,b in zip(baseline,altered(mode))) for mode in ['unshifted_queue','immediate_commit','wrong_composition','wrong_rail']}
assert all(v>0 for v in res.values())
assert transform(k,baseline,decode=True,inverse=True)[0]==seq
print(json.dumps({'status':'PASS','seed':645000000,'length':len(seq),'mismatch_characters':res,'scope':'artificial R_6_3-shaped supplied key; no source or producer RNG claim'},indent=2))
