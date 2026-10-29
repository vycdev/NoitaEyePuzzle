import json,sys,time
from pathlib import Path
from pipeline import construct,score,finalize
p=Path(__file__).parent; g=p/'generated';base=[json.loads(x) for x in (g/'fresh_source.jsonl').read_text().splitlines()];sel=json.loads((p/'SELECTOR.json').read_text());assert [q['trial'] for q in base]==sel['groups']
start=time.monotonic();n=0
with (g/'fresh_packets.jsonl').open('x') as fo,(g/'fresh_scores.jsonl').open('x') as so:
 for q in base:
  for model in ('TB3','AC3','DC3'):
   for control in (False,True):
    x=construct(q,model,control);s=score(x);finalize([s],1)
    fo.write(json.dumps(x,separators=(',',':'))+'\n');so.write(json.dumps(s,separators=(',',':'))+'\n');n+=1
  if n%48==0:print(json.dumps({'packets':n,'seconds':time.monotonic()-start}),flush=True)
print(json.dumps({'status':'COMPLETE','packets':n,'seconds':time.monotonic()-start}))
