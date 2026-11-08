"""Independent scalar puzzle replay for the three unchanged hosts."""
from sk1205_common import *
def config(host='M1-6'):
 c=read(ROOT/('results/m16eye_1202_20261108/DECODER_FREEZE1202.json'if host=='M1-6'else'results/rgate_1199_20261108/DECODER_FREEZE1199.json'))['model'].copy()
 c.update(host=host,alphabet=30 if host=='A30'else 27,carry=host=='CARRY',reverse=False,r=6 if host=='M1-6'else 3)
 c['source_order']='abcdefghijklmnopqrstuvwxyzåäö 'if host=='A30'else ABC
 return c
@lru_cache(None)
def rankmap(r):
 order=sorted(range(83),key=lambda z:(z.bit_count()%r,z));return tuple(order.index(z)for z in range(83))
def site(c,k,b,t,a,prev):
 base=t if t<49 else t-ALIGN[b]+k['offsets'][b];j=(base+(k['tau'][prev]if prev is not None else 0))%k['period'];h=j+k['period']*k['rank'];x=(k['multiplier']*pow(a+1,k['power'],83)+k['shift'])%83;z=(x+7*h+5)%83;s=rankmap(1+h%6)[z]
 if t>=49 and b:
  ex=2*b+1
  while math.gcd(ex,82)!=1:ex+=1
  s=(pow((s+3*b)%83,ex,83)+b*b)%83
 return s

def legal(c,k,s):return sorted(s)==list(range(83))and len(k['tau'])==c['alphabet']and all(v in range(c['r'])for v in k['tau'])and all(k[f]in c[g]for f,g in [('period','periods'),('rank','ranks'),('multiplier','multipliers'),('power','powers'),('shift','shifts')])and len(k['offsets'])==9 and all(v in c['body_offsets'][b]for b,v in enumerate(k['offsets']))
def encode(c,k,s,pt):
 assert legal(c,k,s);out=[];prev=None
 for b,row in enumerate(pt):
  if not c['carry']:prev=None
  rr=[]
  for t,a in enumerate(row):
   assert type(a)is int and a in range(c['alphabet']);rr.append(s[site(c,k,b,t,a,prev)]);prev=a
  out.append(rr)
 return out

def draw(c,seed):
 rng=random.Random(seed);k={f:rng.choice(c[g])for f,g in [('period','periods'),('rank','ranks'),('multiplier','multipliers'),('power','powers'),('shift','shifts')]};k['offsets']=[rng.choice(v)for v in c['body_offsets']];k['tau']=[rng.randrange(c['r'])for _ in range(c['alphabet'])];s=list(range(83));rng.shuffle(s);return k,s

def ties_hold(pt,classes):return all(len({pt[b][t]for b,t in cl})==1 for cl in classes)
def check(o,c,ct,classes=()):
 if o['status']=='SAT':
  assert encode(c,o['key']|dict(tau=o['tau'][:c['alphabet']]),o['sigma'],o['plaintext'])==ct
  assert ties_hold(o['plaintext'],classes)
