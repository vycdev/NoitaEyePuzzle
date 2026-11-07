"""Sound finite-domain prefilter for TOFFOLI19 puzzle opening cribs.

Every removal follows a necessary exact phase-image or bijective-naming
constraint. PASS is merely unresolved. Only an empty domain or failed perfect
matching returns UNSAT; there is no heuristic, probability, or language score.
"""
from tc1177_common import *
ABC="abcdefghijklmnopqrstuvwxyzåäö "
from tc1177_reference import public_charts
from tc1177_decoder import boolean_phase
def phase_value(a,k,w):return(boolean_phase(a,k)+w)%83
import numpy as np
from functools import lru_cache
ALLQ=(1<<83)-1

def bits(mask):
 while mask:
  v=mask&-mask;yield v.bit_length()-1;mask^=v

@lru_cache(None)
def tables():
 keys=list(itertools.product(range(64),range(83)));F=np.array([[phase_value(a,k,w)for a in range(30)]for k,w in keys],dtype=np.uint8)
 allk=(1<<len(keys))-1
 def packed(a):return int.from_bytes(np.packbits(a,bitorder='little').tobytes(),'little')
 letter=[[packed(F[:,a]==q)for q in range(83)]for a in range(30)]
 images=[]
 for context in range(10):
  chart=list(range(83))if context==0 else public_charts()[context-1]
  vals=np.array(chart,dtype=np.uint8)[F]
  images.append([packed(np.any(vals==q,axis=1))for q in range(83)])
 return F,allk,letter,images

def perfect_matching(qdom):
 # Exact maximum bipartite matching, all83 inverse glyph coordinates.
 match=[-1]*83
 def augment(g,seen):
  for q in bits(qdom[g]):
   if seen[q]:continue
   seen[q]=True
   if match[q]<0 or augment(match[q],seen):match[q]=g;return True
  return False
 for g in sorted(range(83),key=lambda g:qdom[g].bit_count()):
  if not augment(g,[False]*83):return False
 return True

class Prefilter:
 def __init__(self,ct):
  self.ct=ct;self.N=sum(map(len,ct));self.observations={}
  for b,row in enumerate(ct):
   for t,g in enumerate(row):
    phase=(t if t<49 else t-ALIGN[b])%19;context=0 if t<49 else b+1
    self.observations[(phase,context,g)]=None
  self.base=[(p,c,g)for p,c,g in self.observations]
 def run(self,crib,max_rounds=24):
  tick=time.monotonic();F,allk,letter,images=tables();qd=[ALLQ]*83;kd=[allk]*19;constraints=[];known={}
  # Injectivity at a common clock is checked without any coordinate guessing.
  for b,row in enumerate(crib):
   for t,a in enumerate(row):
    if a is None:continue
    assert t<49,'This prefilter accepts only pre49 opening cribs'
    g=self.ct[b][t];p=t%19;context=(p,0,g)
    if context in known and known[context]!=a:return dict(status='UNSAT',reason='same_glyph_phase_different_supplied_letter',seconds=time.monotonic()-tick,rounds=0)
    known[context]=a
  byg=collections.defaultdict(dict)
  for (p,c,g),a in known.items():
   if a in byg[p]and byg[p][a]!=g:return dict(status='UNSAT',reason='same_letter_phase_different_glyph',seconds=time.monotonic()-tick,rounds=0)
   byg[p][a]=g
  for p,c,g in self.base:constraints.append((p,g,letter[known[p,c,g]]if(p,c,g)in known else images[c]))
  changes=0
  for rnd in range(max_rounds):
   changed=False
   for p,g,masks in constraints:
    # Arc consistency of the exact relation candidate_key -> allowedQ.
    newq=0;newk=0
    for q in bits(qd[g]):
     hit=kd[p]&masks[q]
     if hit:newq|=1<<q;newk|=hit
    if not newq or not newk:return dict(status='UNSAT',reason='phase_image_empty',phase=p,glyph=g,seconds=time.monotonic()-tick,rounds=rnd+1,removals=changes)
    if newq!=qd[g]:qd[g]=newq;changed=True;changes+=1
    if newk!=kd[p]:kd[p]=newk;changed=True;changes+=1
   singles={};used=0
   for g,d in enumerate(qd):
    if d.bit_count()==1:
     if d in singles and singles[d]!=g:return dict(status='UNSAT',reason='injective_singleton_collision',seconds=time.monotonic()-tick,rounds=rnd+1)
     singles[d]=g;used|=d
   for g,d in enumerate(qd):
    if d.bit_count()>1:
     new=d&~used
     if not new:return dict(status='UNSAT',reason='injective_domain_empty',seconds=time.monotonic()-tick,rounds=rnd+1)
     if new!=d:qd[g]=new;changed=True;changes+=1
   if not changed:break
  if not perfect_matching(qd):return dict(status='UNSAT',reason='injective_Hall_failure',seconds=time.monotonic()-tick,rounds=rnd+1)
  return dict(status='PASS',reason='necessary_constraints_only',seconds=time.monotonic()-tick,rounds=rnd+1,removals=changes,key_domain_sizes=[d.bit_count()for d in kd],naming_domain_sizes=[d.bit_count()for d in qd])

def numeric(rows):return [[ABC.index(c)for c in row]if isinstance(row,str)else row for row in rows]
