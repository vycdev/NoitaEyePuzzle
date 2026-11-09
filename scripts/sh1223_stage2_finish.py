"""Close the prescribed stage2 dispositions without bypassing copy failures."""
from sh1223_common import *
def main():
 clock('stage2_finish');variants=read(R/'VARIANTS1223.json');cross=read(R/'CROSSCHECK1223.json');rows=[]
 for x in variants['rows']:
  assert not x['pass_screen'],'Unexpected retained initial variant needs full admission before this no-survivor closeout'
  rows.append(dict(name=x['name'],admission='NOT_RUN_DROPPED_COPY_SCREEN',Eye_root='NOT_RUN_DROPPED_COPY_SCREEN',parents_root='NOT_RUN_DROPPED_COPY_SCREEN',root_plants=0,death_certificate='NOT_APPLICABLE_NO_EYE_ROOT_REJECTION',reason=x['reason']))
 dump('ADMISSION1223',dict(utc=utc(),rows=rows,admitted=[],rule='Copy screen prerequisite failed; no later screen is called incomplete or a model rejection.'))
 dump('ROOT1223',dict(utc=utc(),rows=rows,retained=[],actual_Eye_root_calls=0,actual_parent_root_calls=0,root_controls=0))
 dump('EYE_CONTRAST1223',dict(utc=utc(),prescribed_variants='NOT_EVALUABLE_NO_ADMITTED_VARIANTS',rows=[],EYE_CONTRAST1223=None,qualification='No Eye root survival/rejection is inferred from a failed synthetic copy screen; old1216contrasts are historical. New tail rounds have separately named contrast receipts.'))
 dump('STAGE2_1223',dict(utc=utc(),status='PASS'if cross['status']=='PASS'else'STOP_SOLVER_STAGES',crosscheck=pin(R/'CROSSCHECK1223.json'),parents=pin(R/'PARENTS1223.json'),prescribed_admitted=0,root=pin(R/'ROOT1223.json'),elapsed=clock('stage2_complete')))
 dump('STAGE3_1223',dict(utc=utc(),status='NOT_APPLICABLE_NO_RETAINED_PRESCRIBED_VARIANTS',controls=0,pilots=0,gates=0,Eye_R_calls=0,rule='Stage1copy gate forbids advancing these12variants. This is a complete negative disposition, not missing implementation.'))
 if cross['status']=='DISAGREEMENT':dump('SOLVER_STOP1223',dict(utc=utc(),reason='Bundled clean-room disagreement',action='No new solver stages; localise the difference within remaining time.'))
 checkpoint('stage2 prescribed admission root contrast dispositions and stage3 prerequisite closeout')
if __name__=='__main__':main()
