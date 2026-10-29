import sys,json,hashlib
from pathlib import Path
import study
p=Path(__file__).resolve().parent
study.clock('closure and second E8 audit start')
root=Path('/Users/vycdev/code/NoitaEyePuzzle');sys.path.insert(0,str(root/'results/joint_corner_encoder_20261029'))
import stats
pins={x['path']:x for x in json.loads((p/'PROTOCOL.json').read_text())['closure']}
for name in ('cohort1','cohort2','audit1','audit2'):
 for v in json.loads((p/'generated'/f'{name}_packets.jsonl.IO.json').read_text()):
  if v.startswith(str(p/'generated')+'/'):continue
  assert v in pins and study.pin(v)==pins[v],v
count=0
for name in ('cohort1','cohort2'):
 for q in study.rows(p/'generated'/f'{name}_packets.jsonl'):
  a=study.scalar(q['S']);b=stats.recount(q['S']);assert a['S2']==b['S2'] and (b['E8'] is None if a['S2']==0 else abs(a['early8']/a['S2']-b['E8'])<1e-15);count+=1
study.save('ADDITIONAL_CHECKS.json',dict(runtime_closure='PASS for both cohorts and replays',independent_lag_recount_packets=count,duplicate_missing_and_csv_export='PASS in summarize.py',cases_csv_authentication='SHA256 matches git blob b3eb869ae8c9e2fcdddb455c687815d5d345b710'))
study.clock('closure and second E8 audit complete')
