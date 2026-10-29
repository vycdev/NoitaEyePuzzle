"""Drive production closeout through every route with edited saved scores."""
from common import *
import common,analysis,prepare,stats,run,copy

def main():
 clock('Stage2 before full production controller/receipt/finalizer rehearsal')
 original_out=common.OUT;original_gen=common.GEN;rr=(run.OUT,run.GEN,run.ROOT,run.verify,run.generate)
 seed=rows(GEN/'saved_fixture_scores.jsonl')[0];passed=[]
 good=dict(pass_capability=True,pilot_n=32,status='EDITED SAVED REHEARSAL',actual_tied_floors={},by_n={});bad={**good,'pass_capability':False}
 try:
  for label in ['CAPABILITY FAIL','NONE','CANDIDATE','SHIFT ONLY']:
   d=original_gen/('production_controller_'+label.replace(' ','_'));o=d/'results';(o/'generated').mkdir(parents=True,exist_ok=True);(d/'notes').mkdir(exist_ok=True)
   for name in ['CATALOG.json','CATALOG.sha256','LEDGER_FOLD.json','TINY.json','PRECHECK.json','REHEARSAL.json']:(o/name).write_bytes((original_out/name).read_bytes())
   common.OUT=o;common.GEN=o/'generated';run.OUT=o;run.GEN=common.GEN;run.ROOT=d;run.verify=lambda:{}
   save('CAPABILITY.json',bad if label=='CAPABILITY FAIL' else good)
   calls=[]
   def fixture(stage,arms,n):
    calls.append((stage,arms,n));ss=prepare.fake(seed,n,pass_pilot=label!='NONE')
    ss=[s for s in ss if s['id'] in arms+['TB3']]
    if stage=='main' and label=='SHIFT ONLY':
     for s in ss:
      if s['id']!='TB3':s['b']=100
    return ss
   run.generate=fixture
   z=run.close();assert z['label']==label
   assert all((o/name).exists() for name in ['CAPABILITY.json','PILOT.json','MAIN.json','DECISION.json','VALIDATION.json','GENERATED_MANIFEST.json','CHECKS.json','CASES.csv'])
   assert (d/'notes/MARATHON17_20261029.md').exists()
   assert len(calls)==(0 if label=='CAPABILITY FAIL' else 1 if label=='NONE' else 2)
   if label=='CAPABILITY FAIL':
    # Actual generator entry must reject before even creating a job list.
    try:rr[4]('pilot',ARMS,32)
    except AssertionError as e:assert 'capability' in str(e)
    else:raise AssertionError('fresh-generation guard missing')
    assert not (run.GEN/'pilot_jobs.json').exists()
   passed.append(dict(label=label,production_controller=True,all_receipts=True,production_finalizer=True,generation_replaced_by_edited_saved_fixture=True,no_fresh_draw=True))
 finally:common.OUT=original_out;common.GEN=original_gen;run.OUT,run.GEN,run.ROOT,run.verify,run.generate=rr
 z=read('REHEARSAL.json');z['full_production_controller']=passed;z['actual_fresh_generation_guard_rejects_after_capability_fail']=True;save('REHEARSAL.json',z)
 clock('Stage2 full controller every finalizer/receipt branch checkpoint PASS')
if __name__=='__main__':main()
