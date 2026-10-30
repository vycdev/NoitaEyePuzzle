#!/usr/bin/env python3
import os
for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS'):os.environ[k]='1'
import json,itertools,collections,hashlib
from fractions import Fraction
from pathlib import Path
import numpy as np
from recount import GEN,OUT,BASE,digest,save
source=BASE/'marathon26_return_timing_20261030'
assert digest(GEN/'tables.json')==json.loads((OUT/'CENSUS_SEAL.json').read_text())['tables']
tables=json.loads((GEN/'tables.json').read_text()); cases=json.loads((GEN/'cases.json').read_text()); old=json.loads((source/'HAZARD.json').read_text())
oldcases=[json.loads(x) for x in (source/'generated/saved_hazard_cases.jsonl').read_text().splitlines()]
lookup={(r['id'],r['trial']):r for r in oldcases};dis=[]; checks=0
for k,cs in cases.items():
 for c in cs:
  q=lookup.get((k,c['trial']))
  if not q:dis.append(['missing',k,c['trial']]);continue
  for j,f in enumerate(('risk','first','returns','opportunities')):
   checks+=64
   for i,(a,b) in enumerate(zip(c['counts'][j],q[f])):
    if a!=b:dis.append([k,c['trial'],f,i+1,a,b])
assert len(lookup)==sum(map(len,cases.values()))
def compare(a,b,path):
 global checks
 if isinstance(b,dict):
  for k,v in b.items():
   if k in a:compare(a[k],v,path+'/'+k)
 elif isinstance(b,list):
  if len(a)!=len(b):dis.append([path,'length',len(a),len(b)]);return
  for i,(x,y) in enumerate(zip(a,b)):compare(x,y,path+'/'+str(i))
 elif isinstance(b,(int,float)) and not isinstance(b,bool):
  checks+=1
  if a is None or abs(a-b)>1e-9:dis.append([path,a,b])
 elif b is None and a is not None:dis.append([path,a,b])
for k,t in tables.items():compare(t,old['cells'][k],k)
eye=json.loads((source/'EYE_OPPORTUNITIES.json').read_text());kp=tables['426_K0']['pooled'];w=np.array(eye['recurrent_opportunities']);r=np.array(kp['returns'])/np.array(kp['opportunities']);pred=r*w; reweighted=float(sum(pred[:8])/sum(pred[:32]));raw=sum(kp['returns'][:8])/sum(kp['returns'][:32]);assert abs(reweighted-raw)<1e-12
save(OUT/'COMPARISON.json',{'record_count':len(lookup),'scalar_and_integer_checks':checks,'discrepancies':dis,'eye_shared_receipt_only':True,'k0_reweighted_e8':reweighted,'k0_pooled_e8':raw,'unavailable':'producer group counts provide no earlier fork details; undefined resample counts not in producer tables'})
print('comparison',checks,len(dis),flush=True)
# Supplied key values only are extracted. Equal independent iid tokens after a 0/1 fork.
keys=[z['key'] for z in json.loads((source/'THEORY.json').read_text())['counterexamples']]
results=[]
for key in keys:
 read=key['read'];U=key['actions'];N=len(U[0]); A=len(read); assert all(sorted(u)==list(range(N)) for u in U)
 assert all(U[a][read[b]]!=read[a] for a in range(A) for b in range(A))
 init=(tuple(U[0]),tuple(U[1])); assert init[0]!=init[1]
 # Labels map sigma from first deck labels to second deck labels.
 sigma=[None]*N
 for s in range(N):sigma[init[0][s]]=init[1][s]
 risk=[0]*8;hits=[0]*8; recur=[0]*8; ticks=0
 for word in itertools.product(range(A),repeat=8):
  d,e=init;alive=True; prev0=prev1=None
  for j,a in enumerate(word):
   o,p=d[read[a]],e[read[a]]
   assert sigma[o]==p and d!=e
   if prev0 is not None:assert o!=prev0 and p!=prev1
   if alive:risk[j]+=1;hits[j]+=int(o==p)
   recur[j]+=int(o==p);alive &= o!=p
   d=tuple(d[x] for x in U[a]);e=tuple(e[x] for x in U[a]);prev0,prev1=o,p;ticks+=1
 # Independent inverse-location machine and killed-state integer DP.
 def inv(d):
  a=[0]*N
  for s,v in enumerate(d):a[v]=s
  return tuple(a)
 inverses=[inv(u) for u in U]; dist={(inv(init[0]),inv(init[1])):1};dr=[];dh=[]
 for j in range(8):
  dr.append(sum(dist.values())*A);nh=0;nxt=collections.Counter()
  for (d,e),mult in dist.items():
   for a in range(A):
    od=d.index(read[a]);oe=e.index(read[a]);
    if od==oe:nh+=mult;continue
    nd=tuple(inverses[a][s] for s in d);ne=tuple(inverses[a][s] for s in e);nxt[nd,ne]+=mult
  dh.append(nh);dist=nxt
 assert risk==[dr[j]*A**(7-j) for j in range(8)] and hits==[dh[j]*A**(7-j) for j in range(8)]
 er,lr=sum(risk[:4]),sum(risk[4:]);eh,lh=sum(hits[:4]),sum(hits[4:]);delta=Fraction(lh,lr)-Fraction(eh,er);assert delta>0
 results.append({'N':N,'words':A**8,'ticks':ticks,'full_word_risk':risk,'full_word_first':hits,'recurrent':recur,'dp_risk':dr,'dp_first':dh,'early':str(Fraction(eh,er)),'late':str(Fraction(lh,lr)),'difference':str(delta),'no_double':True,'nonmerger':True,'fixed_label_covariance':True,'verdict':'EXACT_POSITIVE'})
save(OUT/'THEORY_AUDIT.json',{'examples':results,'restricted_theorems':'QSD vK=lambda v gives constant 1-lambda while survival remains positive; fixed geometric mixtures have difference -Var(p)/(1-E(p)) where denominator positive. Neither follows from iid inputs.', 'orientation':'direct deck D_new[s]=D[U[s]], inverse locations L_new[label]=U_inverse[L[label]]'})
print('theory',[(r['N'],r['early'],r['late']) for r in results])
