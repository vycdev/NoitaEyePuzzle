from study750 import *
from analysis750 import *
from power750 import plan as power_plan,exact_caps

def selected_jobs(stage,n,null_n,base,include_R0=True,machines=MAIN):
 sel=load(P/'SELECTION.json')['machines'];jobs=[];groups=collections.defaultdict(list)
 for m in machines:groups[sel[m]['run_w']].append(m)
 for w,ms in groups.items():jobs+=specs(stage,n,ms,w,base=base,null_n=null_n)
 if include_R0:jobs+=specs(stage,n,machines,'R0',base=base,null_n=null_n,prefix='R0__')
 return jobs

def pilot():
 clock('stage3_before');sel=load(P/'SELECTION.json');assert not sel['construction_limited'];t0=time.monotonic()
 rows,meta=run('pilot',selected_jobs('pilot',128,32,750200000),1000)
 inst=delta([r for r in rows if r['id']=='R0__K0'],[r for r in rows if r['id']=='R0__R_6_3'],'J');instrument=inst['p']<.01 and inst['positive']>inst['negative']
 save('INSTRUMENT.json',dict(label='INSTRUMENT_OK' if instrument else 'INSTRUMENT_WEAK',paired_J_K0_minus_R63_R0=inst))
 ledger=load(P/'CONTROL_LEDGER.json');ledger['instrument_pass']=instrument;save('CONTROL_LEDGER.json',ledger);seal_state()
 selected=[r for r in rows if r['id'] in [m+s for m in MAIN for s in ('','_NULL')]];power=power_plan(selected);save('PILOT_POWER.json',power)
 ledger=load(P/'CONTROL_LEDGER.json');ledger['powered']=any(power['reachable'].values());save('CONTROL_LEDGER.json',ledger);seal_state()
 save('table_ledger.json',load(P/'CONTROL_LEDGER.json'),G/'pilot')
 z=write_tables(rows,'PILOT_TABLES',ledger_path=G/'pilot/table_ledger.json',expected=load(G/'pilot/expected.json'))
 save('PILOT_CHECKPOINT.json',dict(**meta,total_seconds_including_power=time.monotonic()-t0));clock('stage3_checkpoint')
 print(json.dumps(dict(instrument=inst,reachable=power['reachable'])))

def main_stage():
 clock('stage4_before');t0=time.monotonic();pilotmeta=load(P/'PILOT_CHECKPOINT.json')
 # Freeze shrink before first main block, using measured whole-pipeline work incl physical verification.
 forecast=pilotmeta['seconds']*8*1.35+480;shrink=forecast>3000;n,nulln=(512,256) if shrink else (1024,512)
 save('MAIN_ALLOCATION.json',dict(n=n,null_n=nulln,shrink=shrink,forecast_seconds=forecast,formula='pilot run.seconds *8 *1.35 +480; shrink if>3000',frozen_before_first_main=True))
 rows,meta=run('main',selected_jobs('main',n,nulln,750300000),2400 if n==1024 else 2200)
 save('table_ledger.json',load(P/'CONTROL_LEDGER.json'),G/'main')
 z=write_tables(rows,'MAIN_TABLES',ledger_path=G/'main/table_ledger.json',expected=load(G/'main/expected.json'));save('RESULT_STATE.json',dict(label=z['label'],retention_label=load(P/'RETENTION.json')['label'],selection=load(P/'SELECTION.json'),main_allocation=load(P/'MAIN_ALLOCATION.json'),no_readable_unknown_text=True))
 remain=3000-(time.monotonic()-t0)
 if remain>=900:
  frame,frmeta=run('frame_report',selected_jobs('frame_report',256,64,750400000,False,['FRAME_PRODUCT_c32']),min(750,remain-120));save('table_ledger.json',load(P/'CONTROL_LEDGER.json'),G/'frame_report');write_tables(frame,'FRAME_REPORT_TABLES',ledger_path=G/'frame_report/table_ledger.json',expected=load(G/'frame_report/expected.json'));save('FRAME_STATUS.json',dict(status='COMPLETE',report_only=True,label_influence=False,checkpoint=frmeta))
 else:save('FRAME_STATUS.json',dict(status='NOT_APPLICABLE',reason='less than15minutes left in50minute main stage',remaining_seconds=remain))
 save('STAGE_STATUS.json',dict(stage0='COMPLETE',stage1='COMPLETE',stage2='COMPLETE',stage3='COMPLETE',stage4='COMPLETE'));clock('stage4_checkpoint');print(z['label'])
if __name__=='__main__':
 import sys
 if sys.argv[1]=='pilot':pilot()
 elif sys.argv[1]=='main':main_stage()
