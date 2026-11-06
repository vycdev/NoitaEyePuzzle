"""At most two serial one-thread puzzle workers; no background helper survives."""
from cd1089_common import *

def waves(jobs):
 pending=iter(jobs);live={};failed=[]
 def launch(job):
  label,args=job;log=(G/f'{label}.log').open('w');child=subprocess.Popen([PY,*args],stdout=log,stderr=subprocess.STDOUT);live[child.pid]=(label,child,log)
 for _ in range(min(2,len(jobs))):launch(next(pending))
 while live:
  # A blocking wait for our own children; no polling or other-process access.
  pid,status=os.wait();assert pid in live
  label,child,log=live.pop(pid);child.returncode=os.waitstatus_to_exitcode(status);log.close()
  if child.returncode:failed.append((label,child.returncode))
  if not failed and not(G/'STOP_REVIEW1089.json').exists():
   job=next(pending,None)
   if job is not None:launch(job)
 assert not failed,failed

def stage1():
 waves([(f'refutation_{n}',['scripts/cd1089_stage1.py','recipe',n])for n in ['TOPDECK','PORT7','PORT10','BANK1','BANK2','H27']])
 subprocess.run([PY,'scripts/cd1089_stage1.py','finish'],check=True)

def stage2():
 from cd1089_ladder import freeze,prepare
 clock('stage2_before');freeze()
 kept=read(R/'LADDER_FREEZE1089.json')['recipes']
 # Sources are selected once by the controller; workers never race on reservations.
 from cd1089_sources import sources
 for slot,label in [(1,'rung0'),(2,'rung1'),(3,'rung2'),(4,'gate')]:sources(slot,label)
 waves([(f'ladder_{n}',['scripts/cd1089_driver.py','recipe2',n])for n in kept])
 rows=[read(R/f'STATUS_{n}1089.json')for n in kept]
 write(R/'LADDER1089.json',dict(recipes=rows,gated=[r['recipe']for r in rows if r.get('gated')],eye_calls=0))
 clock('stage2_complete',gated=sum(r.get('gated',False)for r in rows));checkpoint('stage2 crib ladder and separate owner gate results')

def recipe2(name):
 from cd1089_ladder import prepare,run
 clock('stage2_recipe_before',recipe=name);f=read(R/'LADDER_FREEZE1089.json');cohorts=[];last=None;verdict=None
 for rung in range(3):
  if (dt.datetime.now(dt.timezone.utc)-START).total_seconds()>6780:
   verdict='TIME_LIMIT';break
  prepare(name,rung,'pilot');run(name,rung,'pilot')
  subprocess.run([PY,'scripts/cd1089_ladder.py','grade',name,str(rung),'pilot'],check=True)
  grade=read(R/f'{name}_pilot{rung}_GRADE1089.json');cohorts.append(dict(rung=rung,successes=grade['successes'],grade=pin(R/f'{name}_pilot{rung}_GRADE1089.json')))
  if not grade['passed']:
   verdict='CRIB_WALL'if rung==0 else 'SHORTEST_PASSED';break
  last=rung
 gated=False;gate=None
 if last is not None and (dt.datetime.now(dt.timezone.utc)-START).total_seconds()<6780:
  # Lstar is frozen after the pilot ladder and before fresh gate plants.
  write(R/f'LSTAR_{name}1089.json',dict(recipe=name,rung=last,shape=f['shapes'][last],before_gate_plants=True,pilots=cohorts))
  prepare(name,last,'gate');run(name,last,'gate')
  subprocess.run([PY,'scripts/cd1089_ladder.py','grade',name,str(last),'gate'],check=True)
  gate=read(R/f'{name}_gate{last}_GRADE1089.json');gated=gate['passed'];verdict='GATED'if gated else 'GATE_FAIL'
 write(R/f'STATUS_{name}1089.json',dict(recipe=name,verdict=verdict or 'TIME_LIMIT',Lstar=None if last is None else f['shapes'][last],rung=last,gated=gated,pilots=cohorts,gate_successes=None if gate is None else gate['successes'],gate_null_empty=None if gate is None else sum(n['empty']for n in gate['nulls']),eye_calls=0))
 clock('stage2_recipe_complete',recipe=name,verdict=verdict,gated=gated)

if __name__=='__main__':
 if sys.argv[1]=='recipe2':recipe2(sys.argv[2])
 else:globals()[sys.argv[1]]()
