import sys;sys.dont_write_bytecode=True
from cl1031_calls import *
from concurrent.futures import ThreadPoolExecutor

def main():
 clock('stage4_eye_release_check');gate=read(R/'GATE1031.json');census_result=read(R/'EYE_CENSUS1031.json')
 if gate['status']!='PASS':
  write(R/'EYE_RUN1031.json',dict(status='NOT_RUN_GATE_FAILED',calls=0,keys=0,reason='Only one actual-input fit is authorized after an owner-gate pass.'));write(R/'REQUEST_DRAFT_1031.json',dict(submitted=False,status='UNQUALIFIED_GATE_FAILED',gate=pin(R/'GATE1031.json'),census=pin(R/'EYE_CENSUS1031.json'),remaining=[],kill_limits='No helper remains; no job submitted.',resume_limits='No Eye fitting or repeated frozen call; a new method requires new direction and a fresh owner gate.'));return
 rows=[json.loads(v)for v in Path(census_result['full_survivor_list']['path']).read_text().splitlines()];survivors=sorted(r['entry']for r in rows if r['kind']=='parent'and r['surviving_keyword_count']);count=read(R/'NULL_PRICE1031.json')['nulls_per_entry'];queue=[]
 # Full null queue precedes every Eye parent; no dead parent is fitted.
 for kind in ['null','parent']:
  for j in survivors:
   for i in range(count)if kind=='null'else[-1]:
    old=historical(G/'inputs'/f'census_{j}_{i}.in');old.update(cap=300,limit=1,fault=0);name=f'eye_survivor_{j}_{i}';write(G/f'{name}_packet.json',old);queue.append(dict(name=name,entry=j,kind=kind,null_index=i,seed=1031500000+4*j+(i if i>=0 else 3),packet=pin(G/f'{name}_packet.json')))
 # Six300s calls fit30machine minutes even if every call caps. Remainder
 # is a concrete hashed queue for a later request, never automatically run.
 selected=queue[:6];remaining=queue[6:];write(R/'EYE_RUN_PROTOCOL1031.json',dict(status='FROZEN_BEFORE_FITTING',utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),gate=pin(R/'GATE1031.json'),binary=pin(G/'portfolio'),model=pin(H13/'generated/models/A27_order5.bin'),cap_seconds=300,machine_minutes=30,order='all survivor nulls before any Eye parent',surviving_parent_entries=survivors,selected=selected,remaining=remaining,first_witness_stop=True,any_key='Stop all science, preserve witness, report immediately and followTier2'))
 if not selected:
  write(R/'EYE_RUN1031.json',dict(status='EMPTY_SURVIVOR_QUEUE',calls=0,keys=0,fitted_parent_calls=0,fitted_null_calls=0,readable=False));write(R/'REQUEST_DRAFT_1031.json',dict(submitted=False,status='NO_SURVIVORS_NO_REQUEST',remaining=[],protocol=pin(R/'EYE_RUN_PROTOCOL1031.json'),kill_limits='No helper remains; no job submitted',resume_limits='No dead entry may be retried; a new menu requires new direction and its frozen gate.'));return
 results=[]
 # Sequential calls make any emitted puzzle key an immediate stop boundary.
 for c in selected:
  hs,s=call(c['name'],read(c['packet']['path']),4,c['seed']);results.append(dict(**c,summary=s))
  if hs:
   write(R/'TIER2_STOP1031.json',dict(reason='Complete fitted puzzle key',call=results[-1],witness_hash=s['output']));write(R/'EYE_RUN1031.json',dict(status='TIER2_STOP',calls=len(results),keys=len(hs),results=results));raise RuntimeError('TIER2_COMPLETE_KEY_STOP')
 write(R/'EYE_RUN_OUTPUT_SEAL1031.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),outputs=[r['summary']['output']for r in results]));write(R/'EYE_RUN1031.json',dict(status='COMPLETED_SELECTED_QUEUE',calls=len(results),keys=0,fitted_parent_calls=sum(r['kind']=='parent'for r in results),fitted_null_calls=sum(r['kind']=='null'for r in results),results=results,readable=False))
 write(R/'REQUEST_DRAFT_1031.json',dict(submitted=False,status='REMAINDER_DRAFT'if remaining else'QUEUE_COMPLETE',remaining=remaining,protocol=pin(R/'EYE_RUN_PROTOCOL1031.json'),binary=pin(G/'portfolio'),model=pin(H13/'generated/models/A27_order5.bin'),kill_limits='300native seconds per call, at most2single-thread numerical workers, stop on any complete key, no other paths/processes',resume_limits='Owner/orchestrator direction required; only hashed unrun queue entries; never repeat completed capped calls; freeze a new total machine budget before resume.'))
 clock('stage4_eye_complete',calls=len(results),keys=0)
if __name__=='__main__':main()
