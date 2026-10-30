from study747 import *
from analysis747 import report,seal_state,delta
from validate747 import audit as slow_audit,rebuild
from power747 import plan as power_plan
def stage_jobs(stage,n,stars,base,null_n=0,instrument=False):
 jobs=[]
 for i,t in enumerate(balanced(base,n)):
  # Frozen arm order; identical s gets a common source object and key core.
  for s in dict.fromkeys(stars[m] for m in MAIN):
   jobs.append(dict(trial=t,stage=stage,s=s,placement='PROPORTIONAL',variant='FULL',kind='GIBBS',machines=[m for m in MAIN if stars[m]==s],null=i<null_n,cell_prefix=''))
  if instrument:jobs.append(dict(trial=t,stage=stage,s=0,placement='PROPORTIONAL',variant='FULL',kind='GIBBS',machines=['K0','R_6_3'],null=False,cell_prefix='INSTRUMENT_s0__'))
 return jobs
def run_pilot():
 clock('stage3_before');sel=load(P/'SELECTION.json');stars={m:sel[m]['s_star'] for m in MAIN};assert all(s is not None for s in stars.values()),stars
 rows,meta=run('pilot',stage_jobs('pilot',128,stars,747200000,32,True),1250);descriptive(rows,'PILOT_TABLES')
 inst=delta([r for r in rows if r['id']=='INSTRUMENT_s0__K0'],[r for r in rows if r['id']=='INSTRUMENT_s0__R_6_3'],'J');inst['pass']=inst['positive']>inst['negative'] and inst['p']<.01;save('INSTRUMENT.json',inst)
 ledger=load(P/'CONTROL_LEDGER.json');ledger['instrument_pass']=inst['pass'];save('CONTROL_LEDGER.json',ledger);seal_state()
 forecast=meta['seconds']*(1024*3+512*3)/(128*5+32*3)*1.5
 n,nn=(1024,512) if forecast<=3300 else (512,256)
 save('ALLOCATION.json',dict(n=n,null_n=nn,forecast_seconds=forecast,shrink=bool(n==512),limit_seconds=3600,validation_reserve_seconds=300,based_on=meta))
 if inst['pass']:
  power=power_plan(rows,n,nn);save('POWER.json',power);ledger['powered']=power['run_main']
 else:power=dict(status='NOT_APPLICABLE',reason='INSTRUMENT_WEAK');save('POWER.json',power);ledger['powered']=False
 save('CONTROL_LEDGER.json',ledger);seal_state();rebuild('pilot','PILOT_TABLES')
 clock('stage3_checkpoint');return rows,stars,inst,power
def run_main(stars):
 clock('stage4_before');a=load(P/'ALLOCATION.json');ledger=load(P/'CONTROL_LEDGER.json');assert ledger['instrument_pass'] and ledger['powered'];seal_state()
 save('PRE_MAIN_SEAL.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),files=[pin(p) for p in sorted(P.iterdir()) if p.suffix in ('.py','.cjs','.cpp') or p.name in ('PROTOCOL.json','CONTROL_CHECKLIST.json','CONTROL_LEDGER.json','CONTROL_STATE_SEAL.json','SELECTION.json','POWER.json','ALLOCATION.json')]))
 rows,meta=run('main',stage_jobs('main',a['n'],stars,747300000,a['null_n']),3100)
 z=report(rows,'MAIN_TABLES',load(G/'main/expected.json'));slow_audit('main',balanced(747300000,a['n'])[:16]);rebuild('main','MAIN_TABLES',True,True)
 clock('stage4_checkpoint');return z
def robustness(stars):
 clock('stage5_before');variants=['DIRECT']+['DROP_'+h['id'] for h in load(P/'ROBUSTNESS_PLAN.json')['drop_passages']];jobs=[]
 for variant in variants:
  for i,t in enumerate(balanced(747400000,256)):
   for s in dict.fromkeys(stars[m] for m in ('K0','IRREG_R6_3')):
    jobs.append(dict(trial=t,stage='robustness',s=s,placement='PROPORTIONAL',variant=variant,kind='GIBBS',machines=[m for m in ('K0','IRREG_R6_3') if stars[m]==s],null=False,cell_prefix=variant+'__'))
 rows,meta=run('robustness',jobs,1100);z=descriptive(rows,'ROBUSTNESS_TABLES');rebuild('robustness','ROBUSTNESS_TABLES')
 save('ROBUSTNESS_MAPS.json',{v:shape(variant_edges(v)) for v in variants});clock('stage5_checkpoint');return z
if __name__=='__main__':
 selection=load(P/'SELECTION.json');stars={m:selection[m]['s_star'] for m in MAIN}
 if stars['K0'] is None:
  ledger=load(P/'CONTROL_LEDGER.json');ledger['construction_limited']=True;ledger['instrument_pass']=False;ledger['powered']=False;ledger['instrument_status']='NOT_APPLICABLE after construction stop';ledger['power_status']='NOT_APPLICABLE; only exact caps and adapter controls';save('CONTROL_LEDGER.json',ledger);seal_state()
  save('STAGE_STATUS.json',dict(label='CONSTRUCTION_LIMITED',pilot='NOT_APPLICABLE by frozen K0 screen stop',instrument='NOT_APPLICABLE; no128fresh-block instrument claim',power='NOT_APPLICABLE; exact caps and real-finalizer adapter rehearsals completed',main='NOT_APPLICABLE by frozen stop',robustness='NOT_APPLICABLE because required K0/IRREG s* undefined; no substitute dial authorized',shortfall=dict(best_median_S2=max(x['S2'] for x in selection['K0']['curve']),below45=45-max(x['S2'] for x in selection['K0']['curve']),below66=66-max(x['S2'] for x in selection['K0']['curve'])),selection=selection))
  for stage in ('stage3','stage4','stage5'):
   clock(stage+'_before_not_applicable');clock(stage+'_checkpoint_not_applicable')
 elif any(s is None for s in stars.values()):
  # A Context arm that never crosses45 has no requested s*. The task does not
  # authorize inventing a substitute dial or dropping a required main machine.
  ledger=load(P/'CONTROL_LEDGER.json');ledger['complete']=False;save('CONTROL_LEDGER.json',ledger);seal_state()
  save('STAGE_STATUS.json',dict(label='INCOMPLETE',blocker='Frozen s* undefined for required Context machine; no authorized fallback',selection=selection))
 else:
  rows,stars,inst,power=run_pilot()
  if inst['pass'] and power['run_main']:z=run_main(stars);label=z['label']
  else:label='INSTRUMENT_WEAK' if not inst['pass'] else 'UNPOWERED'
  robust=robustness(stars)
  save('STAGE_STATUS.json',dict(label=label,pilot='DONE',main='DONE' if inst['pass'] and power['run_main'] else 'NOT_APPLICABLE by frozen gate',robustness='DONE'))
