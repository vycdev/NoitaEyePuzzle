"""Second-round repair: two prefix moments drive noncommuting entrance state.

The extra state is computed from the preceding text, never fitted per body.
This widens COPY_SOURCE_PAIR support while keeping the parent atlas, A27
alphabet and causal27-way emission. It does not assert broader exclusion.
"""
from m109_1222_common import *
from m109_1222_models import atlas,boundaries,local,context,advance,draw
from m109_1222_models import digest as one_digest,transport as one_transport
def digest(kind,row):
 assert kind=='DOUBLE_SUM_SQUARE';return one_digest('SUM',row)+7*one_digest('SQUARE',row)
@lru_cache(None)
def public_permutation(recipe,h):
 recipe,rounds=(recipe.split('@')+['1'])[:2] if '@' in recipe else (recipe,'1');rounds=int(rounds)
 out=list(range(83))
 if recipe=='QUADRATIC_SWAPS':
  for r in range(18+6*(rounds-1)):
   a=(r*r+7*h)%83;b=(19*r+11*h+1)%83;out[a],out[b]=out[b],out[a]
 elif recipe=='CUBIC_SWAPS':
  for r in range(24+6*(rounds-1)):
   a=(r*r*r+5*h)%83;b=(13*r+17*h+3)%83;out[a],out[b]=out[b],out[a]
 elif recipe=='ODD_EVEN_WEAVE':
  for r in range(31+6*(rounds-1)):
   a=(2*r+3*h)%83;b=(2*r+1+11*h)%83;out[a],out[b]=out[b],out[a]
 elif recipe=='TRIANGULAR_SWAPS':
  for r in range(27+6*(rounds-1)):
   a=(r*(r+1)//2+9*h)%83;b=(23*r+5*h+2)%83;out[a],out[b]=out[b],out[a]
 else:raise ValueError(recipe)
 return tuple(out)
@lru_cache(None)
def transport(kind,entry,h):
 recipe,outer=kind.split(':');a,b=h%7,h//7;p=public_permutation(recipe,b);q=one_transport(outer,entry,a);return tuple(q[p[z]]for z in range(83))
def design(j):
 recipes=['QUADRATIC_SWAPS','CUBIC_SWAPS','ODD_EVEN_WEAVE','TRIANGULAR_SWAPS'];outer=['AFFINE','DILATE','POWER','REFLECT'][j%4];recipe=recipes[(j//4)%4]+'@'+str(1+j//16)
 return dict(name=f'TAIL{j:03d}_MOMENTS_{recipe}_{outer}',digest='DOUBLE_SUM_SQUARE',transport=recipe+':'+outer,index=10,law='SKEW9',states=9,orientation_keys=list(range(16)),order=j,mechanical_count=16,mechanical_bits=4,naming_count=math.factorial(83),naming_bits=math.log2(math.factorial(83)),extra_bits=0,repair='Stage2COPY_SOURCE_PAIR_EMPTY: activate a dynamic chart at49 before the laterALIGNentrances, repairing mixed pre49/post49 pairs such as body1cell47/body2cell52. Add a second causal prefix moment and a noncommuting public swap component. No numeric Eye glyph or map chooses coefficients.',nearest='ENTRY_SQUARE_AFFINE /1219ISO /1058NONABELIAN',novelty='SCOPED_NEW_REPAIR_COMPOSITION',persona='chromatography instrument builder compensating entrance latency with two prefix moments',state_count=49,activation=49,copy_proof='Common reset-source parent sequence z is sent through the constant bijections T_body; relative glyph map sigma T_b T_a^-1 sigma^-1; nonidentitycheckedon200freshfull-sizeplants.',counting='16*83!paidkeys; extra49statesderivedfromsourcehistoryandcost0keybits; exactconditionalreach27. Nupperboundsaliasclasses.')
def emit(d,k,b,t,s,a,h=0):
 z=atlas(d['index'],k,local(b,t))[3*a+context(d,s)];return transport(d['transport'],ALIGN[b],h)[z]if t>=49 else z
def encode(d,k,sigma,pt):
 out=[]
 for b,row in enumerate(pt):
  s=0;h=0;rr=[]
  for t,a in enumerate(row):
   if t in boundaries(b):s=0
   if t==49:h=digest(d['digest'],row[:49])
   rr.append(sigma[emit(d,k,b,t,s,a,h)]);s=advance(d,s,a)
  out.append(rr)
 return out
def replay(d,k,sigma,pt):
 out=[]
 for b,row in enumerate(pt):
  p=r=0;origin=0;hh=0;rr=[]
  for t,a in enumerate(row):
   if t in(0,28,36,ALIGN[b]):p=r=0;origin=t
   if t==49:hh=digest(d['digest'],row[:49])
   q=(p+2*r+r*r)%3;z=atlas(d['index'],k,t-origin)[3*a+q]
   if t>=49:z=transport(d['transport'],ALIGN[b],hh)[z]
   rr.append(sigma[z]);p,r=a%3,p
  out.append(rr)
 return out
