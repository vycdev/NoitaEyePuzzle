"""Final numerical implementation validation before the fresh decoder freeze."""
from em1170_common import *
def main():
 clock('final_preplant_before')
 for name in ('certifier','viterbi.dylib'):
  p=G/name;dst=G/(name+'.initial');dst.write_bytes(p.read_bytes())
 builds=[]
 for target in ('cert','viterbi','null'):
  m=child('scripts/em1170_build.py',[target],120,'final_build_'+target);assert m['reason']=='EXIT';builds.append(m)
 for script,tag in [('scripts/em1170_restore.py','restore_replay'),('scripts/em1170_score.py','scorer'),('scripts/em1170_validate.py','final_numerics')]:
  if tag=='final_numerics':os.environ['EM1170_CONTROL_PREFIX']='final_'
  m=child(script,[],120,tag);assert m['reason']=='EXIT'
 os.environ['EM1170_CONTROL_PREFIX']='final_';subprocess.run([PY,'scripts/em1170_controls.py'],check=True)
 assert read(R/'CONTROLS_FINAL1170.json')['status']=='PASS';assert read(R/'NUMERICAL_CONTROLS_FINAL1170.json')['status']=='PASS'
 write(R/'FINAL_VALIDATION1170.json',dict(status='PASS',original_controls=pin(R/'CONTROLS1170.json'),final_controls=pin(R/'CONTROLS_FINAL1170.json'),original_numerics=pin(R/'NUMERICAL_CONTROLS1170.json'),final_numerics=pin(R/'NUMERICAL_CONTROLS_FINAL1170.json'),amendment=pin(R/'LM_NUMERICAL_AMENDMENT1170.json'),certifier=pin(G/'certifier'),viterbi_library=pin(G/'viterbi.dylib'),null_library=pin(G/'independent.dylib'),builds=builds,scorer=pin(R/'SCORER1170.json'),scope_corrections=pin(R/'SCOPE_CORRECTIONS1170.json'),all_before_fresh_plants=True))
 count=read(ROOT/'results/zsucc_1167_20261107/COUNTGATE1167.json');write(R/'COUNTGATE1170.json',dict(status='PASS',rule='Unchanged COUNTGATE1141;exact1167 paid count transferred by the proven invertible3-to28 coordinate change.',M1=next(x for x in count['rows'] if x['model']=='M1'),source=pin(ROOT/'results/zsucc_1167_20261107/COUNTGATE1167.json'),scaling=pin(ROOT/'results/zsucc_1167_20261107/COORDINATE_SCALING1167.json'),independent_scaled_replay=pin(R/'NUMERICAL_CONTROLS_FINAL1170.json')))
 clock('final_preplant_complete');checkpoint('stage1 final probability and physical controls before fresh decoder freeze')
if __name__=='__main__':main()
