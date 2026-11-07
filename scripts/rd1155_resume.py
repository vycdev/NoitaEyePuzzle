"""Administrative stage2 resume; preserves all completed frozen pilot calls."""
from rd1155_ladder import *
def run():
 before('stage2_resume_after_git_delivery_interruption')
 rows=read(R/'LADDER_PROGRESS1155.json')['rows'];seals=read(R/'PILOT_INPUT_SEAL1155.json')['rows'];forward=[c for c in classes() if c['path']=='FORWARD']
 write(R/'RESUME1155.json',dict(reason='Concurrent owned administrative edits during a rejected-push retry left an unstaged worktree. Commit those edits and rebase, then resume without redoing any solver call.',retained_outputs=[r['output'] for r in rows],retained_classes=[c['id'] for c in forward if any(r['class_id']==c['id'] and r['rung']=='K2' and r['kind']=='plant' for r in rows)],solver_model_source_budget_selection_unchanged=True))
 for cl in forward:
  cid=cl['id']
  if any(r['class_id']==cid and r['rung']=='K2' and r['kind']=='plant' for r in rows):continue
  for case in range(2):
   c=bounded('rd1155_ladder.py',['make_plant',cid,str(case)]);assert c['status']=='DONE',c;seals.append(read(G/f'inputs/seal_{cid}_{case}.json'))
  write(R/'PILOT_INPUT_SEAL1155.json',dict(status='SEALED_BEFORE_DECODING_FOR_EACH_CLASS',rows=seals))
  stop=False
  for rung in ['K0','K1','K2','R1_49','R1_24','R1_12','R2']:
   if stop:break
   for case in range(2):
    rec=invoke(cid,case,rung,'plant');rows.append(rec);nr=invoke(cid,case,rung,'null');rows.append(nr);write(R/'LADDER_PROGRESS1155.json',dict(rows=rows))
    if not rec['FULL_POWERED']:
     if rung=='K2':stop=True
     break
  checkpoint('stage2 '+cid+' resumed ladder checkpoint')
 result=[]
 for cl in forward:
  cid=cl['id'];rr=[r for r in rows if r['class_id']==cid];rungs=[]
  for rung in ['K0','K1','K2','R1_49','R1_24','R1_12','R2']:
   ps=[r for r in rr if r['rung']==rung and r['kind']=='plant'];ns=[r for r in rr if r['rung']==rung and r['kind']=='null']
   rungs.append(dict(rung=rung,plants=ps,nulls=ns,status='NOT_RUN_K2_WALL' if not ps else 'FULL_POWERED' if len(ps)==2 and all(r['FULL_POWERED'] for r in ps) and all(r['status']=='UNSAT' for r in ns) else 'WALL',solved=sum(r['FULL_POWERED'] for r in ps),walled=sum(not r['FULL_POWERED'] for r in ps),seconds=sum(r['seconds'] for r in ps+ns)))
  powered=[int(r['rung'].split('_')[1]) for r in rungs if r['rung'].startswith('R1_') and r['status']=='FULL_POWERED']
  result.append(dict(class_id=cid,paid_bits=cl['paid_bits'],rungs=rungs,L_star=min(powered) if powered else None,R2_FULL_POWERED=next(r for r in rungs if r['rung']=='R2')['status']=='FULL_POWERED'))
 write(R/'LADDER1155.json',dict(status='COMPLETE',classes=result,rows=rows,output_seal=[r['output'] for r in rows],gate_candidates=[r['class_id'] for r in result if r['R2_FULL_POWERED']],no_Eye_reads=True))
 write(R/'WALL_PRICE1155.json',dict(status='PRICED_K2_WALLS_NOT_R2_REQUEST',rows=[dict(class_id=r['class_id'],full_model_paid_bits=r['paid_bits'],K2=[p for x in r['rungs'] if x['rung']=='K2' for p in x['plants']],budget_seconds=45,outer_seconds=60,solver=read(R/'LADDER_PROTOCOL1155.json')['solver']) for r in result],qualification='Fullmodel paid bits are transferred unchanged from1153, not a count of remaining supplied-plaintext keys. No R2wall or long-job readiness is inferred.'))
 before('stage2_complete');checkpoint('stage2 complete preserved ladder correct counts and wall prices')
if __name__=='__main__':run()
