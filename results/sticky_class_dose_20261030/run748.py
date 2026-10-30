from common748 import *
from study748 import jobs,worker,audit,resamples
from final748 import state,write_ledger,report
from power748 import instrument,pilot_power
def setstate(**kwargs):
 z=state();z.update(kwargs);z['repairs']=load(P/'REPAIRS.json');write_ledger(z)
def codecheck():
 for q in load(P/'PRE_SCREEN_SEAL.json')['files']:
  p=pathlib.Path(q['path'])
  if p.suffix in ('.py','.cjs','.cpp') or p.name in ('THEORY.md','PROTOCOL.json','PREDICTIONS.json'):assert pin(p)==q,str(p)
def table_rebuild(rows,arms,select_mode,stage):
 import numpy as np
 d=G/(stage+'_empty_rebuild');d.mkdir(exist_ok=False)
 if select_mode:
  z=select(json.loads(canonical(rows)));save(stage.upper()+'.json',z,d);assert z==load(P/(stage.upper()+'.json'))
 else:
  z=report(json.loads(canonical(rows)),arms[1:],d,stage.upper(),allocation=load(G/stage/'jobs.json'));assert z==load(P/(stage.upper()+'.json'));assert (d/(stage.upper()+'.md')).read_bytes()==(P/(stage.upper()+'.md')).read_bytes()
 b=resamples(json.loads(canonical(rows)),arms,d);assert b==load(P/(stage.upper()+'_BOOTSTRAP.json'))
 assert np.array_equal(np.load(d/'resamples.npy'),np.load(G/(stage+'_resamples.npy')),equal_nan=True);assert np.array_equal(np.load(d/'resample_plan.npy'),np.load(G/(stage+'_resample_plan.npy')))
 return dict(status='PASS',stage=stage,every_summary_table_canonical_JSON=True,whole_block_resamples=2000,all_draws_and_plan_identical=True,empty_directory=str(d.relative_to(ROOT)))
def bootstrap(rows,arms,stage):
 resamples(rows,arms,tag=stage.upper()+'_BOOTSTRAP');(G/'resamples.npy').rename(G/(stage+'_resamples.npy'));(G/'resample_plan.npy').rename(G/(stage+'_resample_plan.npy'))
def curve(z):
 out={}
 from scipy.stats import spearmanr
 for s in SHAPES:
  v=[]
  for d in DOSES[s]:
   a=name(s,d);r=z['groups'][a+'/all'];v.append(dict(arm=a,sigma=d,realized=r['realized_dose'],level=r['total']['mean'],E8=r['E8']['median'],S2=r['S2']['median'],J=r['J']['median'],paired_J=r['paired_J']['median'],flat=flat(r)))
  out[s]=dict(table=v,spearman_dose_curve={f:float(spearmanr([r['level'] for r in v],[r[f] for r in v]).statistic) for f in ('E8','S2','J')},scope='five selected dose points, descriptive, no inferential p or weight')
 return out
def main():
 codecheck();clock('stage2_before');save('FIRST_STAGE2_BLOCK.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),control_checklist=pin(P/'CONTROL_CHECKLIST.json'),ledger=pin(P/'CONTROL_LEDGER.json'),repairs=load(P/'REPAIRS.json')))
 stage='screen_redraw';js=jobs(stage,64,ORDER,0,748500000);rows,meta=worker(stage,js,2200);z=select(rows);save('SCREEN.json',z);save('SCREEN_REDRAW.json',z);save('CURVES.json',curve(z));bootstrap(rows,ORDER,stage);save('SCREEN_VALIDATION.json',audit(stage,[q['trial'] for q in js[:16]]));save('SCREEN_REBUILD.json',table_rebuild(rows,ORDER,True,stage));clock('stage2_checkpoint')
 # The references are measured with the same rule before it selects doses.
 save('SCREEN_REFERENCE_CHECK.json',dict(references=z['references'],expected='K0 fails level; R63 fails only Omega; finite-screen departures are reported, never silently replaced by committed means'))
 selected=z['selected'];save('SELECTION.json',dict(flat_by_shape=z['flat_by_shape'],selected=selected,ranking='largest paired median J, larger C5 count, smaller sigma; minimum flat dose first',before_pilot=True));setstate(selected=selected)
 if not selected:
  report(rows,[],name='FINAL');save('RESULT_STATE.json',dict(label='NO_FLAT_DOSE',pilot='NOT_APPLICABLE',main='NOT_APPLICABLE',reason='No legal shape has a flat dose',selected=[]));return
 clock('stage3_before');ps=jobs('pilot',128,['K0','R_6_3',*selected],32,748200000);pr,pm=worker('pilot',ps,1000);ins=instrument(pr);save('INSTRUMENT.json',ins);setstate(instrument_pass=ins['pass'])
 forecast=2*pm['seconds']*(1024+512)*(1+len(selected))/((128+32)*(2+len(selected)))+200;n=1024 if forecast<=2700 else 512;forecast_small=forecast/2+100;save('ALLOCATION.json',dict(n=n,nulls=n//2,forecast1024_seconds=forecast,forecast512_seconds=forecast_small,stage_limit=2700,formula='2*pilot full generation/scoring/physical seconds scaled by actual main original+null packet allocation +200 validation/rebuild seconds',frozen_shrink=n==512))
 power=pilot_power(pr,selected,n,n//2);setstate(reachable=power['reachable']);report(pr,selected,name='PILOT',allocation=ps);bootstrap(pr,['K0','R_6_3',*selected],'pilot')
 # Pilot final table uses both references; renderer/rebuild includes both.
 d=G/'pilot_empty_rebuild';d.mkdir(exist_ok=False);q=report(json.loads(canonical(pr)),selected,d,'PILOT',allocation=ps);assert q==load(P/'PILOT.json');b=resamples(pr,['K0','R_6_3',*selected],d);assert b==load(P/'PILOT_BOOTSTRAP.json')
 import numpy as np
 assert np.array_equal(np.load(d/'resamples.npy'),np.load(G/'pilot_resamples.npy'),equal_nan=True);assert np.array_equal(np.load(d/'resample_plan.npy'),np.load(G/'pilot_resample_plan.npy'))
 save('PILOT_REBUILD.json',dict(status='PASS',all_tables=True,draws=2000,all_draws_and_plan_identical=True));clock('stage3_checkpoint')
 if not ins['pass'] or not power['reachable']:
  report(pr,selected,name='FINAL',allocation=ps);save('RESULT_STATE.json',dict(label='INSTRUMENT_WEAK' if not ins['pass'] else 'UNPOWERED',selected=selected,main='NOT_APPLICABLE',reason='frozen pilot gate'));return
 clock('stage4_before');codecheck();save('MAIN_FREEZE.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),arms=['K0',*selected],n=n,nulls=n//2,base=748300000,allocation=pin(P/'ALLOCATION.json'),instrument=pin(P/'INSTRUMENT.json'),power=pin(P/'POWER.json'),controls=pin(P/'CONTROL_LEDGER.json'),repair_counts={k:len(v) for k,v in load(P/'REPAIRS.json').items()}));ms=jobs('main',n,['K0',*selected],n//2,748300000);mr,mm=worker('main',ms,2200);setstate(complete=True);out=report(mr,selected,name='MAIN',allocation=ms);bootstrap(mr,['K0',*selected],'main');save('MAIN_VALIDATION.json',audit('main',[q['trial'] for q in ms[:16]]));save('MAIN_REBUILD.json',table_rebuild(mr,['K0',*selected],False,'main'));save('FINAL.json',out);(P/'FINAL.md').write_text((P/'MAIN.md').read_text());save('RESULT_STATE.json',dict(label=out['label'],selected=selected,n=n,nulls=n//2,main_complete=True,readable_text=False,scoreboard_change='Lead only after review',no_Eye_key_bits_removed=True));clock('stage4_checkpoint')
if __name__=='__main__':main()
