"""Post-screen instrument-only export/reload/physical/null/detector/report/rebuild."""
import json,subprocess,time,os
from collections import Counter
import runner345 as R,measure345 as M,detect345 as D
R.clock('post-screen instrument route start');t=time.monotonic();src=R.G/'instrument_route_input.jsonl';out=R.G/'instrument_full_route.jsonl';out2=R.G/'instrument_full_route_rebuild.jsonl';env=os.environ.copy()
for dest in (out,out2):subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(R.P/'instrument_export345.cjs'),str(src),str(dest)],env=env,check=True)
assert out.read_bytes()==out2.read_bytes();rows=[json.loads(x) for x in out.read_text().splitlines()];assert len(rows)==64;by={(x['id'],x['trial']):x for x in rows};scores=[]
for q in rows:
 h=D.scan(q['S']);assert h==q['H']
 if q['control']:M.verify_null(q,by[q['parent_id'],q['trial']]);assert q['null_receipt']['proposals']==2048
 else:M.physical(q)
 s=M.score(q);hist,spans=D.runs(q['S']);assert hist==s['run_histogram'] and spans==s['runs'];scores.append({'id':q['id'],'trial':q['trial'],**s})
cells={arm:M.summarize([x for x in scores if x['id']==arm]) for arm in ['positive','broken','positive_NULL','broken_NULL']};assert cells['positive']['run13']==16 and cells['broken']['run13']==0
R.dump(R.P/'POSTSCREEN_INSTRUMENT_ROUTE.json',{'scope':'instrument-only, post-screen; cannot repair pre-pilot chronology','rows':len(rows),'physical_originals':32,'nulls':32,'identical_export_rebuild':True,'positive_run13':cells['positive']['run13'],'broken_run13':cells['broken']['run13'],'null_run13':{a:cells[a]['run13'] for a in ('positive_NULL','broken_NULL')},'elapsed_seconds':time.monotonic()-t});R.clock('post-screen instrument route checkpoint')
