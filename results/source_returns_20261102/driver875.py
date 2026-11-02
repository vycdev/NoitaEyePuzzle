"""Run the scientific gate sequence; stages each write their own checkpoints."""
from common875 import *
import runpy,contextlib
def call(script,*args):
 clock('before_'+script,args=list(args));p=G/(script.removesuffix('.py')+'_'+('_'.join(args)or'run')+'.log')
 with p.open('w') as f,contextlib.redirect_stdout(f),contextlib.redirect_stderr(f):
  previous=sys.argv;sys.argv=[script,*args]
  try:runpy.run_path(str(D/script),run_name='__main__')
  finally:sys.argv=previous
def run():
 # Stages share one Python process; only the single-thread Node worker is a child.
 call('protocol875.py');call('controls875.py');call('study875.py','pilot');call('power875.py')
 if read(D/'POWER.json')['pass']:
  write(D/'MAIN_RULE_FREEZE.json',dict(utc=clock('main_rules_fixed')['utc'],protocol_sha256=sha(D/'PROTOCOL.json'),controls_sha256=sha(D/'CONTROLS.json'),power_sha256=sha(D/'POWER.json'),frames=read(D/'FRAMES.json'),selected=read(D/'REVISION_SELECTION.json'),code={p.name:sha(p) for p in D.iterdir() if p.suffix in ['.py','.cpp','.cjs']},sealing_commit=False,anatomy_sizes=read(D/'PROTOCOL.json')['anatomy'],laws_per_cell=1024,nulls_per_selected_machine=512))
  call('study875.py','anatomy');call('study875.py','laws')
 else:checkpoint('main_not_run',reason='UNPOWERED by the pre-main whole-rule gate',power=read(D/'POWER.json')['checks'])
 call('validate875.py')
if __name__=='__main__':run()
