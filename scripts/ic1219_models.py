"""Public entrance charts on pinned1217 hybrids; no inherited initializers."""
from ic1219_common import *
defs(ROOT/'scripts/m108_1216_models.py',{'boundaries','local','rotate7','atlas','pattern'},globals())
def context(d,s):
 if d['law']=='CARRY':return s%3
 p,r=divmod(s,3);return (p+2*r+p*r)%3 if d['law']=='BILINEAR9' else (p+2*r+r*r)%3

def advance(d,s,a):return a if d['law']=='CARRY' else 3*(a%3)+s//3

@lru_cache(None)
def chart(kind,b):
 n=b+1
 if kind=='SHIFT':return tuple((z+n)%83 for z in range(83))
 if kind=='SQUARE':return tuple((z+n*n)%83 for z in range(83))
 if kind=='REFLECT':return tuple((-z+n)%83 for z in range(83))
 if kind=='TRIANGLE':return tuple((z+n*(n+1)//2)%83 for z in range(83))
 lens={'CYCLE41_42':(41,42),'CYCLE27_28_28':(27,28,28)}[kind];out=[];off=0
 for ln in lens:out.extend(off+(z+n)%ln for z in range(ln));off+=ln
 return tuple(out)
def designs():
 old=read(ROOT/'results/atlascarry_1217_20261109/HYBRIDS1217.json')['hosts'];out=[]
 for j,(base,kind) in enumerate([('CARRY_BUTTERFLY','SHIFT'),('CARRY_SWAP','SQUARE'),('CARRY_BUTTERFLY','REFLECT'),('CARRY_SWAP','CYCLE41_42'),('CARRY_BUTTERFLY','CYCLE27_28_28'),('CARRY_SWAP','TRIANGLE')]):
  d=next(x.copy() for x in old if x['name']==base);d.update(name='ISO_'+kind+'_'+base.removeprefix('CARRY_'),parent=base,chart=kind,order=j,extra_bits=0,extra_keys=1,mechanical_bits=4,mechanical_keys=16,credit='SCOPED_NEW_COMPOSITION' if kind.startswith('CYCLE') else 'EXTENSION',reset='At BOS,28,36 reset state/clock0 and common chartId; at ALIGN[b] reset state/clock0 and select fixed public chart T_b for the remainder of that body.',formula='output=sigma(T_b(atlas(index,k,local)[slot])) after copied-core entrance; otherwise unchanged1217. T_b is fixed, not keyed; S2 plaintext ties retained.');out.append(d)
 return out

def physical(d,k,b,t,s,a):
 q=context(d,s);z=atlas(d['index'],k,local(b,t))[3*a+q if d['index']%2==0 else a+27*q]
 return chart(d['chart'],b)[z] if t>=ALIGN[b] and 'chart' in d else z
emit=physical

def encode(d,k,sigma,pt):
 assert k in d['orientation_keys'] and sorted(sigma)==list(range(83));out=[]
 for b,row in enumerate(pt):
  s=0;rr=[]
  for t,a in enumerate(row):
   if t in boundaries(b):s=0
   rr.append(sigma[physical(d,k,b,t,s,a)]);s=advance(d,s,a)
  out.append(rr)
 return out

def replay(d,k,sigma,pt):
 """Scalar replay builds chart arithmetic independently of chart()/physical()."""
 out=[]
 for b,row in enumerate(pt):
  prev=prev2=0;origin=0;rr=[]
  for t,a in enumerate(row):
   if t in (0,28,36,ALIGN[b]):prev=prev2=0;origin=t
   q=prev%3 if d['law']=='CARRY' else (prev+2*prev2+(prev*prev2 if d['law']=='BILINEAR9' else prev2*prev2))%3
   slot=3*a+q if d['index']%2==0 else a+27*q;z=atlas(d['index'],k,t-origin)[slot]
   if t>=ALIGN[b] and 'chart' in d:
    n=b+1;kind=d['chart']
    if kind=='SHIFT':z=(z+n)%83
    elif kind=='SQUARE':z=(z+n*n)%83
    elif kind=='REFLECT':z=(-z+n)%83
    elif kind=='TRIANGLE':z=(z+n*(n+1)//2)%83
    else:
     off=0
     for ln in ((41,42) if kind=='CYCLE41_42' else (27,28,28)):
      if z<off+ln:z=off+(z-off+n)%ln;break
      off+=ln
   rr.append(sigma[z]);prev2,prev=prev%3,a if d['law']=='CARRY' else a%3
  out.append(rr)
 return out

def draw(seed,d):
 rng=random.Random(seed);return rng.randrange(16),rng.sample(range(83),83)
