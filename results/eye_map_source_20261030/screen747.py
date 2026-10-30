from study747 import *
from analysis747 import delta,seal_state
from validate747 import audit as slow_audit,rebuild
def selection(rows):
 z={}
 for m in MACHINES:
  entries=[]
  for s in DIALS:
   v=[r for r in rows if r['id']==f'PROPORTIONAL_s{s}__{m}']
   if v:entries.append(dict(s=s,S2=statistics.median(r['S2'] for r in v)))
  candidates=[x for x in entries if x['S2']>=45]
  z[m]=dict(s_star=min(candidates,key=lambda x:(abs(x['S2']-66),x['s']))['s'] if candidates else None,curve=entries)
 return z
def measure(rows):
 out={};retention={};base=[r for r in rows if r['id']=='PROPORTIONAL_s0__K0']
 for m in MACHINES:
  zero=[r for r in rows if r['id']==f'PROPORTIONAL_s0__{m}']
  retention[m]=dict(J=qs([r['J'] for r in zero]),fraction_of111=qs([r['J']/111 for r in zero]),paired_vs_K0=delta(zero,base,'J'))
  for placement in ('PROPORTIONAL','UNIFORM'):
   for s in DIALS:
    v=[r for r in rows if r['id']==f'{placement}_s{s}__{m}']
    z=[r for r in rows if r['id']==f'{placement}_s0__{m}']
    if v:out[f'{placement}_s{s}__{m}']=dict(paired_recovery_vs_s0={f:delta(v,z,f) for f in ('R','J','M')})
 save('SCREEN_PAIRED_RECOVERY.json',out);save('J_RETENTION_S0.json',retention);return retention
def run_screen():
 clock('stage2_redraw_before');jobs=[];base=load(P/'PROTOCOL.json').get('fresh_screen_base',747100000)
 for placement in ('PROPORTIONAL','UNIFORM'):
  for s in DIALS:
   jobs+=specs('screen',64,MACHINES if placement=='PROPORTIONAL' else ['K0','IRREG_R6_3'],s,placement,base,prefix=f'{placement}_s{s}__')
 rows,meta=run('screen',jobs,2000);z=descriptive(rows,'SCREEN_TABLES');select=selection(rows);save('SELECTION.json',select);measure(rows)
 # 16 balanced source blocks, all roles, separately slow detected. The seed
 # replay regenerates eight complete paired block objects from original seeds.
 trials=balanced(base,64)[:16];indices={t:i for i,t in enumerate(trials)}
 selector=lambda p:p['s']==DIALS[((indices[p['trial']]//2)+(0 if p['placement']=='PROPORTIONAL' else 3))%6]
 validation=slow_audit('screen',trials,selector=selector);rebuild('screen','SCREEN_TABLES',resamples=True)
 clock('stage2_checkpoint');return rows,select
if __name__=='__main__':run_screen()
