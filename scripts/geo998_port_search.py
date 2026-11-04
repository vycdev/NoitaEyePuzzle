from geo998_search import *
import geo998_port_models as PM
import geo998_port_physical as PV
from geo998_search import solve as base_solve,physical as base_physical

def solve(name,prior,ct,oset=None,wset=None,A=30,cap=1200):return base_solve(name,prior,ct,oset,words(prior,30)if wset is None else wset,A=30,cap=cap)
@functools.lru_cache(None)
def pull(prior,w,a,A=30):return cl_pull(a,w[a%4],30)if prior=='CL'else PM.pull(MODEL[prior],tuple(w),a)
def encode(prior,w,q,pt,A=30):
 if prior!='CL':return PM.encode(MODEL[prior],w,q,pt)
 out=[]
 for row in pt:
  deck=[q.index(p)for p in range(83)];body=[]
  for a in row:body.append(deck[83*a//30]);deck=[deck[p]for p in pull(prior,tuple(w),a)]
  out.append(body)
 return out

def physical(prior,w,q,pt,A=30):return base_physical(prior,w,q,pt,A=30)if prior=='CL'else PV.encrypt(MODEL[prior],w,q,pt)
def decode(prior,w,q,ct,A=30,return_depth=False):
 readers={83*a//30:a for a in range(30)};out=[];depth=0
 for row in ct:
  pos=q[:];body=[]
  for y in row:
   a=readers.get(pos[y])
   if a is None:return (None,depth)if return_depth else None
   body.append(a);depth+=1;P=pull(prior,tuple(w),a);inv=[0]*83
   for d,s in enumerate(P):inv[s]=d
   pos=[inv[p]for p in pos]
  out.append(body)
 return (out,depth)if return_depth else out

def replay_witness(prior,w,ct,A=30):
 assert physical(prior,w['w'],orders()[w['order']]['q'],w['text'])==ct
 return sum(map(len,ct))
