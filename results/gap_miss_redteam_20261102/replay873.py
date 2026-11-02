print('STEP873 SAVED REPLAY',flush=True)
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from core873 import *
from study873 import jsonlines
from independent873 import windows
clock('saved_replay_before');errors=[];n=0
for p in jsonlines(ROOT/'results/source_gap_shape_20261102/generated/main_C/packets.jsonl'):
 r=p['row']
 if r['arm']!='SB3L_I_ARC':continue
 ct=p['S'];m=metrics(ct)
 for k in ['R','J','M','S2','bins','closures','closures_m','CMm5','LATE5','noncommuting']:
  if m[k]!=r[k]:errors.append(dict(trial=r['trial'],metric=k,new=m[k],old=r[k]))
 if m['gaps']!=r['gap_counts']:errors.append(dict(trial=r['trial'],metric='gaps'))
 ww=sorted([[h['i'],h['j'],h['d'],h['s'],h['t']] for h in p['H']]);now=sorted(m['windows'])
 if ww!=now:errors.append(dict(trial=r['trial'],metric='windows',new=now,old=ww))
 assert windows(ct)==now
 n+=1
 if n==16:break
write(D/'SAVED_REPLAY.json',dict(n=n,errors=errors));clock('saved_replay_complete',n=n,errors=len(errors));print(errors[:5])
