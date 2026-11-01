print('788_POSTMAIN_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
import importlib,tables788
importlib.reload(tables788)
from tables788 import *
def run():
 checkpoint('main_reduce_before')
 assert read(D/'POWER_LOGIC_REPAIR.json')['all_gates_identical']
 for slot in [0,1]:
  while not(D/f'MAIN_COUNTS_PART{slot}.json').exists():
   p=G/'jobs'/f'021_main_{slot}.done.json'
   if p.exists():assert read(p)['ok'],read(p)
   assert elapsed()<12600;heartbeat();time.sleep(1)
 z=build('main');rs=readrows('main');times=[read(D/f'MAIN_COUNTS_PART{s}.json')for s in [0,1]];drops=sum(len(t['drops'])for t in times);attempted=sum(t['attempted']for t in times);st=state();st.update(complete=all(n>=3072 for a,n in expected('main').items()if a in PRIMARY),source_failure_fraction=drops/attempted,no_value_fraction=0);seal(st)
 lab=finalizer(rs,expected('main'),'main',read(D/'PLAN_EXPECTATIONS.json'));lang={l:decisions(primitive([r for r in rs if r['language']==l]),st)for l in ['en','fi']};chosen=z['primitives']['K']if any(st['built'][a]for a in ['K0A_F1L','K0A_FSL'])else None
 write(D/'FINAL_LABEL.json',dict(pooled=lab,language=lang,primitives=z['primitives'],chosen_K=chosen,K_status='NOT_BUILT on both texts'if chosen is None else'CMm5 count, F1L tie',score_changes='Lead review only; no ranking update applied here.'))
 out={}
 for a,pred in read(D/'PROJECTIONS_FROZEN.json')['predictions'].items():
  if a+'/all'not in z['groups']:out[a]=dict(predicted=pred,status='NOT_BUILT',observed=None);continue
  g=z['groups'][a+'/all'];observed=dict(S2=g['scalar']['S2']['median'],bins=[s['median']for s in g['raw_bins']],Omega=g['scalar']['Omega']['mean'],gap_means=g['GAPCHI']['mean_gap_counts'],b=g['scalar']['b']['median'],CMm5=g['events']['CMm5']['rate'],LATE5=g['events']['LATE5']['rate']);out[a]=dict(predicted=pred,observed=observed,absolute_errors={k:abs(observed[k]-pred[k])for k in ['S2','Omega','b','CMm5','LATE5']},gap_RMSE=float(np.sqrt(np.mean((np.array(observed['gap_means'])-np.array(pred['gap_means']))**2))))
 write(D/'PROJECTION_SCORE.json',out)
 # Full descriptive adapter arrived after pilot, but reads exactly the already
 # authenticated primitives. This is the explicit permitted bookkeeping proof.
 pilot=readrows('pilot');pz=build('pilot');before=primitive(pilot);assert pz['primitives']==before;assert json.loads(renderer(before,decisions(before,st)))['primitives']==before
 write(D/'TABLE_ADAPTER_BOOKKEEPING.json',dict(event='BOOKKEEPING_SLIP',late_control='complete descriptive summary/export adapter',rows=len(pilot)+len(rs),pilot_row_hash=digest(pilot),main_row_hash=digest(rs),primitive_hashes=dict(pilot=digest(before),main=digest(z['primitives'])),measurements_changed=0,all_existing_verdict_primitives_identical=True,qualification='Integrated source/key/encoder/detector/reducer/row/finalizer/renderer/validation rehearsal completed before pilot; full descriptive export is later and cannot change a label.'))
 checkpoint('stage4_main_complete',labels=lab,dropped_trials=drops)
 if not(D/'MAIN_VALIDATION_PART0.json').exists():queue('024_validate_main',0,'validate788.py',[0,'main'])
 queue('025_report_controller',0,'report_controller788.py',[])
if __name__=='__main__':run()
