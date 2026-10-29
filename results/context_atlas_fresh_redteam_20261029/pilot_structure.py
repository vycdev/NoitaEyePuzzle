import json,time
from pathlib import Path
from pipeline import construct,score,finalize
p=Path(__file__).parent;src=[json.loads(s) for s in (p/'generated/saved8.jsonl').read_text().splitlines()];t=time.monotonic();rows=[];packets=[]
for q in src:
 for model in ('TB3','AC3','DC3'):
  for control in (False,True):
   packet=construct(q,model,control);packets.append(packet);rows.append(score(packet))
assert len(json.loads(finalize(rows,48)))==48
# Actual missing, malformed, corrupted action, arrow and sufficient-count paths.
checks=[]
for fn in [lambda:construct({},'AC3',False),lambda:finalize([],0),lambda:finalize(rows[:-1],48)]:
 try:fn()
 except (ValueError,KeyError,IndexError,AssertionError):checks.append(True)
 else:raise AssertionError('malformed accepted')
broken=json.loads(json.dumps(rows[0]));broken['scalars']['early']=broken['scalars']['S2']+1
try:finalize([broken],1)
except ValueError:checks.append(True)
else:raise AssertionError('corrupt counts accepted')
broken2=json.loads(json.dumps(rows[0]));broken2['structure']['values']['passages']+=1
try:finalize([broken2],1)
except ValueError:checks.append(True)
else:raise AssertionError('discrepant export accepted')
from structure import counters
bad=json.loads(json.dumps(rows[0]['H']));bad[0]['arrows'][0][1]=(bad[0]['arrows'][0][1]+1)%83
try:counters(src[0]['S'],bad)
except (AssertionError,KeyError):checks.append(True)
else:raise AssertionError('corrupt arrows accepted')
from pipeline import fixed_codec
badkey=dict(src[0]['key']);badkey['actions']=[x[:] for x in badkey['actions']];badkey['actions'][src[0]['pt'][0][0]][0]=badkey['actions'][src[0]['pt'][0][0]][1]
try:fixed_codec(badkey,src[0]['pt'][0])
except ValueError:checks.append(True)
else:raise AssertionError('corrupt action accepted')
(p/'generated/pilot_packets.jsonl').write_text(''.join(json.dumps(x,separators=(',',':'))+'\n' for x in packets))
(p/'generated/pilot_scores.jsonl').write_text(''.join(json.dumps(x,separators=(',',':'))+'\n' for x in rows))
(p/'PILOT_STRUCTURE.json').write_text(json.dumps({'status':'PASS','groups':8,'packets':48,'negative_branches':len(checks),'valid_export':True,'seconds':time.monotonic()-t},indent=2)+'\n')
print('pilot 48 packet scores, branches',len(checks),'seconds',time.monotonic()-t)
