"""Resume only never-launched cohort filter calls after executable-mode repair."""
from cs1213_stage1 import *
def main():
 clock('stage1_permission_repair');rows=[];pending=[];packets=read(G/'inputs/core_packets.json')
 for name in packets:
  tag='full_'+name+'_ALIGN_ONLY';p=G/f'outputs/{tag}.json'
  if p.exists()and p.stat().st_size:
   rows.append(dict(tag=tag,preserved=pin(p)));continue
  pending.append(name)
 end=dt.datetime.fromisoformat(next(json.loads(s)['utc']for s in(R/'CLOCK1213.jsonl').read_text().splitlines()if json.loads(s)['stage']=='stage1'))+dt.timedelta(minutes=50)
 cap=min(130,max(1,math.floor(((end-dt.datetime.now(dt.timezone.utc)).total_seconds()-45)/len(pending))));jobs=[]
 for name in pending:
  tag='full_'+name+'_ALIGN_ONLY';ip=G/f'inputs/{tag}.txt';ip.write_text(serialize(packets[name],cap));jobs.append((tag,[str(G/'core_v2'),str(ip),str(G/f'outputs/{tag}.json'),'256','-2'],cap+5))
 dump('PERMISSION_REPAIR1213',dict(utc=utc(),error='Atomiccopy had644mode; firstqueuedlaunchafterreplacementfailed before any child orfiltertrial. Restored755, fixedfuturecopytocopy2, andusecompiledcore_v2directly.',preserved=rows,pending=pending,prospective_cap=cap,old_error_log=pin(G/'logs/stage1_chain.log'),no_failed_scientific_control=True))
 resources=wave(jobs,'remaining_cohort_filter_sweeps');write(G/'outputs/alignment_resources_resumed.json',resources);clock('stage1_resumed_sweeps_complete')
if __name__=='__main__':main()
