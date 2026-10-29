import copy,json
from pathlib import Path
from study220 import records,score
from finalizer220 import final
src=Path('/Users/vycdev/code/NoitaEyePuzzle-lane13/results/ts_frame_capability_valid_screen_20261029/generated/attempt209/pilot_packets.jsonl')
groups=[205020000,205020003,205020001,205020004,205020002,205020005,205020009,205020006]
old={(q['trial'],q['h']):q for q in records(src) if q['trial'] in groups and q['h'] in (2,4) and not q['control']}
packets=[];rows=[];trials=list(range(32))
for t in trials:
 for h in (2,4):
  for control in (False,True):
   q=copy.deepcopy(old[groups[t%8],h]);q.update(trial=t,control=control);packets.append(q);rows.append(score(q))
r=final(rows,packets,trials);broken=copy.deepcopy(rows);broken[0]['S2']+=1
try:final(broken,packets,trials)
except (AssertionError,ValueError):pass
else:raise AssertionError('corrupted row accepted')
print(json.dumps({'repeated_saved_packets':128,'scientific_observations':0,'finalizer_result':r,'corrupted_row_rejected':True}))
