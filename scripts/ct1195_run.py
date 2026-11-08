"""Sequential stage controller, with no overlapping numerical solver children."""
from ct1195_common import *

def stage(n):
 clock('controller_before_stage',number=n)
 with (G/f'logs/stage{n}.log').open('w') as f:
  p=subprocess.run([PY,str(ROOT/f'scripts/ct1195_stage{n}.py')],stdout=f,stderr=subprocess.STDOUT)
 if p.returncode:raise RuntimeError(f'Stage{n} failed; see its owned log')

def main():
 # Stage0 and controls have their own committed checkpoints already.
 for n in (2,3,4,5):stage(n)
 clock('absorbing_tail_start');checkpoint('all bounded stages checkpoint before absorbing census extension')
 research_end=START+dt.timedelta(minutes=190)
 remaining=(research_end-dt.datetime.now(dt.timezone.utc)).total_seconds()
 if remaining>15 and (G/'outputs/census_state.json').exists():
  from ct1195_stage4 import census
  census(max(0,remaining-40),True)
 # If the entire permitted census has finished, spend any full remaining
 # 1800-second slot on fresh no-crib naming-first synthetic controls.
 remaining=(research_end-dt.datetime.now(dt.timezone.utc)).total_seconds();i=0
 while remaining>1920:
  books=read(R/'SOURCES1195.json')['books'];ip=G/f'inputs/tail_plant{i}_build.json';op=G/f'outputs/tail_plant{i}_build.json';write(ip,dict(name='LP',seed=1195700000+i,book=books[i%6]['book'],tag=f'tail_{i}'))
  assert child('scripts/ct1195_source.py',[ip,op],120,f'tail_source_{i}')['reason']=='EXIT';p=read(op);a=read(ROOT/p['answer']['path']);r=call(dict(model=a['model'],ct=a['ciphertext'],engine='N'),1800,f'tail_R_N_{i}')
  from ct1195_controls import grade
  with (R/'TAIL1195.jsonl').open('a') as f:f.write(json.dumps(dict(case=i,plant=p,result=r,grade=grade(r,a)))+'\n')
  checkpoint(f'absorbing fresh no-crib N call {i}');i+=1;remaining=(research_end-dt.datetime.now(dt.timezone.utc)).total_seconds()
 clock('research_complete',unused_to_hard_limit=(DEADLINE-dt.datetime.now(dt.timezone.utc)).total_seconds());write(R/'RESEARCH_COMPLETE1195.json',dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),unused_to_hard_limit=(DEADLINE-dt.datetime.now(dt.timezone.utc)).total_seconds(),closeout_reserve_seconds=1200))
if __name__=='__main__':main()
