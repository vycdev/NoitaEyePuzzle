"""Native-atlas replay cache with a continuously carried entrance deck.

Unique source positions use the preserved atlas/two-letter reader. A repeated
source-equivalence class reuses that position's pre-chart native code. The
entrance deck advances by the same public right action for equal plaintext,
so every frozen core copy, including overlaps, has one fixed glyph bijection.
"""
from m109_1222_models import atlas,boundaries,local,context,advance,draw
from m109_1222_tail_sources import *
from m109_1222_tail import core_source,core_copies,null
@lru_cache(None)
def frame():
 ns=dict(L=L,TREE=TREE,COPIES=core_copies(),MASK=MASK,itertools=itertools);defs(ROOT/'scripts/sd1151_common.py',{'union_geometry'},ns);return ns['union_geometry']()
def design(j):
 activities=['RARE','EIGHTH','ODD','SPACE'];step=1+(j//8)%82;law='BILINEAR' if j%8<4 else'SKEW'
 return dict(name=f'CACHEV3_{j:03d}_TROPICAL_{law}_{activities[j%4]}_S{step}',activity=activities[j%4],step=step,index=2,context_law=law,orientation_keys=list(range(16)),order=j,mechanical_count=16,naming_count=math.factorial(83),paid_bits=4+math.log2(math.factorial(83)),persona='archival replay-cache conservator',nearest='CACHEV2;1217BILINEAR9_TROPICAL',twist='Use the preserved tropical atlas and public two-letter context with the same native-code cache and autonomous right actions, repairing the synthetic A_B band failure. No public body-chart table or new literal host.',copy_proof='Shared cached native codes and common right-word actions preserve every full-core copy under a fixed bijection, including overlaps.')
def cache_context(d,s):
 p,r=divmod(s,3);return(p+2*r+(p*r if d['context_law']=='BILINEAR'else r*r))%3
def active(d,a):return activity_on(d['activity'],a)
def activity_on(activity,a):return ABC[a]in'jqxz' if activity=='RARE'else a%8==0 if activity=='EIGHTH'else a%2==1 if activity=='ODD'else a==26
@lru_cache(None)
def action(activity,k,a,step):
 yes=activity_on(activity,a);x=(3*a+7*k)%83;y=(5*a+11*k+1)%83
 return tuple(((y if p==x else x if p==y else p)+step)%83 for p in range(83))if yes else tuple((p+step)%83 for p in range(83))
def encode(d,k,sigma,pt,classes=None,root_shift=0):
 cc=frame()[0]if classes is None else classes;cache={};out=[]
 for b,row in enumerate(pt):
  s=0;deck=[(p+root_shift)%83 for p in range(83)];rr=[]
  for t,a in enumerate(row):
   if t in boundaries(b):s=0
   c=cc[b][t]
   if c not in cache:cache[c]=(a,atlas(d['index'],k,local(b,t))[3*a+cache_context(d,s)])
   else:assert cache[c][0]==a
   rr.append(sigma[deck[cache[c][1]]]);u=action(d['activity'],k,a,d['step']);deck=[deck[p]for p in u];s=advance(d,s,a)
  out.append(rr)
 return out
def replay(d,k,sigma,pt,classes=None,root_shift=0):
 cc=frame()[0]if classes is None else classes;cached={};out=[]
 for b,row in enumerate(pt):
  p=r=0;origin=0;D=list(range(83));D=[(x+root_shift)%83 for x in D];rr=[]
  for t,a in enumerate(row):
   if t in(0,28,36,ALIGN[b]):p=r=0;origin=t
   c=cc[b][t]
   if c not in cached:cached[c]=atlas(d['index'],k,t-origin)[3*a+(p+2*r+(p*r if d['context_law']=='BILINEAR'else r*r))%3]
   rr.append(sigma[D[cached[c]]]);x=(3*a+7*k)%83;y=(5*a+11*k+1)%83;hit=activity_on(d['activity'],a);E=[]
   for z in range(83):
    v=y if hit and z==x else x if hit and z==y else z;E.append(D[(v+d['step'])%83])
   D=E;r,p=p,a%3
  out.append(rr)
 return out
