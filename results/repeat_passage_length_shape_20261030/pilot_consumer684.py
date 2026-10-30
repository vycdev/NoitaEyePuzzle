import json,time,collections
from shape684 import *
pilot=[json.loads(x) for x in (G/'pilot.jsonl').open()];blocks=collections.defaultdict(dict)
for r in pilot:blocks[r['trial']][r['id']]=r
blocks=list(blocks.values());rows=[]
for i in range(16384):
 b=blocks[i%len(blocks)]
 for a in (ARMS if i<4096 else ARMS[:2]):
  r=dict(b[a]);r['trial']=i;r['corner']=True;rows.append(r)
start=time.monotonic();tab=tables(rows);tt=time.monotonic()-start;start=time.monotonic();boot=bootstrap(rows);bt=time.monotonic()-start
# actual complete consumer shift experiment, with all groups replaced.
identical=[dict(r,hist={25:5,28:8,30:5}) for r in rows];shifted=[dict(r,hist={30:18}) for r in rows]
for data,expect in ((identical,'equal'),(shifted,'below')):
 for arm in ARMS:
  r=group([x for x in data if x['id']==arm]);assert r['Q_share'][expect]==len([x for x in data if x['id']==arm])
assert group(shifted)['B_share']['above']==len(shifted)
save('PILOT_CONSUMER.json',{'allocation':len(rows),'tables_seconds':tt,'bootstrap_seconds':bt,'bootstrap_replicates':boot['replicates'],'full_allocation_identical_and_shifted':'PASS','instrument_shift_detected':True})
