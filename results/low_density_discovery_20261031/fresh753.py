print('CONTROLLER_ENTRY_753',flush=True)
import faulthandler
faulthandler.enable();faulthandler.dump_traceback_later(45,repeat=True)
import signal
faulthandler.cancel_dump_traceback_later()
faulthandler.register(signal.SIGALRM,all_threads=True)
signal.setitimer(signal.ITIMER_REAL,45,45)
from run753 import *
from consumers753 import *
def main():
 from fallback753 import ensure
 ensure()
 start=clock('stage5_before');remaining=start['remaining_seconds']-1500;set_stage_deadline(min(1800,remaining));selected=read('METHOD_SELECTION.json')['selected'];state=read('CONTROL_STATE.json')
 save('FRESH_FREEZE.json',dict(selected=selected,tags=FRESH_ORDER,cap=240,params=[11,4,2,1],choice_before_generation=True,code_sha256={p.name:digest(p) for p in ROOT.glob('*.py')},checkpoint=clock('fresh_frozen')))
 rows=generate('FRESH',11,4,2,1,6,753500000);save('FRESH_INPUT_SEAL.json',dict(rows=rows,checkpoint=clock('fresh_inputs_sealed')))
 for r in rows:
  now=clock('fresh_case_check')
  if state['status']=='FAILED_CONTROL':r['blocker']='FAILED_CONTROL';continue
  if selected is None:r.update(status='NOT_BUILT',blocker='No method completed its exact BENCH');continue
  if now['awake_seconds']-start['awake_seconds']+243>1800 or now['remaining_seconds']<1743:r['blocker']='Stage5/global time limit cannot grant frozen240s';continue
  try:r.update(run(r['tag'],f'fresh_{r["tag"]}',240,'catalogue',selected))
  except Exception as e:state['status']='FAILED_CONTROL';state['failure']=str(e);save('CONTROL_STATE.json',state);r['blocker']='FAILED_CONTROL: '+str(e)
  r['selected_output']='class0';r['continuation']='REPORT_ONLY'
  save('FRESH_UNGRADED.json',rows)
 seal_grade(rows,'FRESH');validate_rows(rows,True)
 # Derive repair counts from the real log, never a rehearsal fixture.
 repairs=read('REPAIR_LOG.json');state['repairs']={k:sum(r.get('counted',False) and r['kind']==k for r in repairs) for k in ['no_value','logic','formatting']};state['repairs']['legal_excluded_production']=sum(r.get('legal_excluded_production',False) for r in repairs);state['sealed']=True;state['methods']=read('METHODS.json');save('CONTROL_STATE.json',state)
 save('FINAL_LABEL.json',finalize(ROOT/'FRESH_ROWS.json',ROOT/'CONTROL_STATE.json'));save('TABLES.json',dict(stage1=table(read('STAGE1_ROWS.json')),unicity=unicity(read('STAGE1_ROWS.json')),method=read('FINAL_LABEL.json')))
 (ROOT/'TABLES.md').write_text(render(read('STAGE1_ROWS.json'),rows,state));save('STAGE5.json',dict(checkpoint=clock('stage5_checkpoint')))
if __name__=='__main__':main()
