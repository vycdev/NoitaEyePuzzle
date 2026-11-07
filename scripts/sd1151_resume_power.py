"""Resume sealed pilot inputs after an output-directory housekeeping failure.

No frozen encoder, source query, key draw, solver, budget or grade is changed.
"""
from sd1151_power import *

def resume_first():
 name='T_LINEAR'; role='pilot'; sealpath=R/f'{name}_PILOT_INPUT_SEAL1151.json'
 doc=read(sealpath)
 for item in doc['files']+doc['truth_files_sealed']:
  assert pin(ROOT/item['path'])==item
 assert subprocess.check_output(['git','show','origin/main:'+str(sealpath.relative_to(ROOT))])==sealpath.read_bytes()
 inputs=[ROOT/z['path'] for z in doc['files']]; outputs=[];paths=[];first_wall=False
 (G/'outputs').mkdir(parents=True,exist_ok=True)
 previous=R/f'{name}_PILOT_OUTPUT_SEAL1151.json'
 sealed_outputs=read(previous)['files'] if previous.exists() else []
 for item in sealed_outputs:assert pin(ROOT/item['path'])==item
 for j,p in enumerate(inputs):
  out=G/'outputs'/p.name
  paths.append(out)
  if sealed_outputs:
   assert str(out.relative_to(ROOT))==sealed_outputs[j]['path']
   outputs.append(read(out));continue
  if first_wall:write(out,dict(status='NOT_RUN_FIRST_PLANT_WALL',complete=False));outputs.append(read(out));continue
  z=standalone(p,out);outputs.append(z)
  if j==0 and z['status']=='WALL':
   first_wall=True;draft(name,'First standalone plant consumer hit its frozen cap.','CONSUMER',z.get('seconds',SOLVER_CAP))
 if not sealed_outputs:
  seal(paths,previous,role=role,id=name,before_grading=True)
  checkpoint('stage4 resume sealed T_LINEAR pilot outputs before answer grading')
 if first_wall:return dict(id=name,status='WALL',where='CONSUMER',correct_counts=[],outputs_sealed=True)
 truths=[read(ROOT/z['path']) for z in doc['truth_files_sealed']]
 grades=[grade(name,t,z,read(p)['ciphertext']) for t,z,p in zip(truths,outputs[:2],inputs[:2])]
 nulls=[]
 for p,z in zip(inputs[2:],outputs[2:]):
  if z['status']=='SAT':
   assert reference(name,z['key'],z['plaintext'])==read(p)['ciphertext']
   f=lm.score(z['plaintext']);nulls.append(dict(status='SAT',A27_v3=f,readable=bool(f['accepted_v3'])))
  else:nulls.append(dict(status=z['status'],readable=False if z['status']=='UNSAT' else None))
 passed=sum(g['pass_owner'] for g in grades);ok=passed==2 and all(z['readable'] is False for z in nulls)
 result=dict(id=name,status='FULL_POWERED' if ok else 'NOT_FULL_POWERED',correct_counts=[g['correct'] for g in grades],owner_passes=passed,threshold=2,nulls=nulls,grades=grades,cases=[dict(status='BUILT',seed=s,book=t['book'],source_attempts=t['source_attempts']) for s,t in zip(doc['seeds'],truths)],null_receipts=[],outputs_sealed=True,marginal=False,source_cap=SOURCE_CAP,solver_cap=SOLVER_CAP,resumed_from_pushed_input_seal=True)
 write(R/f'{name}_PILOT_GRADE1151.json',result);return result

def main():
 clock('stage4_resume_before')
 frozen=read(R/'POWER_FREEZE1151.json')
 for x in frozen['code']:
  assert pin(ROOT/x['path'])==x
 write(R/'POWER_RESUME1151.json',dict(status='SEALED_INPUT_RESUME',reason='The original controller left a pushed T_LINEAR pilot input seal and no output artifacts. Its output directory was absent. Create the owned output directory and run the exact sealed inputs; no regeneration, key redraw, solver edit or budget change.',original_input_seal=pin(R/'T_LINEAR_PILOT_INPUT_SEAL1151.json'),Eye_imports=0))
 lm.prepare();pilots=[resume_first()];gates=[];names=frozen['models'];scope=read(R/'SOURCESAT_SPEC1151.json')['scope_order']
 write(R/'PILOT1151.json',dict(rows=pilots))
 if pilots[0]['status']=='FULL_POWERED':gates.append(cohort(names[0],scope.index(names[0]),True));write(R/'OWNER_GATE1151.json',dict(rows=gates))
 for name in names[1:]:
  p=cohort(name,scope.index(name));pilots.append(p);write(R/'PILOT1151.json',dict(rows=pilots))
  if p['status']=='FULL_POWERED':gates.append(cohort(name,scope.index(name),True));write(R/'OWNER_GATE1151.json',dict(rows=gates))
 write(R/'OWNER_GATE1151.json',dict(rows=gates))
 clock('stage4_complete',pilots=len(pilots),powered=sum(p['status']=='FULL_POWERED' for p in pilots),gates=len(gates),passed=sum(p['status']=='GATE_PASS' for p in gates))
 checkpoint('stage4 pilots owner gates and first-wall request drafts')

if __name__=='__main__':main()
