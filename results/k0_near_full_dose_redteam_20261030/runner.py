import os
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE'):os.environ[k]='1'
import census as c,audit,consumer,endpoints,json,time,pathlib,sys,datetime,shutil,subprocess,hashlib
P=c.P; G=P/'generated'; HIST=P.parent/'k0_near_full_inheritance_dose_20261030'; START=1793358865
# UTC start 2026-10-30T11:14:25Z, this Mac does not sleep.
def ck(stage,**data):
 now=time.time();left=10800-(now-START);x=dict(stage=stage,utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),elapsed_seconds=now-START,remaining_seconds=left,**data)
 with (P/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(x)+'\n')
 if left<1200:raise TimeoutError('delivery reserve')
def save(name,x): (P/name).write_text(json.dumps(x,indent=2,sort_keys=True,allow_nan=False)+'\n')
def packets():return [json.loads(s) for s in (c.SRC/'main/packets.jsonl').open()]
def setup():
 ck('before_setup');t=time.monotonic();manifest=json.loads((HIST/'GENERATED_MANIFEST.json').read_text())['files'];dest=G/'factory'
 for name in manifest:
  if name.startswith('generated/factory/'):
   relative=pathlib.Path(name).relative_to('generated/factory');src=c.SRC/'factory'/relative;dst=dest/relative;dst.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(src,dst)
 shutil.copyfile(HIST/'generate.cjs',P/'generated'/'generate.cjs');ck('setup_done',seconds=time.monotonic()-t)
def generate(name,ids):
 d=G/name;d.mkdir();(d/'jobs.json').write_text(json.dumps(ids));env=os.environ.copy();env.update(NOITA_DATA_ROOT=str(G/'factory'),EDIT_NAMESPACE='271000000',TMPDIR=str(G),XDG_CACHE_HOME=str(G))
 subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(P/'factory_generate.cjs'),str(d/'jobs.json'),str(d/'packets.jsonl')],env=env,check=True,timeout=1200)
 return [json.loads(s) for s in (d/'packets.jsonl').open()]
def process(bs,slow):
 rows=[];coinc=[];t0=time.monotonic();disctime=0;rawtime=0
 for b in bs:
  coinc.append(c.source_check(b));assert endpoints.audit(b)==1027
  for packet in b['carriers']:
   c.physical(packet);t=time.monotonic();r=c.row(b,packet);h,o,v=audit.recount(packet['S'],packet['pt']);rawtime+=time.monotonic()-t;assert (h,o,v)==(r['lag_counts'],r['opportunities'],r['coverage'])
   if b['trial'] in slow:
    t=time.monotonic();assert audit.discover(packet['S'])==sorted(map(audit.canonical,packet['H']));disctime+=time.monotonic()-t
   rows.append(r)
 return rows,{'seconds':time.monotonic()-t0,'measurement_and_recount_seconds':rawtime,'slow_discovery_seconds':disctime,'coincidences':coinc,'blocks':len(bs),'packets':len(rows)}
def compare(rows):
 ref={(r['trial'],r['dose']):r for r in json.loads((HIST/'ROWS.json').read_text())};diff=[]
 for r in rows:
  old=ref[r['trial'],r['dose']]
  for k in r:
   if r[k]!=old[k]:diff.append([r['trial'],r['dose'],k,r[k],old[k]])
 return diff
def pilot():
 ck('before_pilot');allb=packets();bs=allb[:8];ids=[b['trial'] for b in bs];assert sum(b['language']=='en' for b in bs)==4
 start=time.monotonic();rows,stats=process(bs,set(ids));diff=compare(rows);assert not diff
 t=time.monotonic();regen=generate('pilot_regen',ids[:2]);regent=time.monotonic()-t;assert regen==bs[:2]
 t=time.monotonic();tab=consumer.build(rows,required=8);md=consumer.markdown(tab);report=time.monotonic()-t;assert tab['verdict']=='COMPLETE_DESCRIPTIVE' and md
 # Conservative separate allowances: own all-packet measurement, 16-block slow audit, 8-block regeneration and full consumer.
 measure=stats['measurement_and_recount_seconds']/32*256;slow=stats['slow_discovery_seconds']/32*64;other=max(0,stats['seconds']-stats['measurement_and_recount_seconds']-stats['slow_discovery_seconds'])/8*64;regeneration=regent*4;report_allow=max(report*4,2.0);setup=0;delivery=1200;projected=setup+measure+slow+other+regeneration+report_allow;forecast=2*projected+delivery;remaining_target=5400-(time.time()-START);remaining_cap=10800-(time.time()-START);passed=forecast<=remaining_target and forecast<=remaining_cap
 data={'status':'PASS' if passed else 'UNPOWERED_RUNTIME','trials':ids,'statistics':stats,'regeneration_two_seconds':regent,'report_seconds':report,'forecast_seconds':{'fixed_setup_remaining':setup,'all_packet_measurement_and_recount':measure,'slow_discovery':slow,'source_and_physical':other,'eight_block_regeneration':regeneration,'report_and_rebuild':report_allow,'subtotal':projected,'twice_subtotal_plus_delivery':forecast,'delivery_reserve':delivery},'remaining_target_seconds':remaining_target,'remaining_cap_seconds':remaining_cap,'historical_row_discrepancies':diff,'elapsed_seconds':time.monotonic()-start};save('PILOT.json',data);ck('pilot_complete',status=data['status'],forecast=forecast)
def main():
 ck('before_main');assert json.loads((P/'CONTROLS.json').read_text())['status']=='PASS' and json.loads((P/'PILOT.json').read_text())['status']=='PASS'
 bs=packets();assert len(bs)==64 and len({b['trial'] for b in bs})==64;ids=[b['trial'] for b in bs[:16]];assert len(set(x%9 for x in ids))==9 and sum(x['language']=='en' for x in bs[:16])==8
 rows,stats=process(bs,set(ids));diff=compare(rows);save('ROWS.json',rows);t=time.monotonic();tab=consumer.build(rows);save('TABLES.json',tab);(P/'REPORT.md').write_text(consumer.markdown(tab));ref=json.loads((HIST/'TABLES.json').read_text());common={k:v for k,v in tab.items() if k!='books'};table_equal=common==ref
 save('MAIN_AUDIT.json',{'statistics':stats,'slow_distinct_trials':ids,'slow_packets':64,'row_discrepancies':diff,'scientific_tables_equal':table_equal,'report_seconds':time.monotonic()-t});ck('main_complete',rows=len(rows),diff=len(diff),tables_equal=table_equal)
 if diff or not table_equal:raise AssertionError('scientific discrepancy')
def regen():
 ck('before_regeneration');bs=packets();ids=[b['trial'] for b in bs[:8]];t=time.monotonic();fresh=generate('main_regen',ids);assert fresh==bs[:8];rows,stats=process(fresh,set());ref={(r['trial'],r['dose']):r for r in json.loads((P/'ROWS.json').read_text())};assert all(r==ref[r['trial'],r['dose']] for r in rows)
 save('REGENERATION.json',{'status':'PASS','ids':ids,'blocks':8,'packets':32,'full_packet_including_attempts_rejections_masks_sources_keys_ciphertexts_maps_equal':True,'rows_equal':True,'statistics':stats,'elapsed_seconds':time.monotonic()-t});ck('regeneration_complete')
if __name__=='__main__':globals()[sys.argv[1]]()
