import os
for x in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE'):os.environ[x]='1'
import collections,datetime as dt,hashlib,json,pathlib,subprocess,sys,time
import runner663 as R
from audit663 import recount
P=pathlib.Path(__file__).resolve().parent;G=P/'generated';START=R.START

def clock(stage):
 t=dt.datetime.now(dt.timezone.utc);q={'stage':stage,'utc':t.isoformat(),'charged_awake_seconds':(t-START).total_seconds(),'remaining_seconds':R.DEADLINE-t.timestamp()};print(json.dumps(q),flush=True)
 with open(P/'CLOCK.jsonl','a') as f:f.write(json.dumps(q)+'\n')
 R.gate('PASS');return q

def save(p,x):pathlib.Path(p).write_text(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n')
def sha(p):
 b=pathlib.Path(p).read_bytes();return {'path':str(pathlib.Path(p).relative_to(P)),'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def write_rows(p,rows):
 with open(p,'x') as f:
  for r in rows:f.write(json.dumps(r,sort_keys=True,allow_nan=False)+'\n')
def frozen():
 f=json.loads((P/'FREEZE_663.json').read_text())
 for x in f['implementation']:assert sha(P/x['path'])==x,x['path']
 return f

def freeze():
 clock('freeze_before');assert json.loads((P/'PREP_CONTROLS.json').read_text())['status']=='PASS';q=json.loads((P/'DRAFT_COHORT.json').read_text());names=['physical.cjs','produce663.cjs','measure663.py','audit663.py','detect663.cjs','runner663.py','study663.py','consume663.py','controls663.py','tiny_controls.cjs'];f={'status':'FROZEN','utc':dt.datetime.now(dt.timezone.utc).isoformat(),'pilot_ids':q['pilot'],'main_ids':q['main'],'arms':['R_6_3','K0'],'source_namespace':663000000,'key_factory_rail_order_domain':644000000,'legal_action':'unchanged authenticated step644 key factory','source':'unchanged TB3, nine pinned books, paired across arms','reference_identifiers':q['reference_identifiers'],'reference_provenance':q['reference_provenance'],'thresholds':{'passages':18,'extras':13,'closures':69,'noncommuting':119,'triangle_support':25,'conflicts':0,'closure_unknown':False,'doubles':0,'S2':[45,95],'early':[6,144],'second_min':[8,144],'offset_report_only':4},'opportunity':'integer cross products against actual opportunities; undefined fails','discovery':'canonical shared producer plus independently written exhaustive audit','bootstrap':'2000 paired whole blocks within language and book, fixed seed 663380000; percentile descriptive intervals','pilot':'16 distinct blocks; both arms physical, both counter routes, all slow discovery, eight seed regeneration and empty report reconstruction','main':'128 distinct blocks; exact physical and independent counter agreement required; 16 distinct blocks, eight per language covering all books for slow discovery; eight balanced seed replays','gate':'controls PASS then runtime forecast 2*(pilot full pipeline cost per block*128) plus 1200-second reserve under both 5400 seconds and remaining cap; no selection based on pilot outcomes','verdict':'ENCODER_MEASUREMENT_REPLICATES iff all physical and measured fields agree and all required validation passes','scope':'synthetic only; no nulls, new books, parameter selection, recovery, weights, exclusion or Eye data','implementation':[sha(P/n) for n in names]};save(P/'FREEZE_663.json',f);clock('freeze_checkpoint')

def choose(ids,by,perlang,cover):
 chosen=[]
 for lang in ('en','fi'):
  eligible=[t for t in ids if by[t,'R_6_3']['language']==lang];selected=[];books=set()
  if cover:
   for t in eligible:
    b=str(by[t,'R_6_3']['book']['id'])
    if b not in books:selected.append(t);books.add(b)
  for t in eligible:
   if len(selected)>=perlang:break
   if t not in selected:selected.append(t)
  assert len(selected)==perlang;chosen.extend(selected)
 return chosen

def check_packets(packets,ids):
 assert len(packets)==2*len(ids);by={(p['trial'],p['id']):p for p in packets};assert len(by)==len(packets)
 assert set(by)=={(t,a) for t in ids for a in R.ARMS}
 return by

def independent_detect(packets,directory):
 src=directory/'discovery_input.jsonl';dest=directory/'discovery_output.jsonl';write_rows(src,packets)
 subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(P/'detect663.cjs'),str(src),str(dest)],check=True,timeout=max(1,R.DEADLINE-R.RESERVE-time.time()),env={**os.environ,'UV_THREADPOOL_SIZE':'1','TMPDIR':str(G/'tmp')})
 found=R.rows(dest);assert len(found)==len(packets)
 return [{'trial':p['trial'],'id':p['id'],'match':p['H']==h['H']} for p,h in zip(packets,found)]

def seed_replay(ids,by,folder):
 path=folder/'seed_packets.jsonl';R.generate(ids,path);again=R.rows(path);actual=check_packets(again,ids)
 bad=[{'trial':t,'arm':a} for t in ids for a in R.ARMS if actual[t,a]!=by[t,a] or R.score(actual[t,a])!=R.score(by[t,a])]
 return {'trials':ids,'packets':len(again),'discrepancies':bad}

def cohort(stage):
 clock(stage+'_before');f=frozen();ids=f[stage+'_ids'];folder=G/stage;folder.mkdir(exist_ok=False);t=time.monotonic();path=folder/'packets.jsonl';R.generate(ids,path);gen=time.monotonic()-t;clock(stage+'_generated');packets=R.rows(path);by=check_packets(packets,ids)
 t=time.monotonic();ss=[R.score(p) for p in packets];scoresec=time.monotonic()-t;write_rows(folder/'scores.jsonl',ss)
 t=time.monotonic();discrepancies=[]
 for p,r in zip(packets,ss):
  second=recount(p)
  for k,v in second.items():
   if r[k]!=v:discrepancies.append({'trial':p['trial'],'arm':p['id'],'field':k,'own':r[k],'recount':v})
  discrepancies.extend({'trial':p['trial'],'arm':p['id'],'field':x} for x in p['discrepancies'])
 auditsec=time.monotonic()-t
 t=time.monotonic();summary=R.write_report(ss,len(ids),folder);reportsec=time.monotonic()-t;clock(stage+'_scored')
 result={'blocks':len(ids),'packets':len(packets),'discrepancies':discrepancies,'seconds':{'generation_plus_both_physical_and_canonical':gen,'independent_measurement':scoresec,'alternate_full_recount':auditsec,'writer_and_bootstrap':reportsec},'J5_C5':{s:{a:[x['J5'],x['C5']] for a,x in y['arms'].items()} for s,y in summary['scopes'].items()}}
 if stage=='pilot':
  t=time.monotonic();d=independent_detect(packets,folder);result['seconds']['slow_discovery']=time.monotonic()-t;result['discovery']=d;clock('pilot_discovery')
  t=time.monotonic();selection=choose(ids,by,4,False);result['seed_replay']=seed_replay(selection,by,folder);result['seconds']['seed_regeneration']=time.monotonic()-t;clock('pilot_replay')
  t=time.monotonic();empty=folder/'empty';R.write_report(R.rows(folder/'scores.jsonl'),len(ids),empty);result['empty_rebuild_match']=json.loads((empty/'summary.json').read_text())==json.loads((folder/'summary.json').read_text()) and (empty/'table.md').read_bytes()==(folder/'table.md').read_bytes();result['seconds']['empty_reconstruction']=time.monotonic()-t
  elapsed=sum(result['seconds'].values());forecast=2*elapsed*128/16+1200;remaining=R.DEADLINE-time.time();result['forecast_seconds_with_reserve']=forecast;result['remaining_seconds']=remaining;result['runtime_pass']=forecast<=5400 and forecast<=remaining
  result['status']='DISCREPANCY' if discrepancies or not all(x['match'] for x in d) or result['seed_replay']['discrepancies'] or not result['empty_rebuild_match'] else 'PASS' if result['runtime_pass'] else 'RUNTIME_STOP'
 else:result['status']='DISCREPANCY' if discrepancies else 'SCORED'
 save(P/(stage.upper()+'_663.json'),result);clock(stage+'_checkpoint');print('RESULT',stage,result['status'],result['seconds'],flush=True)

def validate():
 clock('validation_before');f=frozen();ids=f['main_ids'];folder=G/'main';packets=R.rows(folder/'packets.jsonl');by=check_packets(packets,ids);audit=G/'validation';audit.mkdir(exist_ok=False);selected=choose(ids,by,8,True);t=time.monotonic();batch=[by[t,a] for t in selected for a in R.ARMS];d=independent_detect(batch,audit);clock('validation_discovery');replay=seed_replay(choose(ids,by,4,True),by,audit);clock('validation_seed_replay')
 p=subprocess.run([sys.executable,str(P/'consume663.py'),str(folder/'scores.jsonl'),str(folder/'summary.json'),str(folder/'table.md'),str(audit)],check=True,capture_output=True,text=True,timeout=max(1,R.DEADLINE-R.RESERVE-time.time()));consumer=json.loads(p.stdout)
 main=json.loads((P/'MAIN_663.json').read_text());v={'status':'PASS' if not main['discrepancies'] and all(x['match'] for x in d) and not replay['discrepancies'] and consumer['pass'] else 'DISCREPANCY','distinct_trial_count':len(set(selected)),'trial_ids':selected,'arm_count':len(batch),'languages':dict(collections.Counter(by[t,'R_6_3']['language'] for t in selected)),'books':sorted({str(by[t,'R_6_3']['book']['id']) for t in selected}),'discovery':d,'seed_replay':replay,'consumer':consumer,'seconds':time.monotonic()-t};save(P/'VALIDATION_663.json',v);clock('validation_checkpoint');print(json.dumps(v),flush=True)

if __name__=='__main__':
 stage=sys.argv[1]
 if stage=='freeze':freeze()
 elif stage=='pilot':cohort('pilot')
 elif stage=='main':
  assert json.loads((P/'PILOT_663.json').read_text())['status']=='PASS';cohort('main')
 elif stage=='validate':validate()
 else:raise ValueError(stage)
