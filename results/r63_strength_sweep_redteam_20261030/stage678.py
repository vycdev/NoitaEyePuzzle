import json,pathlib,subprocess,os,time,sys,datetime
from runner678 import D,START,CAP,RESERVE,process,write_status
from consumer678 import consume
from discovery678 import discover
G=D/'generated'; ROOT=D.parents[1];freeze=json.loads((D/'STAGE_FREEZE.json').read_text());stage=sys.argv[1]
assert stage in ('pilot','main')
def clock(name):
 now=time.time();z={'stage':name,'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'elapsed_utc_seconds':now-START,'remaining_seconds':START+CAP-now}
 with (D/'CLOCK678.jsonl').open('a') as f:f.write(json.dumps(z)+'\n')
 if now>=START+CAP-RESERVE:raise TimeoutError(name)
 return now

def node(script,*args):
 env=os.environ.copy();env.update(OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1',UV_THREADPOOL_SIZE='1',TMPDIR=str(G.resolve()),XDG_CACHE_HOME=str(G.resolve()),EDIT_NAMESPACE='651000000',NOITA_DATA_ROOT=str((G/'closure/generated/public').resolve()))
 subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(script),*map(str,args)],cwd=ROOT,env=env,check=True,timeout=max(1,START+CAP-RESERVE-time.time()))
clock(stage+'_start');begin=time.monotonic();p=G/stage;packets=[json.loads(x) for x in (p/'packets.jsonl').open()];old=[json.loads(x) for x in (p/'rows.jsonl').open()];assert len(packets)==(112 if stage=='pilot' else 448)
if stage=='main':
 gate=json.loads((D/'PILOT_GATE.json').read_text());assert gate['release_main']
setup=time.monotonic()-begin;t=time.monotonic();rows,audit=process(packets,old,START+CAP-RESERVE);scan=time.monotonic()-t
if audit['differences']:
 (D/(stage.upper()+'_DISCREPANCIES.json')).write_text(json.dumps(audit,indent=2)+'\n');write_status(G/(stage+'_own'),'DISCREPANCY');raise RuntimeError('row discrepancies')
# Separately timed literal slow-discovery samples.
t=time.monotonic();selected=set(freeze[stage+'_discovery_trials']);discovered=0
for x in packets:
 if x['trial'] in selected:
  clock(stage+'_discovery_packet')
  if discover(x['S'])!=x['H']:raise ValueError('independent discovery mismatch')
  discovered+=1
discovery=time.monotonic()-t;assert discovered==7*len(selected)
# Source baseline is obtained from the shared authenticated source generator; edits and coordinates replay independently here.
t=time.monotonic();basepath=G/(stage+'_base.json');ids=sorted(set(x['trial'] for x in packets));ids_path=G/(stage+'_base_ids.json');ids_path.write_text(json.dumps(ids));node(D/'source_base678.cjs',ids_path,basepath);bases={x['trial']:x for x in json.loads(basepath.read_text())};edit_count=0
for p0 in [next(x for x in packets if x['trial']==t) for t in ids]:
 b=bases[p0['trial']];body=[x[:] for x in b['base']];book=b['book']
 for e in p0['source_audit']['edits']:
  tokens=[book['alphabet'].index(c) for c in book['text'][e['start']:e['start']+e['L']]]
  assert tokens==e['tokens'] and e['at']==e['fork']+1 and e['L']==3
  for i in e['members']:body[i][e['at']:e['at']+e['L']]=tokens
  edit_count+=1
 assert body==p0['pt']
source_time=time.monotonic()-t
# Real generator replay in empty owned destination, all serialized fields compared.
t=time.monotonic();ids=set(freeze[stage+'_regeneration_trials']);jobs=[q for q in json.loads((G/stage/'jobs.json').read_text()) if q['trial'] in ids];dest=G/(stage+'_regenerated');dest.mkdir(exist_ok=False);j=dest/'jobs.json';j.write_text(json.dumps(jobs));output=dest/'packets.jsonl';node(G/'closure/produce651.cjs',j,output,int(START+CAP-RESERVE));regenerated=[json.loads(x) for x in output.open()];expected=[x for x in packets if x['trial'] in ids];assert regenerated==expected and len(regenerated)==7*len(ids);regen=time.monotonic()-t
# Recount regenerated rows as well as packet equality.
rebuilt,ra=process(regenerated,[x for x in old if x['trial'] in ids],START+CAP-RESERVE);assert not ra['differences']
t=time.monotonic();output_dir=G/(stage+'_own');obj=write_status(output_dir,'DESCRIPTIVE',rows,len(packets)//7);reference=json.loads((ROOT/'results/r63_fine_strength_sweep_20261030'/(stage.upper()+'_SUMMARY.json')).read_text());assert obj['summary']==reference
assert (output_dir/'table.md').read_text()==(ROOT/'results/r63_fine_strength_sweep_20261030'/(stage.upper()+'_TABLE.md')).read_text();report_time=time.monotonic()-t
(output_dir/'rows.jsonl').write_text(''.join(json.dumps(x,sort_keys=True,allow_nan=False)+'\n' for x in rows));elapsed=time.monotonic()-begin
receipt={'status':'PASS','stage':stage,'seconds':elapsed,'setup_seconds':setup,'packet_scan_seconds':scan,'slow_discovery_seconds':discovery,'source_seconds':source_time,'regeneration_seconds':regen,'report_seconds':report_time,'audit':audit,'discovery_packets':discovered,'regenerated_blocks':len(ids),'regenerated_packets':len(regenerated),'source_edit_coordinates':edit_count,'own_summary_and_markdown_equal_651':True};(D/(stage.upper()+'_678.json')).write_text(json.dumps(receipt,indent=2)+'\n');clock(stage+'_complete');print(json.dumps(receipt,indent=2),flush=True)
if stage=='pilot':
 # Fixed overhead remains fixed; each independently measured variable component scales separately.
 estimate=setup+scan*4+discovery*8+source_time*4+regen*4+report_time*2+120
 remaining=START+CAP-time.time();gate={'pilot':receipt,'forecast_seconds':estimate,'forecast_components':'setup fixed; scan x4, discovery x8, source x4, regeneration x4, reporting x2; 120s extra independent reconstruction','delivery_reserve_seconds':RESERVE,'twice_forecast_plus_reserve':2*estimate+RESERVE,'remaining_seconds':remaining,'target_90_minutes':estimate<=5400,'release_main':2*estimate+RESERVE<=remaining and estimate<=5400};(D/'PILOT_GATE.json').write_text(json.dumps(gate,indent=2)+'\n');print(json.dumps(gate,indent=2),flush=True)
