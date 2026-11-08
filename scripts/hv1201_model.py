"""Literal HOSTVAR encoder written from published puzzle equations."""
from hv1201_common import *
def config(variant='BASE'):
 c=read(ROOT/'results/rgate_1199_20261108/DECODER_FREEZE1199.json')['model'].copy();c.update(variant=variant,alphabet=26 if variant=='A26'else 30 if variant=='A30'else 27,carry=variant=='CARRY',reverse=variant=='RTL');return c
@lru_cache(None)
def rankmap(r):
 order=sorted(range(83),key=lambda z:(z.bit_count()%r,z));return tuple(order.index(z)for z in range(83))
def site(c,k,b,t,a,prev):
 base=t if t<49 else t-ALIGN[b]+k['offsets'][b];j=(base+(k['tau'][prev]if prev is not None else 0))%k['period'];h=j+k['period']*k['rank'];x=(k['multiplier']*pow(a+1,k['power'],83)+k['shift'])%83;z=(x+7*h+5)%83;s=rankmap(1+h%6)[z]
 if t>=49 and b:
  e=2*b+1
  while math.gcd(e,82)!=1:e+=1
  s=(pow((s+3*b)%83,e,83)+b*b)%83
 return s
def legal(c,k,s):return sorted(s)==list(range(83))and len(k['tau'])==c['alphabet']and all(v in range(3)for v in k['tau'])and all(k[f]in c[g]for f,g in [('period','periods'),('rank','ranks'),('multiplier','multipliers'),('power','powers'),('shift','shifts')])and len(k['offsets'])==9 and all(v in c['body_offsets'][b]for b,v in enumerate(k['offsets']))
def encode(c,k,s,pt):
 assert legal(c,k,s);out=[];prev=None
 for b,row in enumerate(pt):
  if not c['carry']:prev=None
  seq=row[::-1]if c['reverse']else row;rr=[]
  for t,a in enumerate(seq):
   assert type(a)is int and a in range(c['alphabet']);rr.append(s[site(c,k,b,t,a,prev)]);prev=a
  out.append(rr[::-1]if c['reverse']else rr)
 return out
def draw(c,seed):
 rng=random.Random(seed);k={f:rng.choice(c[g])for f,g in [('period','periods'),('rank','ranks'),('multiplier','multipliers'),('power','powers'),('shift','shifts')]};k['offsets']=[rng.choice(v)for v in c['body_offsets']];k['tau']=[rng.randrange(3)for _ in range(c['alphabet'])];s=list(range(83));rng.shuffle(s);return k,s
def check(o,c,ct):
 if o['status']=='SAT':assert encode(c,o['key']|dict(tau=o['tau']),o['sigma'],o['plaintext'])==ct
