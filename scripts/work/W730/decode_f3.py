"""Literal W672-I free-position exchange (no free-card movement) along found general-interleaving schedules (retain)."""
import sys, json, random
sys.path.insert(0,'C:/Users/Vycto/eyeopus/W730')
from w730lib import *
from f3b import greedy
wires=load_wires(); C0=[r[0] for r in wires]
D,_=deal(82); D9,_=deal(9)
def decode(B,P,path):
    d=list(B); pos={c:i for i,c in enumerate(d)}; ptr=[0]*9; out=[[] for _ in range(9)]
    for m in path:
        y=P[m][ptr[m]]; ptr[m]+=1; x=pos[y]
        if x>=74: return None
        out[m].append(x)
        h=74+m; d[x],d[h]=d[h],d[x]; pos[d[x]]=x; pos[d[h]]=h
    return out
def encode(B,X,path):
    d=list(B); ptr=[0]*9; out=[[] for _ in range(9)]
    for m in path:
        x=X[m][ptr[m]]; ptr[m]+=1; out[m].append(d[x]); h=74+m; d[x],d[h]=d[h],d[x]
    return out
res=[]
f3=json.load(open('f3b_eyes.json'))
scheds=[]
for key,path in f3['_paths'].items():
    if 'retain' in key: scheds.append((key,path))
rng=random.Random(7302)
for s0 in (1,16):
    P=[r[s0:] for r in wires]; k=0
    while k<10:
        ok,path,_=greedy(C0,P,True,rng,'behind')
        if ok: scheds.append((f'c{s0} retain extra{k}',path)); k+=1
for key,path in scheds:
    s0=int(key.split()[0][1:]); P=[r[s0:] for r in wires]
    for Bn,B in (('D9',D9),('D',D)):
        X=decode(B,P,path)
        re=encode(B,X,path)==P
        nd=[len(set(x)) for x in X]
        res.append(dict(schedule=key,B=Bn,distinct=nd,min_distinct=min(nd),reencrypt=re))
        print(key,Bn,nd,re)
json.dump(res,open('decode_f3.json','w'),indent=0)
print('min over all',min(r['min_distinct'] for r in res),'max',max(max(r['distinct']) for r in res), 'n',len(res))
