"""Small exact phase-map puzzle families with all83 glyph names hidden.

Public phase maps come from discrete rank orders. Only a four-bit mechanical
schedule and one arbitrary shared glyph permutation are keys. This is a finite
hypothesis menu, not a claim about all ciphers using these mathematical objects.
"""
from m101_1175_common import *
B=tuple(pow(a+1,5,83) for a in range(27))
DESIGNS={'BEATTY17':17,'COSTAS19':19,'STERN17':17,'PROUHET13':13}
defs(ROOT/'scripts/m97_1149_models.py',{'chart'},globals())
def phase(name,b,t):return (t if t<49 else t-ALIGN[b])%DESIGNS[name]
@functools.lru_cache(None)
def fractions():
 # Calkin-Wilf enumeration: n-th positive rational in a breadth-first coprime tree.
 out=[]
 for n in range(1,84):
  a=b=1
  for c in bin(n)[3:]:
   if c=='0':b=a+b
   else:a=a+b
  out.append((a,b))
 assert len(set(out))==83
 return tuple(out)
@functools.lru_cache(None)
def permutation(name,j,k):
 h=j+DESIGNS[name]*k
 if name=='BEATTY17':
  # Sort the83 samples of a rational circle rotation modulo prime167.
  p=1+(13*h+29)%166;order=sorted(range(83),key=lambda x:((2*x+1)*p%167,x))
 elif name=='COSTAS19':
  # Truncated Welch exponential displacement array over prime89; 3 primitive.
  assert len({pow(3,x,89) for x in range(88)})==88
  d=(7*h+3)%88;order=sorted(range(83),key=lambda x:(pow(3,x+d,89),x))
 elif name=='STERN17':
  q=1+(11*h+7)%96;order=sorted(range(83),key=lambda x:((fractions()[x][0]+q*fractions()[x][1])%97,fractions()[x][1],fractions()[x][0],x))
 else:
  # Prouhet binary digit-sum classes, with a clock-specific cyclic cut.
  c=(7*h+5)%83;r=1+h%6
  order=sorted(range(83),key=lambda x:(((x+c)%83).bit_count()%r,(x+c)%83))
 out=[0]*83
 for rank,x in enumerate(order):out[x]=rank
 assert sorted(out)==list(range(83));return tuple(out)

def key_draw(name,seed):return random.Random(seed).randrange(16)
def naming_draw(seed):
 out=list(range(83));random.Random(seed^0x11750000).shuffle(out);return out
# Source-propagation adapter expects a phase-indexed key list.
def phase_key(name,k):return [[j,k] for j in range(DESIGNS[name])]
def value(name,key,x):return permutation(name,*key)[x]
def encode(name,key,pt):
 if isinstance(key,int):key=phase_key(name,key)
 return [[(lambda z:z if t<49 else chart(b)[z])(value(name,key[phase(name,b,t)],B[a])) for t,a in enumerate(row)] for b,row in enumerate(pt)]
@functools.lru_cache(None)
def independent_permutation(name,j,k):
 h=j+DESIGNS[name]*k;keys=[]
 for x in range(83):
  if name=='BEATTY17':v=(((2*x+1)*(1+(13*h+29)%166))%167,x)
  elif name=='COSTAS19':
   d=(7*h+3)%88;v=(pow(3,(x+d)%88,89),x)
  elif name=='STERN17':
   u=v0=1
   for c in format(x+1,'b')[1:]:
    if c=='0':v0+=u
    else:u+=v0
   v=((u+(1+(11*h+7)%96)*v0)%97,v0,u,x)
  else:
   z=(x+(7*h+5)%83)%83;v=(sum(int(c) for c in format(z,'b'))%(1+h%6),z)
  keys.append(v)
 return tuple(sum(v<keys[x] for v in keys) for x in range(83))

def independent_encode(name,key,pt):
 if isinstance(key,int):k=key
 else:
  assert all(j==v[0] and key[0][1]==v[1] for j,v in enumerate(key));k=key[0][1]
 rows=[]
 for b,row in enumerate(pt):
  out=[]
  for t,a in enumerate(row):
   j=(t if t<49 else t-ALIGN[b])%DESIGNS[name];z=independent_permutation(name,j,k)[pow(a+1,5,83)]
   if t>=49 and b:
    e=next(v for v in range(2*b+1,332) if math.gcd(v,82)==1);z=(pow((z+3*b)%83,e,83)+b*b)%83
   out.append(z)
  rows.append(out)
 return rows

def physical(name,key,sigma,pt):return [[sigma[g] for g in row] for row in independent_encode(name,key,pt)]
@functools.lru_cache(None)
def table(name,key,b,t):
 j=phase(name,b,t);p=permutation(name,j,key);C=chart(b)
 return tuple(p[x] if t<49 else C[p[x]] for x in B)

def prefix(ct,h):
 out=[]
 for row in ct:
  if h<=0:break
  out.append(row[:h]);h-=len(out[-1])
 return out

def random_packet(seed,conditioned=False):
 r=random.Random(seed)
 if not conditioned:return [[r.randrange(83) for _ in range(n)] for n in L]
 cc,neq=union_geometry(copies=[]);nb=collections.defaultdict(set)
 for x,y in neq:nb[x].add(y);nb[y].add(x)
 for row in cc:
  for x,y in zip(row,row[1:]):nb[x].add(y);nb[y].add(x)
 vals={}
 for row in cc:
  for x in row:
   if x not in vals:vals[x]=r.choice([g for g in range(83) if g not in {vals[y] for y in nb[x] if y in vals}])
 return [[vals[x] for x in row] for row in cc]
