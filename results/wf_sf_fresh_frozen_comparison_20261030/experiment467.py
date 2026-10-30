"""Frozen synthetic matched route. Never reads Eye inputs or historical products."""
import copy,datetime,hashlib,json,os,pathlib,subprocess,sys,time
from route453 import GEN,HERE,build,attach,audit,dump,pin,report,detect,score
from engine453 import lags,location_decode
ARMS=['WF00','WF11','SF11']
FRESH=[467200000,467200002,467200001,467200003,467200008,467200004,467200009,467200005]
DEV=list(range(467000000,467000008))
ENV={**os.environ,'NOITA_DATA_ROOT':'/Users/vycdev/code/NoitaEyePuzzle','EDIT_NAMESPACE':'467000000','OPENBLAS_NUM_THREADS':'1','OMP_NUM_THREADS':'1','VECLIB_MAXIMUM_THREADS':'1','UV_THREADPOOL_SIZE':'1','PYTHONDONTWRITEBYTECODE':'1'}
NODE=['node','--single-threaded','--v8-pool-size=1']
def clock():return datetime.datetime.now(datetime.timezone.utc).isoformat()
def call(*args,**kw):subprocess.run(args,check=True,env=ENV,**kw)
def gen(trials,d):
 d.mkdir(parents=True,exist_ok=True)
 (d/'producer').mkdir(exist_ok=True);(d/'independent').mkdir(exist_ok=True)
 ENV['EDIT_NAMESPACE']='467200000' if trials[0]>=467200000 else '467000000'
 with (d/'source.jsonl').open('w') as f:call(*NODE,str(HERE/'source453.cjs'),json.dumps(trials),stdout=f)
 call(*NODE,str(HERE/'producer467.cjs'),str(d/'source.jsonl'),str(d/'selectors.json'),str(d/'producer/producer.json'))
 sels=json.loads((d/'selectors.json').read_text()); src=[json.loads(x) for x in (d/'source.jsonl').read_text().splitlines()]
 assert len(src)==len(trials) and [x['trial'] for x in src]==trials
 for i,s in enumerate(src):
  assert len(s['rejected_plans'])==s['structural_attempts']-1
  for q in sels[3*i:3*i+3]:
   assert q['pt']==s['pt'] and q['book']==s['book'] and q['edits']==s['edits'] and q['source_attempts']==s['structural_attempts']
 rows=build(sels,d/'independent/physical.json'); rows=attach(rows,detect(rows,d.name+'_independent'));audit(rows,sels,[(a,t) for t in trials for a in ARMS]);dump(d/'independent/scored.json',rows);(d/'independent/table.md').write_text(report(rows))
 dump(d/'independent/seal.json',{'utc':clock(),'files':{str(x.relative_to(d)):pin(x) for x in [d/'source.jsonl',d/'selectors.json',d/'independent/physical.json',d/'independent/scored.json',d/'independent/table.md']}})
 return sels,rows

def compare(d,trials):
 seal=json.loads((d/'independent/seal.json').read_text())
 for name,p in seal['files'].items():assert pin(d/name)==p
 sels=json.loads((d/'selectors.json').read_text());rows=json.loads((d/'independent/scored.json').read_text());prod=json.loads((d/'producer/producer.json').read_text())
 audit(rows,sels,[(a,t) for t in trials for a in ARMS]);assert len(prod)==len(rows)
 # Producer H and graph fields independently evaluated after independent seal, using shared detector/counter.
 ph=detect(prod,d.name+'_producer'); discrepancies=[]
 def chk(q,field,x,y):
  ok=(abs(x-y)<=1e-9 if isinstance(x,float) and isinstance(y,(float,int)) else x==y)
  if not ok:discrepancies.append({'trial':q['trial'],'id':q['id'],'field':field})
 for q,p,s,h in zip(rows,prod,sels,ph):
  assert (p['id'],p['trial'])==(q['id'],q['trial']);assert p['id'] in ARMS
  for k in ('id','trial','language','pt','alpha','beta','choices','book','edits','source_attempts'):chk(q,k,s[k],p[k])
  chk(q,'T',[[ (x-1)%83 for x in a] for a in q['actions']],p['T']);chk(q,'U',q['actions'],p['actions'])
  chk(q,'deck',[(q['alpha']*i+q['beta'])%83 for i in range(83)],p['deck']);chk(q,'read',[2*i for i in range(len(q['actions']))],p['read']);chk(q,'ciphertext',q['ct'],p['ct']);chk(q,'H',q['H'],h)
  chk(q,'independent_lags',q['lags'],lags(p['ct']));assert location_decode(p['ct'],p['actions'],p['alpha'],p['beta'])==p['pt']
  z=score({'ct':p['ct']},h)
  for k in q['score']:chk(q,'score.'+k,q['score'][k],z[k])
 assert (d/'independent/table.md').read_text()==report(rows)
 dump(d/'comparison.json',{'records':len(rows),'discrepancies':discrepancies});assert not discrepancies
 return rows

def test():
 d=GEN/'devfull';gen(DEV,d);compare(d,DEV)
 # Rehashed products traverse the same seal and comparison consumers.
 originals={str(p.relative_to(d)):p.read_bytes() for p in d.rglob('*') if p.is_file()}
 faults=['geometry','deck','ciphertext','lag','support','UNKNOWN','conflict','absent_E8','missing','duplicate','wrong_arm','report','changed_key_output']
 for fault in faults:
  for name,b in originals.items():(d/name).write_bytes(b)
  rows=json.loads((d/'independent/scored.json').read_text()); p=json.loads((d/'producer/producer.json').read_text())
  if fault=='geometry':p[0]['T'][1][0]=(p[0]['T'][1][0]+1)%83
  if fault=='deck':p[0]['deck'][0]=(p[0]['deck'][0]+1)%83
  if fault=='ciphertext':p[0]['ct'][0][30]=(p[0]['ct'][0][30]+1)%83
  if fault=='lag':rows[0]['lags'][0]+=1
  if fault=='support':rows[0]['score']['triangle_agreements']+=1
  if fault=='UNKNOWN':rows[0]['score']['closure_status']='UNKNOWN';rows[0]['score']['hits']['closures']=True
  if fault=='conflict':rows[0]['score']['triangle_failures']+=1;rows[0]['score']['hits']['triangle_agreements']=True
  if fault=='absent_E8':rows[0]['score']['E8']=None
  if fault=='missing':p.pop()
  if fault=='duplicate':p[-1]=copy.deepcopy(p[0])
  if fault=='wrong_arm':p[0]['id']='WF11'
  if fault=='report':(d/'independent/table.md').write_text('wrong numerical report\n')
  if fault=='changed_key_output':p[0]['alpha']=(p[0]['alpha']%82)+1;p[0]['ct'][0][30]=(p[0]['ct'][0][30]+1)%83
  dump(d/'producer/producer.json',p);dump(d/'independent/scored.json',rows)
  seal=json.loads((d/'independent/seal.json').read_text());seal['files']['independent/scored.json']=pin(d/'independent/scored.json');seal['files']['independent/table.md']=pin(d/'independent/table.md');dump(d/'independent/seal.json',seal)
  try:compare(d,DEV)
  except (AssertionError,ValueError,TypeError,KeyError,IndexError):pass
  else:raise AssertionError('accepted '+fault)
 for name,b in originals.items():(d/name).write_bytes(b)
 compare(d,DEV)
 r=GEN/'devrebuild';gen(DEV,r);compare(r,DEV)
 for n in ['source.jsonl','selectors.json','producer/producer.json','independent/physical.json','independent/scored.json','independent/table.md','comparison.json']:assert (d/n).read_bytes()==(r/n).read_bytes(),n
 dump(HERE/'REHEARSAL.json',{'utc':clock(),'status':'PASS','records':24,'faults_rejected':faults,'empty_rebuild':True})

def freeze():
 files=[HERE/x for x in ['engine453.py','geometry453.py','source453.cjs','detect453.cjs','route453.py','producer467.cjs','experiment467.py','REHEARSAL.json','VENDOR_PINS.json']]+sorted(p for p in (GEN/'vendor').rglob('*') if p.is_file())
 books=json.loads(pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane2/results/marathon26_return_timing_20261030/INPUT_CLOSURE.json').read_text())['files']
 books=[x for x in books if x['path'].startswith('/Users/vycdev/code/NoitaEyePuzzle/')]
 for x in books:assert pin(pathlib.Path(x['path']))=={'bytes':x['bytes'],'sha256':x['sha256']}
 dump(HERE/'FREEZE.json',{'utc':clock(),'fresh_trials':FRESH,'development_trials':DEV,'arms':ARMS,'pilot':FRESH[:2], 'namespaces':{'development':467000000,'fresh':467200000},'files':{str(p.relative_to(HERE)):pin(p) for p in files},'books':books,'tolerance':1e-9,'selector_schema':['id','trial','language','pt','alpha','beta','choices','book','edits','source_attempts'],'compared':'metadata, full T and U, deck and readers, ciphertext, decode, independent 64-lag counts, H, all score/floor fields, numerical table', 'failure_rule':'any fault accepted, mismatch, failed physics, non-determinism, or forecast exceeding deadline stops; no seed replacement','shared':'TB3 source factory, detector, graph/scalar scorer; independent triangle and floor audit', 'closure':'AT_LEAST numeric lower bound and floor certificate; UNKNOWN cannot pass'})
def verify():
 f=json.loads((HERE/'FREEZE.json').read_text());assert f['fresh_trials']==FRESH and f['arms']==ARMS
 for k,v in f['files'].items():assert pin(HERE/k)==v,k
 for x in f['books']:assert pin(pathlib.Path(x['path']))=={'bytes':x['bytes'],'sha256':x['sha256']}
if __name__=='__main__':
 mode=sys.argv[1]
 if mode=='test':test()
 elif mode=='freeze':freeze()
 elif mode in ('pilot','full'):
  verify()
  if mode=='full':
   pilot=json.loads((HERE/'PILOT_RESULT.json').read_text());assert pilot['records']==6 and pilot['doubled_24_forecast_plus_900']<10800
  start=time.monotonic();ts=FRESH[:2] if mode=='pilot' else FRESH;d=GEN/mode;gen(ts,d);rows=compare(d,ts);r=GEN/(mode+'_rebuild');gen(ts,r);compare(r,ts)
  for n in ['source.jsonl','selectors.json','producer/producer.json','independent/physical.json','independent/scored.json','independent/table.md','comparison.json']:assert (d/n).read_bytes()==(r/n).read_bytes(),n
  if mode=='full':
   earlier=json.loads((GEN/'pilot/independent/scored.json').read_text());assert rows[:6]==earlier
  elapsed=time.monotonic()-start;dump(HERE/(mode.upper()+'_RESULT.json'),{'utc':clock(),'records':len(rows),'elapsed_seconds':elapsed,'doubled_24_forecast_plus_900':2*elapsed*24/len(rows)+900,'rebuild':'byte equal, excluding seals/clocks','table':(d/'independent/table.md').read_text(),'discrepancies':[]})
  print(mode,len(rows),elapsed,flush=True)
