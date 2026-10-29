#!/usr/bin/env python3
"""Join task-owned independent ciphertext recount to pinned saved structure fields."""
import json,hashlib,datetime
from pathlib import Path
D=Path('/Users/vycdev/code');out=Path(__file__).resolve().parent
coh={'121_TB3':'tc_late_onset|confirm|TB3|none','121_TB6':'tc_late_onset|confirm|TB6|none','141_TB3':'tc_be3_redteam|confirm|TB3|none','148_Q4':'marathon13|screen|Q4|original','166_TB3':'tb3_fresh_shape_marginals|fresh|TB3|none'}
reverse={v:k for k,v in coh.items()}
def rows(p):
 with open(p) as f:
  for l in f:yield json.loads(l)
res={(reverse[r['cohort']],r['trial']):r for r in rows(D/'NoitaEyePuzzle/results/canonical_saved_card_census_20261029/generated/RESCORED.jsonl') if r['cohort'] in reverse}
o3={r['trial']:r for r in rows(D/'NoitaEyePuzzle-lane4/results/marathon12_20261029/generated/confirm_scores.jsonl') if r['id']=='O3'}
packets={}
for name,path,arm in [('121_TB3','NoitaEyePuzzle-lane2/results/tc_late_onset_20261029/generated/confirm_packets.jsonl','TB3'),('121_TB6','NoitaEyePuzzle-lane2/results/tc_late_onset_20261029/generated/confirm_packets.jsonl','TB6'),('141_TB3','NoitaEyePuzzle-lane4/results/tc_be3_redteam_20261029/generated/confirm_packets.jsonl','TB3'),('148_Q4','NoitaEyePuzzle-lane2/results/marathon13_20261029/generated/screen_packets.jsonl','Q4'),('166_TB3','NoitaEyePuzzle-lane6/results/tb3_fresh_shape_marginals_20261029/generated/main_packets.jsonl','TB3'),('124_O3','NoitaEyePuzzle-lane4/results/marathon12_20261029/generated/confirm_packets.jsonl','O3')]:
 for p in rows(D/path):
  if p['id']!=arm or (name=='148_Q4' and p.get('control') is not False):continue
  key=(name,p['trial']);assert key not in packets;packets[key]=p
scalars={(r['cohort'],r['trial']):r['values'] for r in rows(out/'generated/scalars.jsonl')}
assert set(scalars)==set(packets) and len(packets)==1408
SIX=['passages','extras','max_offsets','closures','noncommuting','triangle_agreements'];allrows=[]
for (name,trial),p in sorted(packets.items()):
 q=o3[trial] if name=='124_O3' else res[name,trial];v=scalars[name,trial];hits={k:bool(q['hits'][k]) for k in SIX}
 if q['closure_status']=='UNKNOWN':hits['closures']=False
 v['marginals']=[str(x) if isinstance(x,float) and x in (float('inf'),float('-inf')) else x for x in v['marginals']]
 doubles=sum(a==b for body in p['S'] for a,b in zip(body,body[1:]));assert doubles==q['doubles']
 allrows.append({'cohort':name,'trial':trial,'language':p['language'],'book':p['book']['id'],'source_hash':p['source_hash'],'key_hash':p['key_hash'],'values':v,'hits':hits,'closure_status':q['closure_status'],'doubles':doubles})
p=out/'generated/rows.jsonl'
with p.open('w') as f:
 for r in allrows:f.write(json.dumps(r,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n')
record={'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'rows':len(allrows),'path':str(p),'size':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()}
(out/'ROWS_SEAL.json').write_text(json.dumps(record,indent=2)+'\n');print(json.dumps(record))
