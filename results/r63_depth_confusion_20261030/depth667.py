"""Own implementation of the frozen 644 depth with whole-source holdout."""
import math, collections
import numpy as np

def val(x):
 return np.nan if x is None else float('inf') if x=='INF' else float(x)

def brute(target, ref):
 if len(ref)<3:return None
 def out(x,rs):
  n=0
  for j in range(16):
   v=sorted(z[j] for z in rs if not math.isnan(z[j]));y=x[j]
   if math.isnan(y):n+=1
   elif v and (y<v[math.ceil(.025*len(v))-1] or y>v[math.ceil(.975*len(v))-1]):n+=1
  return n
 obs=out(target,ref); cs=[out(x,ref[:i]+ref[i+1:]) for i,x in enumerate(ref)]
 return obs,(sum(c>obs for c in cs)+.5*sum(c==obs for c in cs))/len(cs),collections.Counter(cs)

class Reference:
 def __init__(self, rows):
  self.trials=[r[0] for r in rows];self.index={t:i for i,t in enumerate(self.trials)};assert len(self.index)==len(rows)
  self.X=np.array([r[1] for r in rows],dtype=float).reshape(-1,16);self.cache={}
 def prepare(self, trial):
  idx=self.index.get(trial,-1)
  if idx in self.cache:return self.cache[idx]
  x=np.delete(self.X,idx,axis=0) if idx>=0 else self.X
  n=len(x)
  if n<3:return None
  obslo=np.full(16,np.nan);obshi=obslo.copy();counts=np.zeros(n,dtype=np.int16)
  for j in range(16):
   col=x[:,j]; valid=~np.isnan(col);s=np.sort(col[valid]);m=len(s)
   if m:
    obslo[j]=s[math.ceil(.025*m)-1];obshi[j]=s[math.ceil(.975*m)-1]
   counts+=~valid
   if m>=2:
    # For each defined observation, remove one occurrence from its sorted column.
    ix=np.flatnonzero(valid);rank=np.searchsorted(s,col[ix],side='left');lo=math.ceil(.025*(m-1))-1;hi=math.ceil(.975*(m-1))-1
    l=s[lo+(rank<=lo)];h=s[hi+(rank<=hi)]
    counts[ix]+=(col[ix]<l)|(col[ix]>h)
  result=(n,obslo,obshi,counts);self.cache[idx]=result;return result
 def score(self,trial,target):
  q=self.prepare(trial)
  if q is None:return None
  n,lo,hi,counts=q;y=np.asarray(target);bad=np.isnan(y)|((~np.isnan(lo))&((y<lo)|(y>hi)));obs=int(bad.sum());eq=int(np.sum(counts==obs));greater=int(np.sum(counts>obs));hist=np.bincount(counts,minlength=17)
  x=np.delete(self.X,self.index[trial],axis=0) if trial in self.index else self.X
  return {'ref_missing':int(np.isnan(x).sum()),'ref_inf':int(np.isinf(x).sum()),'n':n,'outside':obs,'p':(greater+.5*eq)/n,'equal':eq,'calibration':hist.tolist(),'target_missing':int(np.isnan(y).sum()),'target_inf':int(np.isinf(y).sum())}
