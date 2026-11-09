"""Sixteen complete finite puzzle hosts, without the AF/rank/suffix interface.

Public image atlases are part of each encoder, never fitted to a packet. All
state updates continue past cell49. Only a four-bit orientation and one shared
83-card naming are unknown. These are deliberately finite hypotheses.
"""
from s3c1230_common import *
from functools import lru_cache
PERSONAS=[
 'stomatal guard-cell biophysicist', 'moss protonema branch morphologist',
 'vibrofluidized granular segregation technician', 'ribosomal frameshifting structural biologist',
 'femtosecond pulse-compressor designer', 'differential interferogram speckle metrologist',
 'avian magnetoreception spin chemist', 'electrocapillary droplet-fission analyst']
NAMES=['HEX_APERTURE83','FRESNEL_SHUTTER83','TROPICAL_GUARD83','TERNARY_PROTONEMA83',
 'NECKLACE_CHARGE83','DIOPHANTINE_EDGE83','SADDLE_REFRACTION83','CHORD_MAJORITY83',
 'HASH_STENCIL83','JOSEPHUS_DELAY83','BUTTERFLY_EDGE83','PASCAL_WORD83',
 'CUBIC_RECENCY83','SWAP_REGISTER83','SNAKE_MINIMUM83','SPIRAL_REFRACTORY83']
ALIGN=[54,57,60,50,52,54,56,58,60]
def cls(a):return 2 if a==26 else 0 if ABC[a] in 'aeiouy' else 1
STATE_RULES=[
 ('recent class',3),('two-class delayed shutter',9),('saturated vowel charge',5),('word-depth mod five',5),
 ('three-class recency order',6),('agreement of two recent classes',9),('alternating signed class sum',6),('majority of last three classes',27),
 ('recent class',3),('two-class delayed shutter',9),('oriented class edge',9),('last nonspace class',3),
 ('binary letter checksum modulo seven',7),('three-bit parity history',8),('minimum of last two classes',9),('asymmetric refractory counter',4)]
def designs():
 out=[]
 for i,n in enumerate(NAMES):
  out.append(dict(name=n,index=i,persona=PERSONAS[i%8],credit='SCOPED_NEW_COMPLETE_HOST' if i<8 else 'EXTENSION',
   alphabet=ABC,alphabet_size=27,card_count=83,orientation_keys=list(range(16)),mechanical_keys=16,mechanical_bits=4,
   naming='one arbitrary shared bijection sigma:0..82 -> glyph labels 0..82; 83! nominal names',
   naming_bits=math.lgamma(84)/math.log(2),state_rule=STATE_RULES[i][0],states=STATE_RULES[i][1],initial=0,
   framing='Pinned marker-omitted nine bodies, one source character per cell, lengths '+str(L),
   reset='At BOS and cells28,36 and the body-specific copied-core entrance '+str(ALIGN)+', reset state and local atlas clock to zero; no reset at49.',
   suffix='Use exactly the same atlas/read/state rule at every cell, including all cells after49; state never freezes.',
   stencil='For even host index slot=(3*a+context)%83; for odd slot=(a+27*context)%83. Atlas maps all83slots bijectively; these are not AF source sites.',
   host_replacement='No AF exponent/multiplier/shift menu, period/rank menu, body power charts, detent table, or suffix phase equation. New atlas, image stencil, and continuing state replace that interface together.',
   preexisting_primitives='Finite automata, geometric sorting, homophonic images and standard named permutations are established; novelty credit is only the specified whole encoder.'))
 return out
def boundaries(b):return [0,28,36,ALIGN[b]]
def local(b,t):return t-max(x for x in boundaries(b) if x<=t)
def before(b,t,s):return 0 if t in boundaries(b) else s
def context(i,s):
 if i in (1,9):return s//3
 if i==4:return s%3
 if i==5:return (2*(s//3==s%3)+(s//3==2))%3
 if i==6:return s%3
 if i==7:
  v=[s%3,s//3%3,s//9];return max(range(3),key=lambda x:(v.count(x),-x))
 if i==10:return (s//3-s%3)%3
 if i==13:return s.bit_count()%3
 if i==14:return min(s//3,s%3)
 return s%3
def advance(i,s,a):
 c=cls(a)
 if i in (0,8):return c
 if i in (1,5,9,10,14):return 3*c+s//3
 if i==2:return 2 if c==2 else min(4,s+1) if c==0 else max(0,s-1)
 if i==3:return 0 if c==2 else (s+1)%5
 if i==4:
  p=list(itertools.permutations(range(3)));r=p[s];return p.index((c,)+tuple(x for x in r if x!=c))
 if i==6:return 3*(1-s//3)+(s%3+(1 if s//3==0 else -1)*(c+1))%3
 if i==7:return (s%9)*3+c
 if i==11:return s if c==2 else c
 if i==12:return (2*s+a)%7
 if i==13:return ((s<<1)|(a%2))%8
 if i==15:return 3 if c==2 else s-1 if s else 2 if c==0 else 0
 raise ValueError(i)
def rotate7(z,k):
 k%=7;return ((z<<k)|(z>>(7-k if k else 7)))&127
@lru_cache(maxsize=60000)
def atlas(i,k,t):
 """Return rank->physical site. Ties always use site index as last key."""
 def score(z):
  x,y=z%9,z//9;u=(5*t+k)%9;v=(2*t+3*k)%10;dx=x-u;dy=y-v
  if i==0:return (max(abs(dx),abs(dy),abs(dx+dy)),(t%5+1)*dx+(k%5+1)*dy,z)
  if i==1:return ((dx*dx+dy*dy+(t+k)*x)%89,dy,x,z)
  if i==2:return (min((3*x+t+k)%13,(2*y+2*t+k)%13,(x+y+3*t)%13),max(dx,dy),z)
  if i==3:
   ds=[z//3**j%3 for j in range(4)];return (sum(ds[j]*(1+(t+k+j*j)%7) for j in range(4)),rotate7(z,t+k),z)
  if i==4:return (min(rotate7(z^(k+t)%128,r) for r in range(7)),rotate7(z,(t//7+k)%7),z)
  if i==5:return (abs((1+t%7)*dx-(1+k%7)*dy),dx*dx+dy*dy,z)
  if i==6:return (dx*dy,(dx+dy)**2,(x+2*y+t)%11,z)
  if i==7:
   dist=lambda a,b:min((a-b)%83,(b-a)%83)
   return (dist(z,t+k)**2+dist(7*z%83,3*t+5*k)**2,z)
  if i==8:return (hashlib.sha256(f'm108-stencil-v1:{k}:{t}:{z}'.encode()).digest(),z)
  if i==10:
   a=(z+3*t+k)%128;return (int(f'{a:07b}'[::-1],2),z)
  if i==11:return (math.comb((x+y+t+k)%19,(x+2*y+k)%(((x+y+t+k)%19)+1))%97,(z+11*t)%83,z)
  if i==12:return ((pow((z+t+3*k)%83,3,83)+t*t)%83,z)
  if i==14:return (((y+t+k)%10)*9+(x if (y+t)%2==0 else 8-x),z)
  if i==15:return (abs(dx)+abs(dy),(dx-dy+t)%11,z)
  return (z,)
 if i==9:
  pool=list(range(83));out=[];p=(t+3*k)%83;step=2+(t+k)%17
  while pool:p=(p+step-1)%len(pool);out.append(pool.pop(p))
  return tuple(out)
 if i==13:
  out=list(range(83))
  for r in range(32):
   a=(13*r+7*t+k)%83;b=(r*r+3*t+11*k)%83;out[a],out[b]=out[b],out[a]
  return tuple(out)
 return tuple(sorted(range(83),key=score))
def reset_points(d,b):
 if d.get('variant')=='V_FREE':return [0,28,36]
 if d.get('variant')=='V_S2C':return sorted(set([0,28,36,[86,89,92,50,52,54,56,58,60][b]]))
 return [0,28,36,ALIGN[b]]
def local_for(d,b,t):return t-max(x for x in reset_points(d,b) if x<=t)
def before_for(d,b,t,s):return 0 if t in reset_points(d,b) else s
def emit(d,k,b,t,s,a):
 i=d['index'];q=context(i,s);slot=(3*a+q)%83 if i%2==0 else (a+27*q)%83
 return atlas(i,k,local_for(d,b,t))[slot]
def encode(d,key,sigma,pt):
 assert key in d['orientation_keys'] and sorted(sigma)==list(range(83));out=[]
 for b,row in enumerate(pt):
  s=0;rr=[]
  for t,a in enumerate(row):
   assert 0<=a<27;s=before_for(d,b,t,s);rr.append(sigma[emit(d,key,b,t,s,a)]);s=advance(d['index'],s,a)
  out.append(rr)
 return out
def draw(seed,d):
 r=random.Random(seed);return r.randrange(16),r.sample(range(83),83)
def pattern(row):
 dd={};return [dd.setdefault(v,len(dd)) for v in row]
def replay(d,key,sigma,pt):
 out=[];i=d['index']
 for b,row in enumerate(pt):
  s=0;rr=[];origin=0
  for t,a in enumerate(row):
   if t in reset_points(d,b):s=0;origin=t
   q=context(i,s);slot=3*a+q if i%2==0 else a+27*q
   rr.append(sigma[atlas(i,key,t-origin)[slot%83]]);s=advance(i,s,a)
  out.append(rr)
 return out
