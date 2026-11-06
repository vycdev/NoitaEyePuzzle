"""Five frozen hidden-step families for the cumulative-ring puzzle.

Every codebook has A distinct nonzero entries. Parameter entropy is log2 of
its finite domain, not a claim of identifiable key information.
"""
from fs1124_models import *
from functools import lru_cache
FAMS=['ADD','AFFINE','BANK','PERMUTE','SCALE']
@lru_cache(None)
def catalogue(model,family,n=83,A=27):
 base=steps(model,n,A);rng=random.Random(1121100000+1000*FAMS.index(family)+n*31+A)
 if family=='ADD':
  opts=[c for c in range(n) if all((d+c)%n for d in base)];opts.remove(0);rng.shuffle(opts);ps=[0]+opts
  return tuple(tuple((d+c)%n for d in base) for c in ps)
 if family=='AFFINE':
  opts=[(k,c) for k in range(1,n) if math.gcd(k,n)==1 for c in range(n) if all((k*d+c)%n for d in base)];opts.remove((1,0));rng.shuffle(opts)
  return tuple(tuple((k*d+c)%n for d in base) for k,c in [(1,0)]+opts)
 if family=='SCALE':
  opts=[k for k in range(2,n) if math.gcd(k,n)==1];rng.shuffle(opts)
  return tuple(tuple(k*d%n for d in base) for k in [1]+opts)
 if family=='PERMUTE':
  # First9source names; no physical step-set change at any rung.
  count=min(65536,math.factorial(min(9,A)));prefix=base[:min(9,A)];rest=base[min(9,A):]
  if n!=83:return tuple(p+rest for p in itertools.permutations(prefix))
  seen={base};out=[base]
  while len(out)<count:
   p=list(prefix);rng.shuffle(p);d=tuple(p)+rest
   if d not in seen:seen.add(d);out.append(d)
  return tuple(out)
 if family=='BANK':
  count=min(65536,math.factorial(n-1)//math.factorial(n-1-A))
  if n!=83:return (base,)+tuple(p for p in itertools.permutations(range(1,n),A) if p!=base)
  seen={base};out=[base]
  while len(out)<count:
   d=tuple(rng.sample(range(1,n),A))
   if d not in seen:seen.add(d);out.append(d)
  return tuple(out)
 raise ValueError(family)
def rungs(model,family,n=83,A=27):
 size=len(catalogue(model,family,n,A));counts=sorted({min(c,size) for c in [16,128,1024,8192,65536]})
 return [dict(index=i,count=c,bits=math.log2(c)) for i,c in enumerate(counts)]
def encode_d(model,q,pt,sigma,D,n=83,switch=49):
 out=[]
 for b,row in enumerate(pt):
  z=q;body=[];ph=chart(model,b,n)
  for t,a in enumerate(row):z=(z+D[a])%n;body.append(sigma[z if t<switch else ph[z]])
  out.append(body)
 return out
def decode_d(model,q,ct,sigma,D,n=83,switch=49):
 pos={g:x for x,g in enumerate(sigma)};lookup={d:a for a,d in enumerate(D)};out=[]
 for b,row in enumerate(ct):
  z=q;plain=[];inv={y:x for x,y in enumerate(chart(model,b,n))}
  for t,g in enumerate(row):
   x=pos[g] if t<switch else inv[pos[g]];a=lookup.get((x-z)%n)
   if a is None:return None
   plain.append(a);z=x
  out.append(plain)
 return out
def physical_literal_d(model,q,pt,sigma,D,n=83,switch=49):
 out=[]
 for b,row in enumerate(pt):
  ring=list(range(n));pointer=q;body=[]
  for t,a in enumerate(row):
   for _ in range(D[a]):pointer=(pointer+1)%n
   body.append(sigma[ring[pointer] if t<switch else list(chart(model,b,n))[ring[pointer]]])
  out.append(body)
 return out
