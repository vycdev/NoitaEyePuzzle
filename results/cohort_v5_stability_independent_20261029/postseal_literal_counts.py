#!/usr/bin/env python3
"""Count existing sealed verdict fields; no resampling or refitting."""
import collections,datetime,json
from pathlib import Path
R=Path(__file__).resolve().parent;cells=collections.defaultdict(collections.Counter)
with (R/'generated/main.jsonl').open() as f:
 for line in f:
  r=json.loads(line)
  if 'footer' in r:continue
  a=r['result'];c=cells[r['mode']+'|'+r['cohort']];c['n']+=1
  for k in ('v3','v5'):
   c['literal_'+k+'_changes']+=a[k]!=a['literal_'+k];c['historical_E8_'+k+'_changes']+=a[k]!=a['historical_'+k]
result={'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'cells':{k:dict(v) for k,v in sorted(cells.items())}}
(R/'LITERAL_DECISION_COUNTS.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({'cells':len(cells),'literal_v3_changes':sum(v['literal_v3_changes'] for v in cells.values()),'literal_v5_changes':sum(v['literal_v5_changes'] for v in cells.values()),'historical_E8_v3_changes':sum(v['historical_E8_v3_changes'] for v in cells.values()),'historical_E8_v5_changes':sum(v['historical_E8_v5_changes'] for v in cells.values())}))
