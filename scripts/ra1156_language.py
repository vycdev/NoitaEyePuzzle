"""Frozen calibration-only ngram naming for residual simple substitutions."""
from ra1156_common import *
import numpy as np

def prepare():
 books=read(R/'SOURCES1156.json')['books'][:2];counts=np.zeros(27**4,dtype=np.float64);uni=np.zeros(27)
 for b in books:
  text=(G/f'books/A27_{b["book"]}.txt').read_text();x=np.fromiter((ABC.index(c) for c in text),np.int64);uni+=np.bincount(x,minlength=27)
  ix=((x[:-3]*27+x[1:-2])*27+x[2:-1])*27+x[3:];counts+=np.bincount(ix,minlength=27**4)
 lp=np.log((counts+.1)/(counts.sum()+.1*len(counts)));np.save(G/'naming4.npy',lp);np.save(G/'naming1.npy',uni)
 write(R/'NAMING_MODEL1156.json',dict(status='FROZEN_CALIBRATION_ONLY',training=[b['normalized'] for b in books],table=pin(G/'naming4.npy'),unigram=pin(G/'naming1.npy'),alphabet=ABC,settings=dict(restarts=8,steps=2000,seed=1156,temperature_start=8,temperature_end=.1),no_pilot_or_gate_training=True))

def name(o,pt=None):
 vals=o['coordinates'];support=sorted(set(sum(vals,[])))
 if len(support)>27:return o|dict(naming_status='NO_A27_NAMING_FOR_SUPPORT30')
 ix={v:i for i,v in enumerate(support)};x=[np.array([ix[v] for v in r],dtype=np.int64) for r in vals];lp=np.load(G/'naming4.npy');uni=np.load(G/'naming1.npy');fixed={}
 if pt is not None:
  for pr,vr in zip(pt,vals):
   for a,v in zip(pr,vr):
    if a>=0:
     assert ix[v] not in fixed or fixed[ix[v]]==a;fixed[ix[v]]=a
 free=[i for i in range(27) if i not in fixed];letters=[a for a in range(27) if a not in fixed.values()];freq=collections.Counter(sum(([int(v) for v in row] for row in x),[]));order=sorted(free,key=lambda i:(-freq[i],i));common=sorted(letters,key=lambda a:(-uni[a],a));base=np.zeros(27,np.int64)
 for i,a in fixed.items():base[i]=a
 for i,a in zip(order,common):base[i]=a
 def score(z):
  return sum(float(lp[((z[r[:-3]]*27+z[r[1:-2]])*27+z[r[2:-1]])*27+z[r[3:]]].sum()) for r in x)
 best=base.copy();bs=score(best);rng=random.Random(1156)
 for run in range(8):
  z=base.copy()
  if run:
   perm=rng.sample(letters,len(letters))
   for i,a in zip(free,perm):z[i]=a
  sc=score(z)
  if len(free)<2:break
  for step in range(2000):
   i,j=rng.sample(free,2);z[i],z[j]=z[j],z[i];ns=score(z);temp=8*(.1/8)**(step/1999)
   if ns>=sc or rng.random()<math.exp(min(0,(ns-sc)/temp)):sc=ns
   else:z[i],z[j]=z[j],z[i]
   if sc>bs:bs=sc;best=z.copy()
 mapping={v:int(best[ix[v]]) for v in support};bank=[-1]*27
 for v,a in mapping.items():bank[a]=v
 unused=iter(v for v in range(83) if v not in bank);bank=[next(unused) if v<0 else v for v in bank]
 out=o|dict(plaintext=[[mapping[v] for v in r] for r in vals],key=o['key']|dict(bank=bank),naming_status='FROZEN_NGRAM',naming_score=bs)
 return out
if __name__=='__main__':prepare()
