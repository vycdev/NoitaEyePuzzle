"""Resume sealed HEAVYMOVE pilot after a JSON-only NumPy scalar repair."""
from hw1321_run import *
def run():
 clock('pilot_resume_before');seal=read(R/'SEAL_PILOT_0.json');rows=[]
 for pp in seal['outputs']:
  path=ROOT/pp['path'];assert pin(path)==pp;tag=path.stem;p=read(G/'inputs'/(tag+'.json'));rows.append(grade(tag,p,path))
 dump('PILOT',dict(status='CHECKPOINT',rows=rows,passes=sum(r['pass_rule']for r in rows)))
 dump('SERIALIZATION_REPAIR',dict(utc=utc(),error='NumPy bool scalar in true_move_marginal_maximum was not JSON serializable. Both English selected outputs had already completed and been sealed.',repair='Convert only the diagnostic comparison to Python bool; regrade those exact seal-pinned outputs. No solver, plant, selection, scorer, budget, or search result changes. Resume only the two never-started Finnish calls.',current=pin(ROOT/'scripts/hw1321_run.py'),prior=read(R/'PROTOCOL.json')['solver'][0],sealed_outputs=seal['outputs']))
 more=batch('PILOT_FI',[job('whole_'+p,p,fraction=1)for p in ('w4_fi0','w4_fi1')]);rows+=more
 dump('PILOT',dict(status='COMPLETE'if len(rows)==4 else'TIME_LIMIT',rows=rows,passes=sum(r['pass_rule']for r in rows)))
 clock('pilot_checkpoint');print([(r['tag'],r['certificate'],r['names'],r['exact_move_rows'])for r in rows],flush=True)
if __name__=='__main__':run()
