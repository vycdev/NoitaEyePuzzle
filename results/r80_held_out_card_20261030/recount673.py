"""Second H and risk recount, using array histograms and pair-centric scans."""
import math,itertools
import numpy as np
from scipy.stats import rankdata
OPEN=(24,24,24,5,9,5,20,20,20)
def frac(a,b):return a/b if b else ('INF' if a else None)
def recount(S,H,opening=OPEN):
 masks=[np.zeros(len(s),dtype=bool) for s in S]
 for i,n in enumerate(opening):masks[i][:n]=True
 both=[x.copy() for x in masks]
 for h in H:
  both[h['i']][h['start']:h['end']]=True;both[h['j']][h['other_start']:h['other_end']]=True
 result={};body=None
 for kind,mask in [('raw',[np.zeros(len(s),dtype=bool) for s in S]),('b',masks),('bc',both)]:
  hist=np.zeros((len(S),83),dtype=np.int64);pair=np.zeros((83,83),dtype=np.int64)
  for i,s in enumerate(S):
   arr=np.array(s,dtype=int);hist[i]=np.bincount(arr[~mask[i]],minlength=83);idx=np.flatnonzero(~(mask[i][:-1]|mask[i][1:]));np.add.at(pair,(arr[idx],arr[idx+1]),1)
  h=hist.sum(axis=0);n=int(h.sum());result['flatness' if kind=='raw' else kind]=(83*int(h@h)-n*n)/n if n else None
  if kind!='raw':
   n=int(pair.sum());result['T_'+kind]=(6806*int(np.sum(pair*pair))-n*n)/n if n else None
  a=rankdata(hist[::2].sum(axis=0));b=rankdata(hist[1::2].sum(axis=0));a-=a.mean();b-=b.mean();den=float(np.linalg.norm(a)*np.linalg.norm(b));result['EW_'+kind]=float(a@b/den) if den else None
  if kind=='b':body=hist
 n=body.sum(axis=1);v=body-n[:,None]/83;N=int(n.sum());result['C6']=83*float(np.sum(v.sum(axis=0)**2)-np.sum(v*v))/N if N else None
 hits=np.zeros(64,dtype=int);opps=np.zeros(64,dtype=int);first=np.zeros(64,dtype=int);risk=np.zeros(64,dtype=int);onsets=[]
 for a,b in itertools.combinations(S,2):
  d=next((i for i,(x,y) in enumerate(zip(a,b)) if x!=y),min(len(a),len(b)))
  if not 0<d<min(len(a),len(b)):continue
  end=min(65,len(a)-d,len(b)-d);z=np.array([a[d+k]==b[d+k] for k in range(1,end)],dtype=int);n=len(z);hits[:n]+=z;opps[:n]+=1;ix=np.flatnonzero(z)
  if len(ix):
   j=int(ix[0]);first[j]+=1;risk[:j+1]+=1
   if j<32:onsets.append(j+1)
  else:risk[:n]+=1
 cuts=[(0,4),(4,8),(8,16),(16,32),(32,64)];c=[int(hits[a:b].sum()) for a,b in cuts];o=[int(opps[a:b].sum()) for a,b in cuts];total=sum(c[:4]);valid=bool(total and all(o[:4]));sl=None
 if valid:
  x=np.array([2.5,6.5,12.5,24.5]);w=np.array(o[:4]);y=np.log((np.array(c[:4])+.5)/w);xm=float(w@x/sum(w));ym=float(w@y/sum(w));sl=float((w*(x-xm))@(y-ym)/((w*(x-xm))@(x-xm)))
 early=float(first[:4].sum()/risk[:4].sum()) if risk[:4].sum() else 0;late=float(first[4:8].sum()/risk[4:8].sum()) if risk[4:8].sum() else 0
 o1=c[0]/o[0] if o[0] else 0;o2=c[1]/o[1] if o[1] else 0
 result.update(F_early=c[0]/total if valid else None,F_late=c[3]/total if valid else None,slope=sl,E8=frac(c[0]+c[1],total),P8=frac(sum(t<=8 for t in onsets),len(onsets)),first_event_H=frac(late,early),rise=frac(o2,o1),lag_counts=hits.tolist(),opportunities=opps.tolist(),first_counts=first.tolist(),risk_counts=risk.tolist(),S2=total,occupancy_1_4=o1,occupancy_5_8=o2)
 return result
