"""Retry incomplete natural counts inside the original thirty-minute census."""
from tt1015_native import *
def main():
 clock('stage3_retry_before');data=read(R/'CENSUS1015.json')
 if not(R/'CENSUS_FIRST_PASS1015.json').exists():write(R/'CENSUS_FIRST_PASS1015.json',data)
 meta={c['cell']:c for c in cells()};clocks=[json.loads(x)for x in(R/'CLOCK1015.jsonl').read_text().splitlines()];start=next(x['awake_seconds']for x in clocks if x['stage']=='stage3_before');witness_end=next(x['awake_seconds']for x in clocks if x['stage']=='stage3_witness_checkpoint')
 # Conservatively charge the entire first contiguous work interval, including
 # compilation, validation, I/O and idle gaps. The later protocol-edit interval
 # had no census worker. Five extra seconds cover the empty retry precheck.
 first_charge=witness_end-start+5;remaining_budget=max(0,1800-first_charge);deadline=elapsed()+remaining_budget
 write(R/'CENSUS_MACHINE_ACCOUNT1015.json',dict(first_interval_seconds=witness_end-start,safety_seconds=5,remaining_worker_seconds=remaining_budget,budget_seconds=1800,rule='First census start through witness checkpoint all charged; later no-worker protocol-edit interval excluded; serial retry elapsed also charged'))
 todo=sorted([i for i,c in enumerate(data['cells'])if c['e1']['status']!='COMPLETE'],key=lambda i:data['cells'][i]['windows']);attempts=[]
 for z,i in enumerate(todo):
  remain=deadline-elapsed()
  if remain<35:break
  c=data['cells'][i];src=meta[c['cell']];rows=loadcell(src);cap=min(15,remain-25);clock('stage3_retry_cell_before',cell=c['cell'],cap_seconds=cap)
  res=run(rows,c['A'],'RETRY_'+c['cell'],cap=cap);attempts.append(dict(cell=c['cell'],result=res))
  if res['status']=='COMPLETE':
   es=entries(res,rows,src);p=G/'cell_entries'/f'{c["cell"]}_retry.json';write(p,es);c.update(e1=res,newly_compatible=c['e0']['counts']['total']==0 and res['total']>0,new_distinct_cribs=res['distinct']-c['e0']['distinct'],retained_entries=len(es),entries_path=str(p.relative_to(ROOT)),entries_sha256=sha(p),all_retained_corrections_exact=True)
  data['complete']=len(data['cells'])==98 and all(c['e1']['status']=='COMPLETE'for c in data['cells']);data['retry_attempts']=len(attempts);data['seconds']=elapsed()-start;write(R/'CENSUS1015.json',data);write(R/'CENSUS_RETRIES1015.json',dict(attempts=attempts,original_deadline_awake_seconds=deadline,remaining_seconds=deadline-elapsed()))
  clock('stage3_retry_cell_checkpoint',cell=c['cell'],status=res['status'],reason=res.get('reason'),seconds=res.get('wall_seconds'))
 clock('stage3_retry_checkpoint',attempts=len(attempts),complete_cells=sum(c['e1']['status']=='COMPLETE'for c in data['cells']),original_census_seconds=elapsed()-start)
if __name__=='__main__':main()
