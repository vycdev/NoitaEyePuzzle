"""Regenerate identical synthetic packet bytes without changing historical receipts.

Use: python reproduce.py pilot|screen|confirm [output_directory_under_generated]
The original timing receipt is historical. A fresh runtime deadline bounds only
this deterministic replay; no scientific settings/selection or source are changed.
"""
from common import *
from run import verify

stage=sys.argv[1];assert stage in ['pilot','screen','confirm'];verify()
receipt=read({'pilot':'PILOT.json','screen':'SCREEN.json','confirm':'CONFIRM.json'}[stage])
arms=ENCODERS if stage=='pilot' else read('PILOT.json')['screen_selected'] if stage=='screen' else read('SCREEN.json')['selected']
n={'pilot':32,'screen':128,'confirm':256}[stage];base={'pilot':148020000,'screen':148100000,'confirm':148200000}[stage]
dest=Path(sys.argv[2]).resolve() if len(sys.argv)>2 else GEN/('reproduce_'+stage)
assert dest.is_relative_to(GEN);dest.mkdir(parents=True,exist_ok=False)
jobs=[dict(id=a,trial=t,control=c,stage=stage) for t in balanced(base,n) for a in arms for c in [False,True]]
src=dest/'jobs.json';out=dest/(stage+'_packets.jsonl');src.write_text(json.dumps(jobs)+'\n')
# Requested nice adjustment can be denied by sandbox; only one worker is used.
with (dest/'worker.log').open('x') as log:subprocess.run(['nice','-n','10','node','--single-threaded','--v8-pool-size=1',str(OUT/'worker.cjs'),'draw',str(src),str(out),str(time.time()+3600)],cwd=ROOT,env=env(),stdout=log,stderr=log,check=True,timeout=3600)
expected=next(x for x in read('GENERATED_MANIFEST.json')['files'] if x['path']==str(GEN/(stage+'_packets.jsonl')))
actual=pin(out);assert actual['sha256']==expected['sha256'] and actual['bytes']==expected['bytes']
print(json.dumps(dict(stage=stage,packets=len(jobs),complete_packet_bytes_match=True,sha256=actual['sha256'])))
