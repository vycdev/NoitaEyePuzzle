print('787_SAVED_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
from common787 import *
checkpoint('stage1_before')
import numpy as np
from scipy.stats import binom
rr=[]
for slot in [0,1]:
 for l in(SAVED784/'main'/f'part{slot}'/'rows.jsonl').open():
  r=json.loads(l)
  if r['id']in ['Q4','Q4_NULL','K0_F1L','R63_SB3L']:rr.append(r)
q=[r for r in rr if r['id']=='Q4'];cc=[r for r in q if r['CMm5']]
def med(v):return float(np.median(v))if v else None
def pair(a,b,ep):
 aa={r['trial']:r for r in rr if r['id']==a};bb={r['trial']:r for r in rr if r['id']==b};w=l=0
 for t in aa.keys()&bb.keys():
  x,y=aa[t][ep],bb[t][ep];w+=x and not y;l+=y and not x
 return dict(wins=w,losses=l,p=float(binom.sf(w-1,w+l,.5))if w+l else 1)
out=dict(n=len(q),medians={f:med([r[f]for r in q])for f in ['S2','E8','J','M','largest','Omega']},bins=[med([r['bins'][j]for r in q])for j in range(5)],events={ep:sum(r[ep]for r in q)for ep in ['CMm5','CMm','CM5F','LATE5']},corners=dict(n=len(cc),medians={f:med([r[f]for r in cc])for f in ['S2','E8','R','J','M','passages','closures','Omega']},bins=[med([r['bins'][j]for r in cc])for j in range(5)],bin4_ge28=sum(r['bins'][3]>=28 for r in cc),bin4_ge34=sum(r['bins'][3]>=34 for r in cc),passages_ge18=sum(r['passages']>=18 for r in cc),closures_ge69=sum(r['closures']>=69 for r in cc),languages=dict(Counter(r['language']for r in cc)),gap2_mean=float(np.mean([r['gap_counts'][0]for r in cc])),gap2_at_most5=sum(r['gap_counts'][0]<=5 for r in cc),gap_midranks=[(sum(r['gap_counts'][j]<x for r in cc)+.5*sum(r['gap_counts'][j]==x for r in cc))/len(cc)for j,x in enumerate([5,9,26,11,12,12,11,18,11,10,7])]),paired={b:{e:pair('Q4',b,e)for e in ['CMm5','LATE5']}for b in ['K0_F1L','R63_SB3L','Q4_NULL']},historical_rows_never_pooled=True)
g=[r['Omega']for r in q];m=(sum(x<60/132 for x in g)+.5*sum(x==60/132 for x in g))/len(g);out['Omega_two_sided_placement']=2*min(m,1-m)
mat=np.asarray([r['gap_counts']for r in q]);mu=mat.mean(axis=0);chi=((mat-mu)**2/np.maximum(mu,.5)).sum(axis=1);eye=np.array([5,9,26,11,12,12,11,18,11,10,7]);out['GAPCHI_upper']=float(np.mean(chi>=((eye-mu)**2/np.maximum(mu,.5)).sum()))
write(D/'OWNER_COUNTS_CONFIRMED.json',out)
checkpoint('stage1_saved',n=len(q),corners=len(cc))
