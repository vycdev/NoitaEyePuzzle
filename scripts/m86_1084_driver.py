from m86_1084_common import *
def run(script,*args):subprocess.run([PY,'scripts/m86_1084_'+script+'.py',*args],check=True)
def main():
 clock('stage2_before');run('campaign','freeze');status=[]
 for m in MODELS:
  if clock('candidate_before',model=m)>9600:break
  row=dict(model=m)
  for phase in ['pilot','gate']:
   run('campaign','prepare',m,phase);run('campaign','run',m,phase);run('campaign','grade',m,phase);g=read(R/f'{m}_{phase}_GRADE1084.json');row[phase]=g['successes'];row[phase+'_passed']=g['passed']
   if not g['passed']:break
  if row.get('gate_passed'):
   run('eye','eye',m)
   if(R/f'{m}_EYE_CLASS_SEAL1084.json').exists():run('eye','readout',m)
   row['eye']=read(R/f'{m}_EYE1084.json')['verdict']
  status.append(row);write(R/'STATUS1084.json',dict(candidates=status));checkpoint(f'{m} candidate checkpoint')
 clock('stage2_complete',candidates=len(status));checkpoint('all four ranked candidates settled')
if __name__=='__main__':main()
