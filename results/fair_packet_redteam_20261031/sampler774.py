"""Independently rebuilt abstract-key sampler and global-binding decoder wrapper."""
from common774 import *
import ctypes,random
_lib=None
def dl(k,ct,cap=20000,all_bindings=False):
 global _lib
 if _lib is None:
  _lib=ctypes.CDLL(str(D/'generated/libdecoder774.dylib'));_lib.decode774.restype=ctypes.c_int
 n=k['n'];a=k['a'];flat=flatten(ct);L=len(flat);starts=[]
 for row in ct:starts += [1]+[0]*(len(row)-1)
 arr=lambda xs:(ctypes.c_int*len(xs))(*xs)
 maxout=20000 if all_bindings else 1
 summary=arr([0]*4);texts=arr([0]*(maxout*L));maps=arr([0]*(maxout*n))
 count=_lib.decode774(n,a,L,cap,arr(flat),arr(starts),arr(k['read']),arr(flatten(k['actions'])),int(all_bindings),summary,texts,maps,maxout)
 out=dict(DL=summary[0],nodes=summary[1],capped=bool(summary[2]),bindings=summary[3],completions=[])
 for z in range(count):out['completions'].append(dict(text=list(texts[z*L:(z+1)*L]),binding=list(maps[z*n:(z+1)*n])))
 return out
def draw(p,r):
 # Same probability law, independently expressed: ordered readers, random bank,
 # independent within-bank permutations, Bernoulli output crossings and per-action rejection.
 n,a,f,m=p['n'],p['a'],p['f'],p['m'];sites=list(range(n));readers=r.sample(sites,a);bank=set(readers+r.sample([x for x in sites if x not in readers],f-a));other=set(sites)-bank
 S=list(range(n))
 for region in (sorted(bank),sorted(other)):
  perm=r.sample(region,len(region))
  for x,y in zip(region,perm):S[x]=y
 for x,y in zip(r.sample(sorted(bank),len(bank)),r.sample(sorted(other),len(other))):
  if r.random()<p['c']:S[x],S[y]=S[y],S[x]
 actions=[];recipes=[]
 for j in range(a):
  for attempt in range(100000):
   T=list(range(n));pairs=[]
   for _ in range(m):
    x=r.randrange(n);cross=r.random()<p['c'];region=(other if x in bank else bank) if cross else (bank if x in bank else other);y=r.choice(sorted(region-{x}));T[x],T[y]=T[y],T[x];pairs.append([x,y])
   U=[S[x] for x in T]
   if readers[j] not in [U[x] for x in readers]:break
  else:raise RuntimeError('action rejection cap')
  actions.append(U);recipes.append(pairs)
 naming=r.sample(sites,n);inverse=[naming.index(x) for x in sites]
 return dict(n=n,a=a,m=m,deck=sites,read=[naming[x] for x in readers],F=sorted(naming[x] for x in bank),S=[naming[S[inverse[x]]] for x in sites],actions=[[naming[u[inverse[x]]] for x in sites] for u in actions],pairs=[[[naming[x],naming[y]] for x,y in ps] for ps in recipes])
def crossing(k):
 F=set(k['F']);return any((x in F)!=(k['S'][x] in F) for x in range(k['n'])) or any((x in F)!=(y in F) for ps in k['pairs'] for x,y in ps)
def witness(k,completion):
 # binding maps observed label -> abstract initial card. Complete bijection canonically.
 b=completion['binding'].copy();free=[c for c in range(k['n']) if c not in b]
 for label in range(k['n']):
  if b[label]<0:b[label]=free.pop(0)
 inv=[b.index(c) for c in range(k['n'])];return {**k,'deck':inv}
def class_id(text):return objsha(canon(text))
def accepted(p,k,ct,res):
 if not res['completions']:return None
 comp=res['completions'][0];text=split(comp['text'],p['lengths'])
 if tree(text)!=p['prefix']:return None
 prob=probability(p,text)
 if prob<=0:return None
 key=witness(k,comp)
 assert legal(key,p) and physical_gather(key,text)==ct and physical_positions(key,text)==ct
 return dict(plaintext=canon(comp['text']),raw_plaintext=comp['text'],key=key,source=str(prob),physical_routines=2,class_id=class_id(comp['text']))
