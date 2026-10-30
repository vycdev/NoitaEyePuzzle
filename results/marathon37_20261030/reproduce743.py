"""Clock-neutral scientific replay in fresh owned storage; no new inference."""
from common743 import *
from study743 import jobs,allocation,score,sourcecheck,physical,Old,resamples
import subprocess
def run():
 phase=sys.argv[1] if len(sys.argv)>1 else'pilot';assert phase in ('pilot','main');dest=G/('full_reproduce_'+phase);dest.mkdir(exist_ok=False)
 if phase=='pilot':n=256;cells=load(P/'MENU.json')['cells'];nn=64;base=743100000
 else:
  a=load(P/'ALLOCATION.json');n=a['n'];cells=a['cells'];nn=512;base=743200000
 js=jobs(phase,n,cells,nn,base);save('jobs.json',js,dest)
 with (dest/'worker.log').open('w') as log:subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(P/'worker743.cjs'),'run',str(dest/'jobs.json'),str(dest/'packets.jsonl'),str(time.time()+7200)],check=True,env=env(),stdout=log,stderr=log)
 rows=[];parents={};trial=None;chars=0;nulls=0
 for p in stream(dest/'packets.jsonl'):
  if p['trial']!=trial:parents={};trial=p['trial']
  if p['control']:Old.nullcheck(p,parents[p['parent_id']]);nulls+=1
  else:sourcecheck(p);chars+=physical(p);parents[p['id']]=p
  rows.append(score(p))
 state=load(P/'RESULT_STATE.json');z=report(rows,cells,state,dest,allocation=allocation(js));bs=resamples(rows,cells,dest)
 assert z==load(P/'TABLES.json') and bs==load(P/'BOOTSTRAP.json') and (dest/'TABLES.md').read_bytes()==(P/'TABLES.md').read_bytes()
 save('REPLAY.json',{'status':'PASS','all_rows':len(rows),'all_original_physical_characters':chars,'every_null':nulls,'canonical_tables_and_Markdown':True,'all2000_resample_summary':True,'qualification':'This replays measured counters and the published audited failed-control state; it does not repair the original control-state fault or create a fresh cohort.'},dest)
 print(json.dumps({'status':'PASS','rows':len(rows),'destination':str(dest)}))
if __name__=='__main__':run()
