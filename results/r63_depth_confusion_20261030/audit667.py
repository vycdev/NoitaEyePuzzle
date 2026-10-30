"""Independent H arithmetic; independent historical slow detector and physical codec."""
import collections,itertools,math,pathlib,sys
import numpy as np
from scipy.stats import rankdata
R=pathlib.Path(__file__).resolve().parents[1]/'r63_held_out_card_20261030'/'reused611';sys.path.insert(0,str(R))
from audit611 import slow_detect
from second599 import verify
OPEN=(24,24,24,5,9,5,20,20,20)
def rat(a,b):return a/b if b else ('INF' if a else None)
def calculate(S,H):
 cuts=[set(range(n)) for n in OPEN];bc=[s.copy() for s in cuts]
 for p in H:
  for i,start,end in [(p['i'],p['start'],p['end']),(p['j'],p['other_start'],p['other_end'])]:bc[i].update(range(start,end))
 def histogram(mask):
  a=np.zeros((9,83),dtype=int)
  for i,seq in enumerate(S):
   for j,x in enumerate(seq):
    if j not in mask[i]:a[i,x]+=1
  return a
 def dispersion(hist,k):
  n=sum(hist.values());return (k*sum(v*v for v in hist.values())-n*n)/n if n else None
 out={};hs={}
 for name,mask in [('flatness',[set() for _ in S]),('b',cuts),('bc',bc)]:
  h=histogram(mask);hs[name]=h;h1=h.sum(axis=0);n=int(h1.sum());out[name]=(83*int(h1@h1)-n*n)/n if n else None
  a=rankdata(h[::2].sum(axis=0));b=rankdata(h[1::2].sum(axis=0));a-=a.mean();b-=b.mean();den=np.linalg.norm(a)*np.linalg.norm(b);out[{'flatness':'EW_raw','b':'EW_b','bc':'EW_bc'}[name]]=float(a@b/den) if den else None
 for name,mask in [('T_b',cuts),('T_bc',bc)]:
  z=collections.Counter((a[t],a[t+1]) for i,a in enumerate(S) for t in range(len(a)-1) if t not in mask[i] and t+1 not in mask[i]);out[name]=dispersion(z,6806)
 h=hs['b'];ns=h.sum(axis=1);center=h-ns[:,None]/83;out['C6']=float(83*(np.sum(center.sum(axis=0)**2)-np.sum(center*center))/ns.sum())
 hits=[0]*64;opp=[0]*64;first=[0]*64;risk=[0]*64;onsets=[]
 for a,b in itertools.combinations(S,2):
  d=next((i for i,(x,y) in enumerate(zip(a,b)) if x!=y),min(len(a),len(b)))
  if d==0 or d==min(len(a),len(b)):continue
  seq=[a[d+k]==b[d+k] for k in range(1,min(65,len(a)-d,len(b)-d))]
  onset=next((i for i,v in enumerate(seq) if v),None)
  if onset is not None:first[onset]+=1
  if onset is not None and onset<32:onsets.append(onset+1)
  for i,v in enumerate(seq):hits[i]+=v;opp[i]+=1;risk[i]+=onset is None or i<=onset
 groups=[(0,4),(4,8),(8,16),(16,32),(32,64)];c=[sum(hits[a:b]) for a,b in groups];o=[sum(opp[a:b]) for a,b in groups];n=sum(c[:4]);out['F_early']=c[0]/n if n else None;out['F_late']=c[3]/n if n else None
 if n and all(o[:4]):
  x=np.array([2.5,6.5,12.5,24.5]);w=np.array(o[:4]);y=np.log((np.array(c[:4])+.5)/w);xm=np.average(x,weights=w);ym=np.average(y,weights=w);out['slope']=float(np.sum(w*(x-xm)*(y-ym))/np.sum(w*(x-xm)**2))
 else:out['slope']=None
 out['E8']=rat(c[0]+c[1],n);out['P8']=rat(sum(x<=8 for x in onsets),len(onsets));a=rat(sum(first[:4]),sum(risk[:4])) or 0;b=rat(sum(first[4:8]),sum(risk[4:8])) or 0;out['first_event_H']=rat(b,a);out['rise']=rat(c[1]/o[1] if o[1] else 0,c[0]/o[0] if o[0] else 0)
 return out,{'S2':n,'counts':c,'bin_opportunities':o,'lag_counts':hits,'opportunities':opp,'first_counts':first,'risk_counts':risk}
def check(p,r,fields):
 H=slow_detect(p['S']);assert H==p['H'];v,aux=calculate(p['S'],H)
 for k in fields:
  a,b=v[k],r[k]
  if isinstance(a,(int,float)) and isinstance(b,(int,float)):assert math.isclose(a,b,rel_tol=2e-10,abs_tol=2e-9),(p['trial'],p['id'],k,a,b)
  else:assert a==b,(p['trial'],p['id'],k,a,b)
 for k,v in aux.items():assert v==r[k],(p['trial'],p['id'],k)
 if not p['control']:verify(p)
 return len(H)
