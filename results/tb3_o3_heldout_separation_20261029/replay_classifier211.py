"""Independent exhaustive leave-one-out replay of the recorded 64 synthetic cases."""
import os
for v in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):os.environ[v]='1'
import json,math,itertools,time,pathlib
import numpy as np
B=pathlib.Path(__file__).resolve().parent
prior=json.loads((B/'PILOT.json').read_text());rng=np.random.default_rng(211000000)
menu=sorted([(i,) for i in range(19)]+list(itertools.combinations(range(19),2)))
fail=[];n_good=0;start=time.monotonic()
for case in range(64):
 x=rng.standard_normal((512,19))
 for j in range(1,19):x[:,j]=.3*x[:,j-1]+math.sqrt(.91)*x[:,j]
 y=np.tile(np.repeat([0,1],128),2);x[y==1,0]+=float(case>=32)
 # Sorted order-statistic quartiles and explicit inclusive binning; independent of pilot.py.
 quantiles=[]
 for j in range(19):
  vals=sorted(float(t) for t in x[:256,j]);quantiles.append([vals[63],vals[127],vals[191]])
 categories=[[sum(float(x[i,j])>v for v in quantiles[j]) for j in range(19)] for i in range(512)]
 # Consume the recorded blocked permutations to reproduce the next RNG state.
 block=np.tile(np.tile(np.arange(128)%9,2),2)[256:]
 for _ in range(999):
  for k in range(9):rng.permutation(np.flatnonzero(block==k))
 best_score=-1;best_menu=None;best_counts=None
 for cols in menu:
  width=5 if len(cols)==1 else 25
  cell=[r[cols[0]] if len(cols)==1 else r[cols[0]]*5+r[cols[1]] for r in categories]
  counts=[[0]*width for _ in range(2)]
  for i in range(256):counts[int(y[i])][cell[i]]+=1
  correct=[0,0]
  for i in range(256):
   c=int(y[i]);b=cell[i]
   # Integer cross-multiplication avoids relying on the original implementation.
   n0=counts[0][b]+1-(c==0);n1=counts[1][b]+1-(c==1)
   d0=128+width-(c==0);d1=128+width-(c==1)
   pred=int(n1*d0>=n0*d1)
   correct[c]+=pred==c
  score=correct[0]+correct[1]
  if score>best_score:best_score=score;best_menu=cols;best_counts=counts
 record=prior['cases'][case];devba=best_score/256
 assert abs(devba-record['dev_BA'])<1e-12,(case,'dev')
 assert list(best_menu)==record['selected'],(case,'selection')
 correct=[0,0];width=5 if len(best_menu)==1 else 25
 for i in range(256,512):
  r=categories[i];b=r[best_menu[0]] if len(best_menu)==1 else r[best_menu[0]]*5+r[best_menu[1]]
  pred=int(best_counts[1][b]>=best_counts[0][b]);correct[int(y[i])]+=pred==int(y[i])
 ba=sum(correct)/256
 assert abs(ba-record['BA'])<1e-12,(case,'heldout',ba,record['BA'])
 if case>=32 and ba>=.65:n_good+=1
result={'status':'PASS','replayed_cases':64,'independent_loo_selections':64,'independent_test_BA':64,'shifted_cases_BA_ge_065':n_good,'required':26,'same_plants_and_seed':True,'new_pilot_draws':False,'seconds':time.monotonic()-start,'scope':'synthetic Gaussian pilot only; no saved held-out feature values'}
(B/'CLASSIFIER_REPLAY.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result))
