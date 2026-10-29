import asyncio,json,os,sys,time
from redteam_detector_20261029 import OUT,ROOT,save,checkpoint,detect
from redteam_run_counter_20261029 import run,AE
async def parent():
 checkpoint('stage5_start');start=time.monotonic();deadline=start+1800
 save('STAGE5_PROTOCOL.json',dict(start_monotonic=start,deadline_monotonic=deadline,cap_s=1800,trials=list(range(16)),cells=['pure_rotation_D'+str(d) for d in range(3)]+['cycle83_anchor_site_D'+str(d) for d in range(3)],scope='Descriptive paired step63 seeds; independent exhaustive-start Python detector; frozen max8 counter, no Eye fitting; perpacket 600 seconds/2 billion nodes; two own serial worker processes.'))
 procs=[]
 for worker in range(2):
  log=(OUT/'generated'/('dose_worker_'+str(worker)+'.log')).open('w')
  p=await asyncio.create_subprocess_exec(sys.executable,'-B',str(ROOT/'scripts/redteam_dose_20261029.py'),str(worker),str(deadline),stdout=log,stderr=log);procs.append((p,log))
 try:await asyncio.wait_for(asyncio.gather(*(p.wait() for p,l in procs)),timeout=1805)
 except asyncio.TimeoutError:
  for p,l in procs:
   if p.returncode is None:p.terminate()
  await asyncio.gather(*(p.wait() for p,l in procs))
 finally:
  for p,l in procs:l.close()
 rows=[]
 for w in range(2):
  path=OUT/'generated'/('DOSE_RESULTS_'+str(w)+'.jsonl')
  if path.exists():rows.extend(json.loads(x) for x in path.read_text().splitlines())
 save('STAGE5_RAW.json',rows);checkpoint('stage5_computed')
def worker(w,deadline):
 packets=[json.loads(x) for x in (OUT/'generated/DOSE_PACKETS.jsonl').read_text().splitlines()]
 with (OUT/'generated'/('DOSE_RESULTS_'+str(w)+'.jsonl')).open('w') as out:
  for idx,p in enumerate(packets):
   if idx%2!=w:continue
   left=deadline-time.monotonic()
   if left<5:break
   start=time.monotonic();H=detect(p['S']);detection=time.monotonic()-start;offsets={}
   for h in H:offsets.setdefault((h['i'],h['j']),set()).add(h['offset'])
   r=run(p['S'],H,seconds=min(600,max(1,deadline-time.monotonic()-2)))
   row={k:p[k] for k in ['cell','law','dose','trial']};row.update(passages=len(H),extras=sum((h['i'],h['j'],h['start'],h['end'],h['other_start']) not in AE for h in H),max_offsets=max([len(v) for v in offsets.values()] or [0]),detector_seconds=detection,counter=r,total_seconds=time.monotonic()-start)
   out.write(json.dumps(row)+'\n');out.flush();print(json.dumps({k:v for k,v in row.items() if k!='counter'}),flush=True)
if __name__=='__main__':
 if len(sys.argv)>1:worker(int(sys.argv[1]),float(sys.argv[2]))
 else:asyncio.run(parent())
