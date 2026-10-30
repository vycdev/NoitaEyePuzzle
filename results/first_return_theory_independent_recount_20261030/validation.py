#!/usr/bin/env python3
import os
for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS'):os.environ[k]='1'
import json,hashlib,shutil,itertools
from pathlib import Path
import numpy as np
from recount import GEN,OUT,save,digest,firstevent,survival,summarize,consume

def report(s):
 a,b=s['first_h']['windows'][:2]
 return f"early {a['numerator']}/{a['denominator']} = {a['rate']}; late {b['numerator']}/{b['denominator']} = {b['rate']}\n"
def rebuild(rows,expected,dest):
 if dest.exists():shutil.rmtree(dest)
 dest.mkdir();consume(rows,expected)
 for c in rows:assert c['counts']==firstevent(c['S'])==survival(c['S'])
 result=summarize(rows,451);save(dest/'summary.json',result);(dest/'report.txt').write_text(report(result));return result
x=[0]*66; rows=[]
# Law A returns at lag 1; law B returns at lag 5. Eight groups each.
for law,lag in [('early',1),('late',5)]:
 for i in range(8):
  y=[0,1]+[1]*64;y[1+lag]=0
  rows.append({'id':law,'trial':i,'language':'en' if i<4 else 'fi','S':[x,y],'counts':firstevent([x,y])})
expect={(r['id'],r['trial']) for r in rows}
full=rebuild(rows,expect,GEN/'empty_reconstruction'); assert full['first_h']['windows'][0]['numerator']==8 and full['first_h']['windows'][1]['numerator']==8
for law in ('early','late'):
 subset=[r for r in rows if r['id']==law];s=rebuild(subset,{(r['id'],r['trial']) for r in subset},GEN/('law_'+law));assert (s['first_h']['windows'][0]['rate']>s['first_h']['windows'][1]['rate']) if law=='early' and s['first_h']['windows'][1]['rate'] is not None else True
# Contrasts from actual consumer; early arm has no survivors in later window (undefined).
a=json.loads((GEN/'law_early/summary.json').read_text()); b=json.loads((GEN/'law_late/summary.json').read_text()); assert a['first_h']['windows'][0]['rate']==1 and a['first_h']['windows'][1]['rate'] is None and b['first_h']['windows'][0]['rate']==0 and b['first_h']['windows'][1]['rate']==1
faults=[]
for label,wrong in [('missing',rows[:-1]),('duplicate',rows+[rows[0]]),('wrong_arm',[dict(rows[0],id='wrong')]+rows[1:])]:
 try:rebuild(wrong,expect,GEN/'fault');raise RuntimeError('fault accepted')
 except AssertionError:faults.append(label)
base=digest(GEN/'empty_reconstruction/report.txt'); (GEN/'empty_reconstruction/report_altered.txt').write_text((GEN/'empty_reconstruction/report.txt').read_text()+'altered\n');assert base!=digest(GEN/'empty_reconstruction/report_altered.txt')
censor=rows[0]['S'][1][:-1]; assert firstevent([x,censor])!=rows[0]['counts'];save(GEN/'censor_altered.json',firstevent([x,censor])); assert digest(GEN/'censor_altered.json')!=digest(GEN/'control.json')
# Non-involutory action verifies inverse orientation against direct deck.
u=[1,2,0,3]; deck=[3,0,2,1]; inv=[u.index(i) for i in range(4)];location=[deck.index(i) for i in range(4)]; direct=[deck[u[s]] for s in range(4)];inverse=[inv[s] for s in location];assert [inverse.index(s) for s in range(4)]==direct and u!=inv
# exact arithmetic status control and cap: caps cannot become proof.
def verdict(nums,cap=None):
 for i,n in enumerate(nums):
  if cap is not None and i>=cap:return 'UNKNOWN_CAP'
  if n>0:return 'EXACT_POSITIVE'
 return 'EXACT_NEGATIVE'
assert verdict([0,1])=='EXACT_POSITIVE' and verdict([0,0])=='EXACT_NEGATIVE' and verdict([0,1],1)=='UNKNOWN_CAP'
# Store reproducible, whole-group stratified index sequences.
cases=json.loads((GEN/'cases.json').read_text()); indices={}
for j,(cell,cs) in enumerate(cases.items()):
 rng=np.random.default_rng(437010000+j); group=[[i for i,c in enumerate(cs) if c['language']==lang] for lang in sorted({c['language'] for c in cs})];indices[cell]=np.concatenate([rng.choice(g,(2000,len(g))) for g in group],axis=1).tolist()
save(GEN/'resample_indices.json',indices)
save(OUT/'VALIDATION.json',{'status':'PARTIAL','chronology':'These controls were completed after initial pilot and census. The initial pilot therefore cannot be credited as a fully prevalidated controlling pilot; the census is retrospective/exploratory despite being sealed before comparison.','late_controls':{'eight_group_law_sensitivity':True,'missing_duplicate_wrong_arm_rejected':faults,'empty_directory_report_rebuild':True,'altered_count_censor_report_hashes':True,'non_involutory_orientation':True,'status_positive_negative_unknown_cap':True},'resample_indices':digest(GEN/'resample_indices.json')})
print('validation completed; chronology PARTIAL')
