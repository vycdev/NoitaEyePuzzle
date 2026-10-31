import sys,pathlib;sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from run757 import *

def checkpoint_state(**kw):
 seal(**kw);return state()

def main():
 clock('stage4_before');t0=time.time();source=load(P/'SOURCE_AUDIT.json');laws=source['legal_settings'];cells=[a+'__'+m for a in laws for m in ('K0','IRREG_R6_3')]
 assert all(e['status']=='DONE' and (P/e['receipt']).exists() for e in load(P/'CONTROL_CHECKLIST.json')['items'].values());assert load(P/'STAGE3_CHECKPOINT.json')['status']=='PASS'
 pins={str(p.relative_to(P)):sha(p) for p in P.iterdir() if p.suffix in ('.py','.cjs') or p.name in ('SETTINGS.json','PROTOCOL.json','CONTROL_CHECKLIST.json')};save('PRE_FRONTIER_SEAL.json',dict(utc=clock('before_first_stage4_block')['utc'],pins=pins,control_ledger=sha(P/'CONTROL_LEDGER.json'),source_laws_frozen=True));save('FIRST_STAGE4_BLOCK.json',dict(namespace=757040000,utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),control_ledger_sha256=sha(P/'CONTROL_LEDGER.json')))
 rows,meta=run('frontier',64,cells,757040000,cap=1400);cells=[a for a in cells if a.split('__')[0] not in meta['illegal_source_settings']];fr=frontier(rows,cells);save('FRONTIER.json',fr);(P/'FRONTIER.md').write_text(renderer(fr));audit('frontier');save('STAGE4_CHECKPOINT.json',dict(status='PASS',seconds=time.time()-t0,cap=1500,selected=fr['selected'],curve_label=fr['curve_label']));clock('stage4_checkpoint')
 if not fr['selected']:
  checkpoint_state(complete=True,no_eligible=True);save('FINAL_STATE.json',dict(verdict='NO_ELIGIBLE_ARM' if state()['instrument_pass'] else 'INSTRUMENT_WEAK',curve_label=fr['curve_label'],pilot='NOT_APPLICABLE',main='NOT_APPLICABLE',reason='Frozen frontier has no eligible cell'));return
 selected=fr['selected'];clock('stage5_before');t0=time.time();pilot,pm=run('pilot',256,selected,757050000,64,('K0','IRREG_R6_3','R_6_1'),cap=900);selected=[a for a in selected if a.split('__')[0] not in pm['illegal_source_settings']];by={a:[r for r in pilot if r['id']==a] for a in selected};enabled=state()['kill_enabled'];ks={a:kills(by[a],[r for r in pilot if r['id']=='BASELINE__'+a.split('__')[1]],enabled) for a in selected};survivors=[a for a in selected if not ks[a]['fires']];save('PILOT_KILLS.json',dict(cells=ks,survivors=survivors,all_killed=not survivors));audit('pilot')
 # Interim pilot tables use actual sealed production state; pilot is never pooled into main.
 save('PILOT_TABLES.json',finalizer(pilot,selected));(P/'PILOT_TABLES.md').write_text(renderer(load(P/'PILOT_TABLES.json')))
 if not survivors:
  checkpoint_state(complete=True,killed=bool(selected),no_eligible=not selected);z=finalizer(pilot,selected);save('FINAL_TABLES.json',z);(P/'FINAL_TABLES.md').write_text(renderer(z));save('FINAL_STATE.json',dict(verdict=('KILLED' if selected else 'NO_ELIGIBLE_ARM') if state()['instrument_pass'] else 'INSTRUMENT_WEAK',curve_label=fr['curve_label'],selected=selected,main='NOT_APPLICABLE',reason='Every chosen cell fires an enabled frozen pilot kill'));save('STAGE5_CHECKPOINT.json',dict(status='PASS',seconds=time.time()-t0,killed=True));clock('stage5_checkpoint');return
 # Time-only shrink, frozen order. Forecast separates worker and Python validation/scoring.
 pilot_n=pm['n'];time_per=pm['seconds']/pilot_n;choices=[(survivors,2048),(survivors[:1],2048),(survivors[:1],1024),(survivors[:1],512)];allocation=None;attempts=[]
 for chosen,n in choices:
  # Conservative pilot cost includes all three baselines and their nulls; main has only two
  # baselines and cell nulls. Two-cell same-setting sources are generated once per block.
  f=2*time_per*n;attempts.append(dict(cells=chosen,n=n,doubled_forecast=f,worker_forecast=2*pm['worker_seconds']/pilot_n*n,python_forecast=2*sum(pm['components'].values())/pilot_n*n))
  if f<=2400 and time.time()+f+1200<STOP:allocation=dict(cells=chosen,n=n,null_n=n//2,doubled_forecast=f);break
 save('ALLOCATION.json',dict(attempts=attempts,chosen=allocation,rule='two cells2048, one cell2048, one cell1024, one cell512; doubled pilot component scaling, main<=40minutes and validation headroom'))
 if allocation is None:
  checkpoint_state(complete=False);save('FINAL_STATE.json',dict(verdict='INCOMPLETE',reason='Time limit: smallest frozen main allocation fails doubled40-minute forecast or research reserve',curve_label=fr['curve_label']));return
 from power757 import compute
 pw=compute(allocation['n'],allocation['null_n']);checkpoint_state(power_lower=pw['power_lower']);save('STAGE5_CHECKPOINT.json',dict(status='PASS',seconds=time.time()-t0,cap=1800,powered=pw['powered'],main_allocation=allocation));clock('stage5_checkpoint')
 clock('stage6_before');save('MAIN_FREEZE.json',dict(allocation=allocation,trial_base=757060000,utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),prefrontier_seal_sha256=sha(P/'PRE_FRONTIER_SEAL.json'),no_pilot_pooling=True));t0=time.time();rows,mm=run('main',allocation['n'],allocation['cells'],757060000,allocation['null_n'],('K0','IRREG_R6_3'),cap=2350);allocation['cells']=[a for a in allocation['cells'] if a.split('__')[0] not in mm['illegal_source_settings']];checkpoint_state(complete=True,no_eligible=not allocation['cells']);z=finalizer(rows,allocation['cells'],stage='main');save('FINAL_TABLES.json',z);(P/'FINAL_TABLES.md').write_text(renderer(z));audit('main');save('STAGE6_CHECKPOINT.json',dict(status='PASS',seconds=time.time()-t0,cap=2400));clock('stage6_checkpoint');save('FINAL_STATE.json',dict(verdict=z['verdict'],curve_label=fr['curve_label'],selected=allocation['cells'],allocation=allocation,reason='Frozen first-match main verdict; language labels qualify but do not gate'))
if __name__=='__main__':main()
