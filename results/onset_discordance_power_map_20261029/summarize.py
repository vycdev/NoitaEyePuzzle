import os
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS'):os.environ[k]='1'
import json,csv,math,statistics
from pathlib import Path
from scipy.stats import beta
import study as s
P=Path(__file__).resolve().parent;s.clock('supplemental sensitivity and export checks start')
r=list(csv.DictReader((P/'POWER.csv').open())); out={}
for c in (6,8,10):
 out[str(c)]={}
 for overlap in (0,1,2):
  a=[z for z in r if z['candidate']==str(c) and z['overlap']==str(overlap)];out[str(c)][str(overlap)]={'n64':float(a[0]['exact']),'n128':float(a[4]['exact']),'n512':float(a[-1]['exact']),'first_n80':next((int(z['n']) for z in a if float(z['exact'])>=.8),'NOT_REACHED')}
tabs=json.loads((P/'RECONSTRUCTION_CHECK.json').read_text())['tables']; sens={}
for label,t in tabs.items():
 neighbors=[]
 for i in range(4):
  if not t[i]:continue
  for j in range(4):
   if i==j:continue
   q=t.copy();q[i]-=1;q[j]+=1;neighbors.append((q,s.power([x/32 for x in q],128)))
 vals=[x[1] for x in neighbors];sens[label]=dict(empirical128=s.power([x/32 for x in t],128),one_pair_perturbation_min=min(vals),one_pair_perturbation_max=max(vals),interpretation='local one-observation sensitivity, not a confidence interval')
physical=json.loads((P/'PHYSICAL.json').read_text());desc=[]
def ci(k,n):return [0 if k==0 else float(beta.ppf(.025,k,n-k+1)),1 if k==n else float(beta.ppf(.975,k+1,n-k))]
for cohort in (1,2):
 dat=list(csv.DictReader((P/f'COHORT{cohort}.csv').open())); tab=physical[cohort-1]['table'];counts={'reference':tab[1]+tab[3],'candidate':tab[2]+tab[3],'discordance':tab[1]+tab[2]}; d={'cohort':cohort,'table':tab,'counts':counts,'clopper_pearson95':{k:ci(v,64) for k,v in counts.items()},'summaries':{}}
 for arm in ('TB3-S0','DP2-S0'):
  a=[x for x in dat if x['id']==arm];b=[int(x['bnum'])/int(x['den']) for x in a]; c=[int(x['c6num'])/int(x['den']) for x in a]; S=[int(x['S2']) for x in a];e=[int(x['early8'])/int(x['S2']) for x in a if int(x['S2'])];d['summaries'][arm]={'b_median':statistics.median(b),'C6_median':statistics.median(c),'S2_median':statistics.median(S),'E8_median':statistics.median(e),'E8_undefined':64-len(e),'S2_range':[min(S),max(S)]}
 desc.append(d)
# Verify the actual CSV export is complete, unique, and round-trips; test the actual identity guard.
for cohort in (1,2):
 dat=list(csv.DictReader((P/f'COHORT{cohort}.csv').open()));assert len(dat)==128 and len({(x['id'],x['trial']) for x in dat})==128
 assert sum(x['onset']=='True' for x in dat if x['id']=='DP2-S0')==physical[cohort-1]['totals']['candidate']
q=s.rows(P/'generated/cohort1_packets.jsonl')[0]
try:s.readmap([q,q],q['id']);raise RuntimeError('duplicate accepted')
except AssertionError:pass
try:s.table({1:True},{2:True});raise RuntimeError('missing accepted')
except AssertionError:pass
s.save('SUMMARY.json',dict(grid=out,sensitivity=sens,physical=desc,checks='actual CSV exports: 128 unique complete rows per cohort; duplicate and missing identities rejected'))
s.clock('supplemental sensitivity and export checks complete')
