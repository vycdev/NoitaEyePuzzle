"""Serial task stages after the independent1134replay; no concurrent workers."""
from cn1139_common import *
def run(script,*args):
 clock('driver_before',script=script,args=args);p=G/(script.removesuffix('.py')+'_'+('_'.join(args) or 'main')+'.log');print('RUN',script,*args,flush=True)
 with p.open('w') as f:subprocess.run([PY,'-B',str(ROOT/'scripts'/script),*args],stdout=f,stderr=subprocess.STDOUT,check=True)
 print('DONE',script,*args,flush=True)
def main():
 clock('driver_after_stage1');assert read(R/'CONTROLS1139.json')['status']=='PASS' and not (R/'FAILED_CONTROL1139.json').exists();assert read(R/'REPLAY1139.json')['completed_matches']==1085
 run('cn1139_sources.py')
 for step in ['freeze','inputs','calls','select','grade']:run('cn1139_pilot.py',step)
 power=read(R/'POWER1139.json');disposition=dict(stage1=read(R/'REPLAY1139.json')['status'],power151=power['status'],stage52='NOT_RUN_UNLESS_151_FULL_POWERED_AND_TIME',Eye_reads=0)
 if power['status']=='FULL_POWERED' and clock('before_optional52')<5100:
  for step in ['calls','select','grade']:run('cn1139_pilot.py',step,*(['52'] if step=='calls' else []))
  power=read(R/'POWER1139.json');disposition['stage52']='RUN_CONDITIONAL_ON_FULL151'
 if power['status'] not in ['FULL_POWERED','SCREEN_POWERED']:
  write(R/'WALL1139.json',dict(status='WALL1139',stage='power',failure=power['failure'],Eye_reads=0));disposition.update(price='NOT_RUN_UNPOWERED',gate='NOT_RUN_UNPOWERED',Eye='NOT_RUN_UNPOWERED');write(R/'STAGE_DISPOSITION1139.json',disposition);checkpoint('stage2 power wall no Eye access');run('cn1139_close.py');return
 run('cn1139_price.py');price=read(R/'PRICE1139.json') if (R/'PRICE1139.json').exists() else None
 if power['status']=='FULL_POWERED':
  for step in ['freeze','inputs','calls','select','grade']:run('cn1139_gate.py',step)
  gate=read(R/'GATE1139.json');disposition['gate']=gate['status']
 else:gate=None;disposition['gate']='NOT_RUN_SCREEN_POWERED_ONLY'
 chosen=power['chosen_rung'];screen=next(q['screen_powered'] for q in power['rungs'] if q['rung']==chosen);authorized=bool(price and price['PRICED'] and ((gate and gate['passed']) or screen))
 disposition.update(price=price['status'] if price else 'TIME_LIMIT_OR_WALL',Eye='AUTHORIZED_GATED' if authorized and gate and gate['passed'] else 'AUTHORIZED_SCREEN' if authorized else 'NOT_AUTHORIZED');write(R/'STAGE_DISPOSITION1139.json',disposition);clock('stage3_disposition',**disposition);checkpoint('stage3 gate or screen-only disposition before actual-input freeze')
 if authorized:
  run('cn1139_eye.py','freeze');run('cn1139_eye.py','run')
 run('cn1139_close.py')
if __name__=='__main__':main()
