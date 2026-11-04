"""Separate literal rank-list encoder for space reset members."""
from rsync997_common import *
from rsync997_reference import source_replay
from functools import lru_cache
@lru_cache(maxsize=None)
def wheel(j):
 if j%4 in[0,1,2]:return[pow(x,[3,5,81][j%4],83)for x in range(83)]
 rev=lambda x:sum(((x>>i)&1)*2**(6-i)for i in range(7))
 order=sorted(range(83),key=rev);return[order.index(x)for x in range(83)]
def encoder(j,key,pt):
 A=30 if j%2 else 27;mult=1+key//6889;initial=key//83%83;offset=key%83;u=[1,7,5,11,7,13,8,17][j];speed=[1,2,3,5,7,11,13,17][j]
 step=[1+(83*((u*a+j)%A))//A for a in range(A)];names=wheel(j);out=[]
 for text in pt:
  register=initial;last=None;body=[]
  for clock,a in enumerate(text):
   candidates=[(register+d)%83 for d in step];labels=[(r+1)%83 if r==last else r for r in candidates]
   assert len(set(labels))==A and last not in labels
   raw=labels[a];body.append((mult*names[raw]+offset)%83);last=raw
   register=(initial+speed*(clock+1))%83 if a==A-1 else raw
  out.append(body)
 return out
