"""Deterministic packet replay only; no new inference or historical overwrite."""
from common import *
from run import verify
verify();stage=sys.argv[1];assert stage in ['pilot','screen','confirm']
arms=ENCODERS if stage=='pilot' else read('PILOT.json')['screen_selected'] if stage=='screen' else read('SCREEN.json')['selected']
base,n={'pilot':(156020000,32),'screen':(156100000,128),'confirm':(156200000,256)}[stage]
assert arms,'This stage did not run'
jobs=[dict(id=a,trial=t,control=c,stage=stage) for t in balanced(base,n) for a in arms for c in [False,True]]
if stage=='pilot':jobs += [dict(id='TB3',trial=t,control=False,stage=stage) for t in balanced(base,n)]
folder=GEN/('reproduction_'+dt.datetime.now(dt.timezone.utc).strftime('%Y%m%dT%H%M%S%f'));folder.mkdir();src=folder/(stage+'_jobs.json');dst=folder/(stage+'_packets.jsonl');src.write_text(json.dumps(jobs)+'\n')
with (folder/'worker.log').open('x') as f:subprocess.run(['nice','-n','10','node','--single-threaded','--v8-pool-size=1',str(OUT/'worker.cjs'),'draw',str(src),str(dst),str(time.time()+3600)],cwd=ROOT,env=env(),stdout=f,stderr=f,check=True,timeout=3600)
expected=next(x for x in read('GENERATED_MANIFEST.json')['files'] if Path(x['path']).name==dst.name);actual=pin(dst);assert (actual['sha256'],actual['bytes'])==(expected['sha256'],expected['bytes']);print(json.dumps(dict(stage=stage,status='EXACT_SHA256_AND_SIZE',actual=actual,expected=expected)))
