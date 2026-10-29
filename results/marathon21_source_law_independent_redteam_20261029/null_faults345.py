import json,copy
from collections import Counter
from pathlib import Path
import measure345 as M
p=Path(__file__).resolve().parent;rows=[json.loads(x) for x in (p/'generated/control_packets.jsonl').read_text().splitlines()];parent=rows[0];null=rows[1]
# Histogram-only mutation at a nonprotected body position, and a separate
# histogram-preserving swap affecting a nonopening protected-block site.
protected=[set() for _ in range(9)]
for h in parent['H']:
 for i,start in [(h['i'],h['start']),(h['j'],h['other_start'])]:protected[i].update(range(start,start+h['length']))
checks={}
for i in range(9):
 candidates=[t for t in range(M.OPEN[i]+1,len(null['S'][i])) if t not in protected[i]]
 if candidates:
  q=copy.deepcopy(null);t=candidates[0];q['S'][i][t]=(q['S'][i][t]+1)%83
  try:M.verify_null(q,parent);checks['histogram_only']=False
  except AssertionError:checks['histogram_only']=True
  break
found=False
for i in range(9):
 for t in sorted(protected[i]):
  if t<=M.OPEN[i]:continue
  for u in range(M.OPEN[i]+1,len(null['S'][i])):
   if t==u or null['S'][i][t]==null['S'][i][u]:continue
   q=copy.deepcopy(null);q['S'][i][t],q['S'][i][u]=q['S'][i][u],q['S'][i][t]
   if any(a==b for a,b in zip(q['S'][i],q['S'][i][1:])):continue
   assert Counter(q['S'][i])==Counter(null['S'][i])
   try:M.verify_null(q,parent)
   except AssertionError:checks['protected_histogram_preserved']=True;found=True;break
  if found:break
 if found:break
assert checks=={'histogram_only':True,'protected_histogram_preserved':True},checks
screen=[json.loads(x) for x in (p/'generated/screen_packets.jsonl').read_text().splitlines()];nulls=[x for x in screen if x.get('control')];assert len(nulls)==192 and all(x['null_receipt']['proposals']==2048 for x in nulls)
(p/'NULL_FAULTS.json').write_text(json.dumps({'independent_invariant_checks':checks,'fresh_null_proposal_counts':len(nulls),'all_proposals_equal_2048':True,'scope':'post-screen invariant-specific diagnosis; earlier serialized fault checks are preserved separately'},indent=2)+'\n')
