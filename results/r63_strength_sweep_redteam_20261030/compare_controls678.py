import json,pathlib
from instrument678 import measure
D=pathlib.Path(__file__).resolve().parent
p=[json.loads(x) for x in (D/'generated/control/packets.jsonl').open()]; rows={(r['trial'],r['id']):r for r in map(json.loads,(D/'generated/control/rows651.jsonl').open())}
diffs=[]
for q in p:
 x=measure(q);y=rows[q['trial'],q['id']]
 for k,v in x.items():
  if v!=y[k]: diffs.append({'trial':q['trial'],'arm':q['id'],'field':k,'ours':v,'theirs':y[k]})
(D/'CONTROL_ROW_COMPARE.json').write_text(json.dumps({'packets':len(p),'differences':diffs},indent=2)+'\n')
assert not diffs,diffs
print('matched independent graph and counters:',len(p))
