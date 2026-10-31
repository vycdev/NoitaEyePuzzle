print("CONTROLLER_ENTRY_753",flush=True)
import faulthandler
faulthandler.enable()
faulthandler.dump_traceback_later(45,repeat=True)

"""Pinned replay controls; these precede all production packets."""
from run753 import *
def main():
 start=clock('stage0_before');rows=[]
 for tag in [749200100,749200101,463000008,463000009,744400002]:
  assert clock('stage0_case')['awake_seconds']-start['awake_seconds']<1500
  r=run(tag,f'control_{tag}',120,'first' if tag==744400002 else 'catalogue');out=read(r['output'])
  if tag in [749200100,749200101]:
   ref=read(f'generated/references/{tag}.json');assert canonical(out)==canonical(ref);assert len(out['classes'])==2 and out['complete'];r['expected_conflicts']={749200100:90246,749200101:105387}[tag];r['conflict_match']=r['conflicts']==r['expected_conflicts']
  elif tag==744400002:
   ref=read(f'generated/references/{tag}.json');assert out['classes'][0]['plaintext'] in [x['plaintext'] for x in ref['classes']]
  else:assert out['complete'] and not out['classes']
  r['control']='PASS';rows.append(r);save('SOLVER_CONTROLS.json',dict(status='RUNNING',rows=rows))
 r=run(744400002,'forced_cap',.05,'first');assert r['status']=='UNKNOWN' and r['classes']==0;rows.append(r)
 save('SOLVER_CONTROLS.json',dict(status='PASS',rows=rows,checkpoint=clock('stage0_solver_checkpoint')))
if __name__=='__main__':main()
