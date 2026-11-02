from common878 import *
import runpy,contextlib

def call(name,*args):
 clock('before_'+name,args=list(args));path=G/(name+'_'+('_'.join(args)or'run')+'.log')
 with path.open('w')as f,contextlib.redirect_stdout(f),contextlib.redirect_stderr(f):
  prev=sys.argv;sys.argv=[name+'.py',*args]
  try:runpy.run_path(str(D/(name+'.py')),run_name='__main__')
  finally:sys.argv=prev

def run():
 call('controls878');call('census878_run');call('study878','pilot');call('power878')
 power=read(D/'POWER.json')
 if power['pass']:
  write(D/'MAIN_RULE_FREEZE.json',dict(utc=clock('main_rules_fixed')['utc'],protocol=sha(D/'PROTOCOL.json'),controls=sha(D/'CONTROLS.json'),plans=sha(D/'PLANS.json'),selection=read(D/'SELECTION.json'),power=sha(D/'POWER.json'),code={p.name:sha(p)for p in D.iterdir()if p.suffix in ['.py','.cpp','.cjs']},sealing_commit=False))
  call('study878','anatomy')
  if power['reachable']:call('study878','laws')
  else:checkpoint('law_main_not_run',reason='CANNOT_REACH: no MAPW-qualified selected setting passes the reachability prerequisite')
 else:checkpoint('mains_not_run',reason='UNPOWERED measured whole-rule gate')
 call('validate878')
 checkpoint('research_complete')
if __name__=='__main__':run()
