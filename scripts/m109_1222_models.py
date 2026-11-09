"""Text-derived entrance memory around the preserved two-letter atlas host.

No fixed per-body public entrance chart is selected. A seven-valued digest of
the plaintext prefix is latched at the declared passage entrance, together
with the absolute clock. It persists while the local host clock restarts.
"""
from m109_1222_common import *
def boundaries(b):return(0,28,36,ALIGN[b])
def local(b,t):return t-max(x for x in boundaries(b)if x<=t)
@lru_cache(None)
def atlas(i,k,t):
 out=list(range(83))
 if i==13:
  for r in range(32):
   a=(13*r+7*t+k)%83;b=(r*r+3*t+11*k)%83;out[a],out[b]=out[b],out[a]
  return tuple(out)
 def score(z):
  x,y=z%9,z//9;u,v=(5*t+k)%9,(2*t+3*k)%10;dx,dy=x-u,y-v
  if i==2:return(min((3*x+t+k)%13,(2*y+2*t+k)%13,(x+y+3*t)%13),max(dx,dy),z)
  if i==10:return(int(f'{(z+3*t+k)%128:07b}'[::-1],2),z)
  raise ValueError(i)
 return tuple(sorted(out,key=score))
def context(d,s):
 p,r=divmod(s,3);return(p+2*r+r*r)%3
def advance(d,s,a):return 3*(a%3)+s//3
def digest(kind,row):
 if kind=='SUM':v=sum(a+1 for a in row)
 elif kind=='SQUARE':v=sum((a+1)**2 for a in row)
 elif kind=='INVERSIONS':v=sum(a>b for i,a in enumerate(row)for b in row[i+1:])
 elif kind=='ASCENTS':v=sum(a<b for a,b in zip(row,row[1:]))
 elif kind=='SPACES':v=row.count(26)
 elif kind=='WORDSTARTS':v=sum(a!=26 and(i==0 or row[i-1]==26)for i,a in enumerate(row))
 elif kind=='DISTINCT':v=len(set(row))
 elif kind=='RUNS':v=1+sum(a!=b for a,b in zip(row,row[1:]))
 elif kind=='WEIGHTED':v=sum((i+1)*(a+1)for i,a in enumerate(row))
 elif kind=='ALTERNATING':v=sum((-1)**i*(a+1)for i,a in enumerate(row))
 elif kind=='PRODUCTS':v=sum((a+1)*(b+1)for a,b in zip(row,row[1:]))
 elif kind=='ROLLING':
  v=0
  for a in row:v=(3*v+a+1)%7
 else:raise ValueError(kind)
 return v%7
@lru_cache(None)
def transport(kind,entry,h):
 c=(7*(entry-50)+h)%83
 if kind=='TRANSLATE':out=[(z+c)%83 for z in range(83)]
 elif kind=='AFFINE':out=[((h+1)*z+c)%83 for z in range(83)]
 elif kind=='DILATE':out=[(pow(2,h,83)*z+c)%83 for z in range(83)]
 elif kind=='REFLECT':out=[((1 if h%2==0 else -1)*z+c)%83 for z in range(83)]
 elif kind=='POWER':out=[(pow(z,2*h+1,83)+c)%83 for z in range(83)]
 elif kind=='SHUFFLE':
  q=list(range(83))
  for r in range(12):
   a=(13*r+5*h)%83;b=(r*r+11*h+1)%83;q[a],q[b]=q[b],q[a]
  out=[(q[z]+c)%83 for z in range(83)]
 else:raise ValueError(kind)
 assert sorted(out)==list(range(83));return tuple(out)
PERSONAS=['manuscript checksum conservator','loom defect historian','prosody instrument maker','queueing theorist','braid topologist','tree-ring chronologist']
def designs():
 rows=[('SUM','TRANSLATE'),('SQUARE','AFFINE'),('INVERSIONS','DILATE'),('ASCENTS','REFLECT'),('SPACES','AFFINE'),('WORDSTARTS','POWER'),('DISTINCT','SHUFFLE'),('RUNS','DILATE'),('WEIGHTED','SHUFFLE'),('ALTERNATING','POWER'),('PRODUCTS','REFLECT'),('ROLLING','AFFINE')]
 return[dict(name='ENTRY_'+a+'_'+b,digest=a,transport=b,index=10,law='SKEW9',states=9,orientation_keys=list(range(16)),mechanical_count=16,mechanical_bits=4,naming_count=math.factorial(83),naming_bits=math.log2(math.factorial(83)),extra_bits=0,order=i,persona=PERSONAS[i//2],novelty='SCOPED_NEW_COMPOSITION'if i in(1,2,4,5,6,8,9,11)else'EXTENSION',nearest_rows=['1219-ISO','1217-SKEW9_BUTTERFLY','1058-NONABELIAN','1143 text-driven schedules'],twist='Prefix-derived seven-valued entrance memory changes between copied passages; the same body has different charts for different preceding text. No body chart table is fitted.',copy_mechanism='At entrance, latch h=digest(prefix) mod7 and absolute t; reset only the two-letter host/local clock. Emit sigma(T(t,h)(atlas(local)[3*a+context])); hold latched h through suffix. Corresponding copied-source offsets have the same parent site; relative naming is sigma T_b T_a^-1 sigma^-1.',source_contract='Inherited full-size copied-source natural prior used for proof/admission; the 34-cell ALIGN template is a synthetic prior, never asserted to be an Eye fact. Eye root is a necessary model filter, with ISOTARGET maps separately reported under the explicit common-parent-state entrance hypothesis.')for i,(a,b)in enumerate(rows)]
def emit(d,k,b,t,s,a,h=0):
 z=atlas(d['index'],k,local(b,t))[3*a+context(d,s)]
 return transport(d['transport'],ALIGN[b],h)[z]if t>=ALIGN[b]else z
def encode(d,k,sigma,pt):
 out=[]
 for b,row in enumerate(pt):
  s=0;h=0;rr=[]
  for t,a in enumerate(row):
   if t in boundaries(b):s=0
   if t==ALIGN[b]:h=digest(d['digest'],row[:t])
   rr.append(sigma[emit(d,k,b,t,s,a,h)]);s=advance(d,s,a)
  out.append(rr)
 return out
def draw(seed,d):
 r=random.Random(seed);return r.randrange(16),r.sample(range(83),83)
def replay(d,k,sigma,pt):
 # Separate history traversal; the atlas arithmetic is cross-checked against
 # the permitted independent C++ replay before any target access.
 out=[]
 for b,row in enumerate(pt):
  p=r=0;origin=0;hh=0;rr=[]
  for t,a in enumerate(row):
   if t in(0,28,36,ALIGN[b]):p=r=0;origin=t
   if t==ALIGN[b]:hh=digest(d['digest'],row[:t])
   q=(p+2*r+r*r)%3;z=atlas(d['index'],k,t-origin)[3*a+q]
   if t>=ALIGN[b]:z=transport(d['transport'],ALIGN[b],hh)[z]
   rr.append(sigma[z]);p,r=a%3,p
  out.append(rr)
 return out
