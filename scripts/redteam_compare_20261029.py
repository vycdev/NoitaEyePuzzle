import json,time,hashlib
from pathlib import Path
from redteam_detector_20261029 import OUT,ROOT,save,checkpoint
from redteam_run_counter_20261029 import run
checkpoint('stage2_pilot_comparison_start')
rows=[];mismatches=[]
for path in sorted((OUT/'generated').glob('packets_*.jsonl')):
 for line in path.open():
  p=json.loads(line)
  if p['old'] is None:continue
  r=run(p['S'],p['H'],seconds=120)
  expect=p['old'];values=[r['closures'],r['relations'],r['off_agree'],r['off_fail']];old=[expect['F4'],expect['F5'],expect['F6'],expect['off_overlap_failures']]
  # Also audit source regeneration against all five historical fingerprint coordinates.
  offsets={}
  for h in p['H']:offsets.setdefault((h['i'],h['j']),set()).add(h['offset'])
  same=(r['status']=='ok' and values==old and len(p['H'])==expect['F1'] and max([len(v) for v in offsets.values()] or [0])==expect['F3'])
  row=dict(cell=p['id'],trial=p['trial'],count=len(p['H']),result=r,expected=old,match=same)
  rows.append(row)
  if not same:mismatches.append(row)
  with (OUT/'generated/PILOT_COMPARE.jsonl').open('a') as f:f.write(json.dumps(row)+'\n')
 print(json.dumps(dict(cell=path.name,finished=len(rows),mismatches=len(mismatches))),flush=True)
save('STAGE2_PILOT.json',dict(packets=len(rows),mismatches=mismatches,all_counts_match=not mismatches,total_counter_seconds=sum(x['result']['seconds'] for x in rows),max_counter_seconds=max(x['result']['seconds'] for x in rows),peak_rss_bytes=max(x['result']['peak_rss_bytes'] for x in rows),by_cell={k:sum(x['cell']==k for x in rows) for k in sorted(set(x['cell'] for x in rows))}))
checkpoint('stage2_pilot_comparison_done')
