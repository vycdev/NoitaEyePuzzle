"""Serial stages for the frozen 703 synthetic census."""
import os
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE'):os.environ[k]='1'
os.environ['PYTHONDONTWRITEBYTECODE']='1'
import pathlib,json,time,datetime,subprocess,hashlib,sys
from physical703 import physical,null_verify
from report703 import score,tables,render
from rebuild703 import build,markdown
from audit703 import check
D=pathlib.Path(__file__).resolve().parent;G=D/'generated';A=json.loads((D/'ALLOCATION.json').read_text());V=json.loads((D/'VALIDATION_ALLOCATION.json').read_text());START=datetime.datetime.fromisoformat('2026-10-30T12:35:42+00:00');deadline=START.timestamp()+10800
os.environ.update(EDIT_NAMESPACE='703000000',NOITA_DATA_ROOT=str(G/'public'),TMPDIR=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'))
def clock(stage):
 now=datetime.datetime.now(datetime.timezone.utc);z={'stage':stage,'utc':now.isoformat(),'elapsed':(now-START).total_seconds(),'remaining':deadline-now.timestamp()};print(json.dumps(z),flush=True)
 with (D/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(z)+'\n')
 if z['remaining']<=1200:raise TimeoutError('delivery reserve')
 return z['remaining']
def read(p):
 with p.open() as f:return [json.loads(x) for x in f if x.strip()]
def save(p,x):p.write_text(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n')
def run(jobs,p):
 inp=p.with_suffix('.jobs.json');inp.write_text(json.dumps(jobs)+'\n')
 with (p.with_suffix('.log')).open('w') as log:subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(D/'worker703.cjs'),str(inp),str(p),str(deadline-1200)],env=os.environ,stdout=log,stderr=log,check=True,timeout=max(1,deadline-time.time()-1200))
def verifyfreeze():
 for p in json.loads((D/'FREEZE.json').read_text())['files']:
  b=(D/p['path']).read_bytes();assert len(b)==p['bytes'] and hashlib.sha256(b).hexdigest()==p['sha256'],p['path']

def generation():
 clock('main_generation_before');verifyfreeze();assert json.loads((D/'PILOT_AUDIT.json').read_text())['status']=='PASS';t=time.monotonic()
 null=set(A['null_subset']);run([{'trial':x,'null':x in null,'stage':'main'} for x in A['main']],G/'main_packets.jsonl')
 p=G/'main_packets.jsonl';records=read(p);assert len(records)==2560
 save(D/'MAIN_GENERATION.json',{'status':'PASS','packets':len(records),'seconds':time.monotonic()-t,'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'null_caps':sum(x.get('status')=='CAP' for x in records)})
 clock('main_generation_checkpoint')
def scoring():
 clock('main_scoring_before');verifyfreeze();t=time.monotonic();rows=[]
 for q in read(G/'main_packets.jsonl'):
  rows.append({k:q[k] for k in ('trial','id','language','book','status')} if q.get('status')=='CAP' else score(q))
 p=G/'main_rows.jsonl';p.write_text(''.join(json.dumps(x,sort_keys=True)+'\n' for x in rows));save(D/'MAIN_SCORE_SEAL.json',{'rows':len(rows),'seconds':time.monotonic()-t,'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()});clock('main_scoring_checkpoint')
def audit():
 clock('main_audit_before');verifyfreeze();t=time.monotonic();packets=read(G/'main_packets.jsonl');rows=read(G/'main_rows.jsonl');orig={};chars=ns=lit=0
 for q,r in zip(packets,rows):
  assert q['trial']==r['trial'] and q['id']==r['id']
  if q.get('status')=='CAP':continue
  if not q['id'].endswith('_NULL'):orig[q['trial'],q['id']]=q;chars+=physical(q)
  else:null_verify(orig[q['trial'],q['id'][:-5]],q);ns+=1
  if q['trial'] in V['literal_and_scientific_trials']:
   check(q,r);lit+=1
 assert len(orig)==2048 and chars==2048*1027
 clock('main_physical_literal_checkpoint')
 selection=set(V['true_replay_trials']);jobs=[{'trial':t,'null':True,'stage':'main'} for t in A['main'] if t in selection];run(jobs,G/'main_replay.jsonl');replayed=read(G/'main_replay.jsonl');assert replayed==[q for q in packets if q['trial'] in selection]
 saved={(r['trial'],r['id']):r for r in rows}
 for q in replayed:
  if q.get('status')!='CAP':assert json.loads(json.dumps(score(q)))==saved[q['trial'],q['id']]
 result={'status':'PASS','seconds':time.monotonic()-t,'original_packets':len(orig),'original_characters_encode_decode':chars,'null_validated':ns,'null_caps':512-ns,'literal_packets':lit,'literal_trials':V['literal_and_scientific_trials'],'replay_packets':len(replayed),'replay_trials':V['true_replay_trials']};save(D/'VALIDATION.json',result);clock('main_audit_checkpoint')
def reporting():
 clock('main_report_before');verifyfreeze();t=time.monotonic();rows=read(G/'main_rows.jsonl');z=tables(rows,A);save(D/'SUMMARY.json',z);(D/'TABLES.md').write_text(render(z));clock('main_report_checkpoint');t2=time.monotonic();other=build(rows,A);assert z==other and markdown(other)==(D/'TABLES.md').read_text();save(D/'REPORT_REBUILD.json',{'status':'PASS','json_and_markdown':'exact','report_seconds':t2-t,'rebuild_seconds':time.monotonic()-t2,'resamples':2000});clock('main_rebuild_checkpoint')
if __name__=='__main__':{'generate':generation,'score':scoring,'audit':audit,'report':reporting}[sys.argv[1]]()
