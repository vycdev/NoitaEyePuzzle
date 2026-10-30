import pathlib,json,sys,shutil,time,datetime
P=pathlib.Path(__file__).resolve().parent;BASE=P.parent;sys.path.insert(0,str(BASE));import anatomy672 as a
from consumer672v2 import consume,write
G=P/'generated'
def setup():
 for name in ('reused611','public'):
  dest=G/name
  if not dest.exists():shutil.copytree(BASE/'generated'/name,dest)
 shutil.copy2(BASE/'generated/worker621.cjs',G/'worker621.cjs');shutil.copy2(BASE/'PILOT_FREEZE.json',P/'PILOT_FREEZE.json');shutil.copy2(BASE/'generated/pilot_jobs.json',G/'pilot_jobs.json')
 for name in ('tmp','cache'):(G/name).mkdir(exist_ok=True)
def bind():a.D=P;a.G=G

def pilot_stage():
 setup();bind();import pilot672 as p
 assert json.loads((P/'CONTROLS_RERUN.json').read_text())['status']=='PASS';a.stamp('repeat_pilot_start');p.run();res=json.loads((P/'PILOT.json').read_text());assert res['status']=='PASS'
 # The actual full-size consumer uses the previously disclosed saved witness inventory.
 t=time.monotonic();x=consume(BASE/'CENSUS.json',BASE/'generated/all_intervals.jsonl',BASE/'generated/traces.json',expected=(17,17));elapsed=time.monotonic()-t
 assert x['status']=='PASS' and x['cells']==json.loads((BASE/'TABLES.json').read_text()) and x['categories']==json.loads((BASE/'CATEGORIES.json').read_text()) and x['markdown'].encode()==(BASE/'WITNESSES.md').read_bytes()
 forecast=res['forecast_seconds']+2*elapsed;remaining=7200-(datetime.datetime.now(datetime.timezone.utc)-datetime.datetime.fromisoformat('2026-10-30T11:01:23+00:00')).total_seconds();status='PASS' if forecast<=5400 and forecast<=remaining else 'UNPOWERED_RUNTIME'
 v={'status':status,'actual_full_size_consumer_seconds':elapsed,'full_consumer_interval_records':1142551,'full_consumer_categories':17,'twice_pipeline_plus_reserve_seconds':forecast,'remaining_cap_seconds':remaining,'earlier_pilot_details':res,'known_witness':'previously exposed 644 qualifying set; no blind claim'};a.save(P/'PILOT_RERUN.json',v);a.stamp('repeat_pilot_end',**v);print(json.dumps(v));assert status=='PASS'
def main_stage():
 bind();import main672
 assert json.loads((P/'PILOT_RERUN.json').read_text())['status']=='PASS';a.stamp('repeat_main_start');main672.run();a.stamp('repeat_main_end')
def validation_stage():
 bind();import validate672
 a.stamp('repeat_validation_start');validate672.run();a.stamp('repeat_validation_end')
 t=time.monotonic();out=consume(P/'CENSUS.json',G/'all_intervals.jsonl',G/'traces.json',expected=(17,17));assert out['status']=='PASS';write(P/'generated/consumer_output',out)
 for k,name in [('cells','TABLES.json'),('categories','CATEGORIES.json')]:assert out[k]==json.loads((P/name).read_text())==json.loads((BASE/name).read_text())
 assert out['markdown'].encode()==(BASE/'WITNESSES.md').read_bytes()
 # Independent implementation reconstructs from all intervals and raw traces.
 import consumer672
 consumer672.run();audit=json.loads((P/'CONSUMER.json').read_text());assert audit['status']=='PASS';audit['chronology_context']='The chronology field describes the initial run. This independent consumer already existed before the final repeat pilot; the actual final consumer passed end-to-end controls before that pilot. The historical census was already exposed.';a.save(P/'CONSUMER.json',audit)
 res={'status':'PASS','raw_interval_records':json.loads((P/'CENSUS.json').read_text())['all_maximal_intervals'],'qualifying_carriers':out['carriers'],'qualifying_intervals':out['intervals'],'table_cells':len(out['cells']),'trace_categories':len(out['categories']),'previous_canonical_tables_categories_and_markdown_equal':True,'independent_consumer_rebuild':'PASS','seconds':time.monotonic()-t,'prior_exposure':True};a.save(P/'CONSUMER_RERUN.json',res);a.stamp('repeat_consumer_end',**res);print(json.dumps(res))
if __name__=='__main__':
 {'pilot':pilot_stage,'main':main_stage,'validation':validation_stage}[sys.argv[1]]()
