"""Complete fast dose coordinates even if an exact cycle enumeration caps."""
import os
for v in ['OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','VECLIB_MAXIMUM_THREADS']:os.environ[v]='1'
import json,time
import numpy as np
from redteam_detector_20261029 import OUT,save,checkpoint,detect
from redteam_run_counter_20261029 import AE
checkpoint('stage5_fast_coordinates_start');rows=[]
for line in (OUT/'generated/DOSE_PACKETS.jsonl').open():
 p=json.loads(line);start=time.monotonic();H=detect(p['S']);off={};maps=[];ae=[]
 for h in H:
  off.setdefault((h['i'],h['j']),set()).add(h['offset']);m=np.full(83,-1,dtype=np.int16)
  for x,y in h['arrows']:m[x]=y
  maps.append(m);ae.append((h['i'],h['j'],h['start'],h['end'],h['other_start']) in AE)
 failures=0
 for i,f in enumerate(maps):
  for j in range(i+1,len(maps)):
   if ae[i] and ae[j]:continue
   g=maps[j];v=(f>=0)&(g>=0);a=f[g[v]];b=g[f[v]];failures+=int(((a>=0)&(b>=0)&(a!=b)).sum())
 row={k:p[k] for k in ['cell','law','dose','trial']};row.update(passages=len(H),extras=len(H)-sum(ae),max_offsets=max([len(s) for s in off.values()] or [0]),relations=failures,seconds=time.monotonic()-start);rows.append(row)
 if len(rows)%16==0:print(json.dumps(dict(finished=len(rows),cell=p['cell'])),flush=True)
save('STAGE5_FAST.json',rows);checkpoint('stage5_fast_coordinates_done')
