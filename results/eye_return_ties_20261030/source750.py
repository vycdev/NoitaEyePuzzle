from common750 import *
import source747 as S
import numpy as np
from geometry750 import ES,PAIRS,siteedge,union,conflicts,equalwindows
PLANS=load(P/'PLACEMENTS.json')['plans']
def getplan(w,placement='SITES'):return next(p for p in PLANS if p['w']==w and p['placement']==placement)
def audit(pt,plan):
 assert list(map(len,pt))==L
 for i,j in PAIRS:assert next(t for t,(a,b) in enumerate(zip(pt[i],pt[j])) if a!=b)==fork(i,j)
 flat=sum(pt,[])
 for a,b in ES:assert flat[a]==flat[b]
 for i,j,t in plan['sites']:assert pt[i][t]==pt[j][t]
 # Every postfork equal24 window touching one of this condition's ties is forbidden.
 for i,j,t in plan['sites']:
  for a in range(max(fork(i,j)+1,t-23),min(t,min(L[i],L[j])-24)+1):
   if pt[i][a:a+24]==pt[j][a:a+24]:return False
 return True
def generate(trial,w='R0',placement='SITES'):
 plan=getplan(w,placement)
 if w=='R0':
  b=S.generate(trial);b.update(w=w,placement='SITES',sites=[],plan_hash=objsha(plan));return b
 book=S.books()[trial%9];A=len(book['alphabet']);m=S.model(book);groups,gi,neq=S.components(ES,[siteedge(h) for h in plan['sites']]);gp=np.array([gi[p] for p in range(1027)],np.int32);ne=np.array(neq,np.int32);starts=np.array([OFF[i] for i in range(9) for _ in range(L[i])],np.int32);out=np.empty(1027,np.int32)
 runs=[dict(i=i,j=j,start=t,length=1) for i,j,t in plan['sites']];nocopy=S.no24_constraints(runs)
 for redraw in range(32):
  seed=int.from_bytes(hashlib.sha256(json.dumps([750000000,'letters',trial,w,placement,redraw],separators=(',',':')).encode()).digest()[:8],'little')
  code=S.native().sample747(A,1027,len(groups),m['logp'].ctypes.data,gp.ctypes.data,starts.ctypes.data,ne.ctypes.data,len(neq),32,seed,out.ctypes.data,nocopy.ctypes.data,len(nocopy))
  assert code==0,dict(code=code,trial=trial,w=w,placement=placement)
  pt=[out[OFF[i]:OFF[i]+L[i]].tolist() for i in range(9)]
  if audit(pt,plan):break
 else:raise RuntimeError('32 no24 whole-letter redraw cap')
 return dict(status='PASS',trial=trial,pt=pt,source_hash=objsha(pt),s=plan['realized'],realized_s=plan['realized'],w=w,runs=runs,sites=plan['sites'],plan_hash=objsha(plan),placement=placement,variant='FULL',kind='GIBBS',redraws=redraw,book=dict(id=book['book'],book=book['book'],language=book['language']),language=book['language'],A=A,diagnostics=S.diagnostics(pt,book),model_hash=m['hash'])
