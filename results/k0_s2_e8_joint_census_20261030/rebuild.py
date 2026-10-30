"""Rebuild the frozen scientific pipeline into a new ignored, owned directory."""
import sys,time,datetime,json
from pathlib import Path
import census as c
if len(sys.argv)!=2 or not sys.argv[1].isalnum():raise SystemExit('Give a fresh alphanumeric destination tag')
dest=c.G/('rebuild_'+sys.argv[1]);dest.mkdir()
for pin in json.loads((c.D/'FREEZE.json').read_text())['pins']:
 assert c.sha(pin['path'])==pin,pin['path']
start=time.monotonic()
def replay_clock(stage):
 elapsed=time.monotonic()-start;print(stage,round(elapsed,3),flush=True)
 if elapsed>=10800:raise TimeoutError(stage)
 return elapsed
c.clock=replay_clock
comparisons={}
manifest={v['path']:v for v in json.loads((c.D/'GENERATED_MANIFEST.json').read_text())['files']}
for name,base,n in [('development',393000000,2),('pilot',393010000,8),('main',393100000,64)]:
 target=dest/name;q,s,_=c.stage(name,base,n,target)
 if name=='development':c.controls(target,q)
 c.export(s,c.balanced(base,n),target,name)
 files=[name+'_'+v for v in ('jobs.json','packets.jsonl','scores.jsonl','summary.json','bootstrap.json','bounds.json','report.md')]
 if name=='development':files+=['controls.json']
 for f in files:
  expected=manifest['generated/'+name+'/'+f]
  got=c.sha(target/f)
  comparisons[name+'/'+f]=(got['bytes']==expected['bytes'] and got['sha256']==expected['sha256'])
  assert comparisons[name+'/'+f],f
c.dump(dest/'REBUILD.json',{'status':'PASS','comparisons':comparisons})
