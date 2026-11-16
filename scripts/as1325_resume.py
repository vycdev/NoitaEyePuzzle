"""Regrade sealed W8 outputs after a diagnostic-only JSON integer conversion."""
from as1325_run import *

def run():
 clock('pilot_resume_before');seal=read(R/'SEAL_PILOT_0.json');rows=[]
 for pp in seal['outputs']:
  path=ROOT/pp['path'];assert pin(path)==pp;p=read(G/'inputs'/(path.stem+'.json'));rows.append(grade(path.stem,p,path))
 dump('PILOT',dict(status='CHECKPOINT',rows=rows,passes=sum(r['pass_rule']for r in rows)))
 dump('SERIALIZATION_REPAIR',dict(utc=utc(),issue='NumPy int64 assignment_correct_entries in post-answer row diagnostic cannot serialize to JSON.',repair='Convert this diagnostic count to Python int; exact same seal-pinned W8 outputs graded. No solver, smoother, rounding, budget, source, selection or output changes. Resume only the two never-started free calls.',frozen=read(R/'PROTOCOL_pilot.json')['solver'][0],current=pin(ROOT/'scripts/as1325_run.py'),outputs=seal['outputs']))
 more=batch('PILOT_FREE',[job('whole_free_'+lang,'pilot_free_'+lang,'free',1.)for lang in ('en','fi')]);rows+=more
 dump('PILOT',dict(status='COMPLETE'if len(rows)==4 else'TIME_LIMIT',rows=rows,passes=sum(r['pass_rule']for r in rows)))
 clock('pilot_checkpoint');print('PILOT_FINISHED',[(r['tag'],r['certificate'])for r in rows],flush=True)

if __name__=='__main__':run()
