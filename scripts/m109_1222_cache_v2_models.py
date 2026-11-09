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
 activities=['RARE','EIGHTH','ODD','SPACE'];step=[1,2,3,5,7,11,13,17][(j//4)%8]
 return dict(name=f'CACHEV2_{j:03d}_{activities[j%4]}_S{step}',activity=activities[j%4],step=step,index=10,orientation_keys=list(range(16)),order=j,mechanical_count=16,naming_count=math.factorial(83),paid_bits=4+math.log2(math.factorial(83)),persona='archival replay-cache conservator',nearest='CACHE000/001;1219ISO;1217SKEW9',twist='Preserve native literal atlas and core replay codes; rarer source-triggered transpositions repair low same-side/A_B admission counts. Continuous common cycle step is public; no per-body chart or fitted action table.',copy_proof='Shared cached native codes and common right-word actions give exact fixed-bijection copies for every full-core clause including overlaps.')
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
   if c not in cache:cache[c]=(a,atlas(10,k,local(b,t))[3*a+context(d,s)])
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
   if c not in cached:cached[c]=atlas(10,k,t-origin)[3*a+(p+2*r+r*r)%3]
   rr.append(sigma[D[cached[c]]]);x=(3*a+7*k)%83;y=(5*a+11*k+1)%83;hit=activity_on(d['activity'],a);E=[]
   for z in range(83):
    v=y if hit and z==x else x if hit and z==y else z;E.append(D[(v+d['step'])%83])
   D=E;r,p=p,a%3
  out.append(rr)
 return out
