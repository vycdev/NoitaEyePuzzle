#!/usr/bin/env python3
"""Deterministic full-packet physical sensitivity rehearsal, synthetic keys only."""
import json, random
from pathlib import Path
from diagnostic596 import replay,masks
P=Path(__file__).resolve().parent/'generated'
rng=random.Random(596_302)
N=83; A=27; d=3
S=list(range(N));rng.shuffle(S)
actions=[]
for a in range(A):
    t=list(range(N))
    for _ in range(6):
        i,j=rng.sample(range(N),2);t[i],t[j]=t[j],t[i]
    actions.append([S[i] for i in t])
read=list(range(N));rng.shuffle(read);read=read[:A]
k=dict(kind='QT',deck=list(range(N)),read=read,spare=next(i for i in range(N) if i not in read),guard=True,S=S,actions=actions,d=d)
# Full 1027-character packets with first three bodies sharing a suffix.
# Locate a genuine selected guard mismatch; only test its predeclared signature.
for attempt in range(5000):
    tail=[rng.randrange(A) for _ in range(100)]
    prefixes=[[rng.randrange(A) for _ in range(14)] for _ in range(3)]
    pt=[p+tail for p in prefixes]
    traces=[replay(k,p)[1] for p in pt]
    mm=[masks(pt[a],pt[b],traces[a],traces[b],d,0,True) for a,b in ((0,1),(1,2),(0,2))]
    if any(x['selected'] for x in mm) and all(x['F'] for x in mm):
        outs=[replay(k,p)[0] for p in pt]
        if all(sum(u==v for u,v in zip(outs[a][22:],outs[b][22:]))*4 <= 92 for a,b in ((0,1),(1,2),(0,2))):break
else:raise AssertionError('physical plant search exhausted')
# 3*114 + 5*114 + 115 = 1027 characters.
pt+= [[rng.randrange(A) for _ in range(114)] for _ in range(5)]
pt+= [[rng.randrange(A) for _ in range(115)]]
assert sum(map(len,pt))==1027
ct=[];T=[]
for seq in pt:
    c,t=replay(k,seq);ct.append(c);T.append(t)
checks=[]
for (a,b),m in zip(((0,1),(1,2),(0,2)),mm):
    for x in sorted(m['F']):
        assert x not in m['G']; checks.append(['F_ONLY',a,b,x])
    for x in sorted(m['G']):
        assert x not in m['F']; checks.append(['G_ONLY',a,b,x,int(x in m['selected'])])
assert any(x[0]=='G_ONLY' and x[-1] for x in checks)
payload={'key':k,'pt':pt,'S':ct,'pair_signatures':checks,'attempt':attempt,'common_run_start':14,'scope':'physical mask signatures; support sensitivity is checked separately against detector and own reducer'}
(P/'physical_plant.json').write_text(json.dumps(payload,separators=(',',':'))+'\n')
print(json.dumps({'attempt':attempt,'characters':sum(map(len,pt)),'F':sum(x[0]=='F_ONLY' for x in checks),'G':sum(x[0]=='G_ONLY' for x in checks),'selected_G':sum(x[0]=='G_ONLY' and x[-1] for x in checks)}))
