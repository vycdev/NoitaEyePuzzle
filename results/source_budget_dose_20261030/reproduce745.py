"""Clock-neutral valid-frontier replay; writes only a fresh ignored directory."""
from common745 import *
from study745 import score743,sourcecheck,physical,Old,resamples
import subprocess,sys

def run():
 dest=G/(sys.argv[1] if len(sys.argv)>1 else 'replay_final');dest.mkdir(exist_ok=False);plan=load(P/'REPRODUCTION_PLAN.json');js=[dict(trial=t,stage='frontier_final',cells=plan['original_roles'],null=False) for t in plan['trials']];save('jobs.json',js,dest)
 with (dest/'worker.log').open('w') as f:subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(P/'worker745.cjs'),'run',str(dest/'jobs.json'),str(dest/'packets.jsonl'),str(time.time()+1800)],check=True,env=env(),stdout=f,stderr=f)
 expected=load(P/'FRONTIER_FINAL_RUN.json');assert sha(dest/'packets.jsonl')==expected['packets']['sha256'];rows=[]
 with (dest/'rows.jsonl').open('w') as f:
  for p in stream(dest/'packets.jsonl'):
   sourcecheck(p);physical(p);r=derive(score743(p));rows.append(r);f.write(json.dumps(r,separators=(',',':'))+'\n')
 assert sha(dest/'rows.jsonl')==expected['rows_pin']['sha256'];cells=plan['original_roles'][1:];al=dict(trials=plan['trials'],null_trials=[]);z=report(rows,cells,dest,'FRONTIER_TABLES',al,True);assert json.loads(json.dumps(z))==load(P/'FRONTIER_TABLES.json');b=resamples(rows,cells,dest,True);assert b==load(P/'BOOTSTRAP.json');assert (dest/'FRONTIER_TABLES.md').read_bytes()==(P/'FRONTIER_TABLES.md').read_bytes();assert json.loads(json.dumps(frontier(rows,cells)))==load(P/'FRONTIER.json')
 import numpy as np
 assert np.array_equal(np.load(dest/'resamples.npy'),np.load(G/'resamples.npy'),equal_nan=True) and np.array_equal(np.load(dest/'resample_plan.npy'),np.load(G/'resample_plan.npy'))
 save('REPLAY.json',dict(status='PASS',blocks=len(js),originals=len(rows),all_physical_encodes_decodes=True,packet_hash_exact=True,row_hash_exact=True,all_tables_exact=True,all2000_resamples_and_plan_exact=True),dest)
if __name__=='__main__':run()
