"""Frozen 1032 proposals expressed as conjugated pull tables, without fitting."""
from cr1033_common import *
def readers(a,n=83):return [3*i for i in range(a)]if a<=27 else[n*i//a for i in range(a)]
def multiplier(a):return 7 if a==30 else 2
@functools.lru_cache(None)
def pull(model,n,a,x,k,letter):
 bank=list(range(0,2*a,2));rest=[p for p in range(n)if p not in bank];rs=readers(a,n);h=[-1]*n
 u=multiplier(a)if model=='READLACE'else 1
 for c in range(a):h[rs[c]]=2*((u*c+k)%a)
 other=iter(p for p in range(n)if p not in h)
 for p in range(n):
  if h[p]<0:h[p]=next(other)
 hi=[h.index(p)for p in range(n)];b=(letter+k)%a;perm=list(range(n))
 if b and not(model=='SPACECAST'and letter==a-1):
  route=rest[::2]+rest[1::2]if model=='RESERVEWEAVE'else rest
  for j,p in enumerate(route):perm[p]=route[(j+3*b+x)%len(route)]
  if model=='HINGESELECT':
   size=2+(b+x)%(a-1)
   for j,p in enumerate(bank[:size]):perm[p]=bank[size-1-j]
  else:
   for j,p in enumerate(bank):perm[p]=bank[(j+b+x)%a]
 physical=[(perm[p]+1)%n for p in range(n)]if model=='PRETURN'else[perm[(p+1)%n]for p in range(n)]
 out=tuple(hi[physical[h[p]]]for p in range(n));assert sorted(out)==list(range(n));return out
def table(model,n=83,a=27,mutant=None):
 data=bytearray()
 for x,k,z in itertools.product(range(a),repeat=3):
  row=list(pull(model,n,a,x,k,z))
  if mutant=='inverse_pull':row=[row.index(i)for i in range(n)]
  if mutant=='identity_zero'and(z+k)%a==0:row=list(range(n))
  if mutant=='swapped_letters':row=list(pull(model,n,a,x,k,(z+1)%a))
  data.extend(row)
 p=tablepath(model,n,a,mutant);p.write_bytes(data);return p
