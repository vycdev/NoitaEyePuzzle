"""Collect exposed pilots without treating scored proposals as puzzle solutions."""
from rt1171_model import *

def main():
 rows=[]
 for method in('X','Y','YFIX'):
  for i in range(2):
   p=G/f'outputs/{method}_A_development{i}.json'
   if not p.exists():continue
   out=read(p);req=read(G/f'inputs/development{i}.json');r=dict(method=method,plant=1168100000+i,status=out['status'],seconds=out['seconds'],certified_keys=len(out['keys']),output=pin(p))
   if method=='X':
    r.update(candidate_iterations=out['attempts'],nodes=out['nodes'],max_assigned_depth=out['max_assigned_depth'],tried_by_depth=out['tried_by_depth'],passed_by_depth=out['passed_by_depth'],max_body_horizons=out['max_body_horizons'])
    cells=sorted([(k,b,j)for b,row in enumerate(out['cell_rejections'])for j,k in enumerate(row)if k],reverse=True)
    r['leading_rejection_cells']=[dict(body=b,cell=j,count=k)for k,b,j in cells[:12]]
   else:
    ct=encrypt(req['crib'],out['best_proposal_tapes'],req['known_q']);actual=sum(x==y for row,truth in zip(ct,req['ciphertext'])for x,y in zip(row,truth));r.update(raw_move_evaluations=out['proposals'],best_proposal_score=out['best_score'],best_proposal_uncorrected_matches=actual,true_key_score=1027,restarts=out['restarts'],candidate_keys_counted=len(out['keys']))
    if method=='Y':assert actual==out['best_score']
   for k in out['keys']:assert certify(req,k)is not None
   rows.append(r)
 original=[r for r in rows if r['method']in('X','Y')];wall=len(original)==4 and all(r['certified_keys']==0 for r in original)
 write(R/'PILOT1171.json',dict(status='REPLICATED_WALL'if wall else'ORIGINAL_PILOT_POWER',rows=rows,first_wall_routes_to='skip fresh Stages2-3; one stated fix and one re-pilot, then fallback',fresh_plants_generated=0,gate_credit=0))
 return wall
if __name__=='__main__':main()
