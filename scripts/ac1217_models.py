"""Frozen atlas interfaces with task-local letter-memory replacements.

Only definitions are extracted from1216; importing this module performs no
unmodified host run or other-lane write. CARRY fixes its public detent table
rather than importing the old42.79-bit fitted table, which exceeds this task's
20-bit extra allowance. It retains previous-letter memory as the state.
"""
from ac1217_common import *
# Exact read-only interfaces, without the old module's I/O initializers.
defs(ROOT/'scripts/m108_1216_models.py',{'boundaries','local','rotate7','atlas','pattern'},globals())
BASES=[('TROPICAL',2),('BUTTERFLY',10),('CUBIC',12),('SWAP',13),('SPIRAL',15)]
def designs():
 hosts=read(ROOT/'results/marathon108_1216_20261109/HOSTS1216.json')['hosts'];out=[]
 for short,i in BASES:
  h=next(x for x in hosts if x['index']==i)
  out.append(dict(name='CARRY_'+short,index=i,base=h['name'],law='CARRY',states=27,orientation_keys=list(range(16)),extra_bits=0,extra_keys=1,mechanical_bits=4,mechanical_keys=16,initial=0,credit='EXTENSION: CARRY with public alphabetical-residue detent table',atlas=pin(ROOT/'scripts/m108_1216_models.py'),stencil=h['stencil'],reset=h['reset'],framing=h['framing'],law_exact='state=previous A27 letter a, BOS/reset state0; context=state mod3; after output state=current letter. Public tau[a]=a mod3, no fitted table.'))
 for short,i,law in [('TROPICAL',2,'BILINEAR9'),('BUTTERFLY',10,'SKEW9')]:
  h=next(x for x in hosts if x['index']==i)
  out.append(dict(name=law+'_'+short,index=i,base=h['name'],law=law,states=9,orientation_keys=list(range(16)),extra_bits=0,extra_keys=1,mechanical_bits=4,mechanical_keys=16,initial=0,credit='SCOPED_NEW exact two-letter residue law; finite memory and atlas composition are established primitives',atlas=pin(ROOT/'scripts/m108_1216_models.py'),stencil=h['stencil'],reset=h['reset'],framing=h['framing'],law_exact=('state=3*p+r with p=previous letter mod3 and r=penultimate letter mod3, initially0; context=(p+2*r+p*r)mod3'if law=='BILINEAR9'else'state=3*p+r with p=previous letter mod3 and r=penultimate letter mod3, initially0; context=(p+2*r+r*r)mod3')+'; next state=3*(a mod3)+p; reset exactly at1216 boundaries.'))
 return out

def context(d,s):
 if d['law']=='CARRY':return s%3
 p,r=divmod(s,3)
 return (p+2*r+p*r)%3 if d['law']=='BILINEAR9'else(p+2*r+r*r)%3
def advance(d,s,a):return a if d['law']=='CARRY'else 3*(a%3)+s//3
def emit(d,k,b,t,s,a):
 q=context(d,s);slot=(3*a+q)%83 if d['index']%2==0 else(a+27*q)%83
 return atlas(d['index'],k,local(b,t))[slot]
def encode(d,k,sigma,pt):
 assert k in d['orientation_keys'] and sorted(sigma)==list(range(83));out=[]
 for b,row in enumerate(pt):
  s=0;rr=[]
  for t,a in enumerate(row):
   assert a in range(27)
   if t in boundaries(b):s=0
   rr.append(sigma[emit(d,k,b,t,s,a)]);s=advance(d,s,a)
  out.append(rr)
 return out
def replay(d,k,sigma,pt):
 """Scalar replay bypasses emit/context/advance/local and transition tables."""
 assert k in range(16)and sorted(sigma)==list(range(83));out=[]
 for b,row in enumerate(pt):
  p=r=0;origin=0;rr=[]
  for t,a in enumerate(row):
   if t in (0,28,36,ALIGN[b]):p=r=0;origin=t
   q=p%3 if d['law']=='CARRY'else(p+2*r+p*r)%3 if d['law']=='BILINEAR9'else(p+2*r+r*r)%3
   z=3*a+q if d['index']%2==0 else a+27*q
   rr.append(sigma[atlas(d['index'],k,t-origin)[z]]);r,p=p%3,a if d['law']=='CARRY'else a%3
  out.append(rr)
 return out
def draw(seed,d):
 rng=random.Random(seed);return rng.randrange(16),rng.sample(range(83),83)
