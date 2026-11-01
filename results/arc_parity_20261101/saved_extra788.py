print('788_SAVED_EXTRA_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
from adapter788 import *
rows=[];pins=[]
for slot in [0,1]:
 p=PAST/'generated/report'/f'part{slot}'/'rows.jsonl';pins.append(dict(path=str(p),sha256=filehash(p)))
 for line in p.open():
  r=json.loads(line)
  if r['id']=='Q4_D0':rows.append(r)
assert len(rows)==1024
v=dict(n=len(rows),S2=float(np.median([r['S2']for r in rows])),bins=np.median([r['bins']for r in rows],axis=0).tolist(),CMm5=sum(r['CMm5']for r in rows),LATE5=sum(r['LATE5']for r in rows),E8=float(np.median([r['E8']for r in rows])))
confirmed=v['S2']==125 and v['bins']==[18,25,33,46,15]and v['CMm5']==0
write(D/'Q4_D0_SAVED_COUNTS.json',dict(status='LATE_DESCRIPTIVE',quoted_counts_confirmed=confirmed,rows=v,pins=pins,qualification='Only saved787 report rows are recounted. No fresh q cell, key fit, gate or selector is run; Q4 stays closed. This omitted stage1 arithmetic table was completed later without changing any cohort or verdict value. Counts are corrected in place if needed and never gate the study.'))
checkpoint('saved_D0_descriptive_complete')
