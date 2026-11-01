print('785_CONTROLLER_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
import sys,subprocess,selectors,signal,statistics,os
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from consumers785 import *
def run_jobs(jobs,receipt,deadline):
 """At most one CNF and one sampler, no numerical controller work while children run."""
 sel=selectors.DefaultSelector();active={};done=[];queues={m:[j for j in jobs if j['method']==m] for m in METHODS}
 def start(m):
  if not queues[m]:return
  job=queues[m].pop(0)
  if time.time()>=deadline:done.append({**job,'status':'NOT_RUN','first_class_cpu':None,'cpu':None});return
  stem=job['stem'];argv=[str(D/'generated/watch785'),stem,'0',str(D/job['script'])]+[str(x) for x in job['args']];proc=subprocess.Popen(argv,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,start_new_session=True);proc.stdin.close();log=(D/f'generated/{stem}.controller.log').open('wb');active[m]=dict(proc=proc,job=job,log=log,start=time.monotonic());sel.register(proc.stdout,selectors.EVENT_READ,m);print('785_JOB_START',stem,flush=True)
 for m in METHODS:start(m)
 while active or any(queues.values()):
  if not active:
   for m in METHODS:start(m)
   if not active:break
  for key,_ in sel.select(timeout=1):
   m=key.data;x=active[m];buf=os.read(key.fileobj.fileno(),65536)
   if buf:x['log'].write(buf);x['log'].flush()
   else:sel.unregister(key.fileobj);key.fileobj.close()
  for m in list(active):
   x=active[m];proc=x['proc']
   if time.time()>deadline and proc.poll() is None:os.killpg(proc.pid,signal.SIGINT)
   if proc.poll() is None:continue
   x['log'].close();job=x['job'];stem=job['stem'];watch=read(f'generated/{stem}.watch.json') if (D/f'generated/{stem}.watch.json').exists() else {};outname=f'generated/solver/{stem}.output.json';outpath=D/outname
   if not outpath.exists():outname=f'generated/solver/{stem}.progress.json';outpath=D/outname
   out=read(outname) if outpath.exists() else {};hits=out.get('classes',[]);first=hits[0].get('found_cpu') if hits else None
   status='FOUND' if first is not None and first<=job.get('cap_cpu',240) else 'CAP' if watch.get('exit')==155 else 'NO_CLASS' if watch.get('exit')==0 else 'INTERRUPTED' if time.time()>deadline else 'ERROR'
   row={k:v for k,v in job.items() if k not in ['args','script']};row.update(status=status,first_class_cpu=first,cpu=watch.get('cpu'),wall=watch.get('wall'),exit=watch.get('exit'),output=outname if outpath.exists() else None,output_sha=sha(outpath) if outpath.exists() else None,physical_verified=bool(first),cpu_kind='process',**{k:out.get(k) for k in ['evaluations','raw_draws','full_depth','source_positive','unique_classes','nodes','capped_values','stats','clauses','sat_variables']});done.append(row);save(receipt,done);print('785_JOB_DONE',stem,status,first,watch.get('cpu'),flush=True);del active[m];start(m)
  for m in METHODS:
   if m not in active:start(m)
 save(receipt,done);return done
def job(r,method,phase='main',cap=240):
 tag=r['tag'];stem=f'{phase}_{r["cell"]}_{tag}_{method}';p=packet(tag)['params'];base=dict(tag=tag,cell=r['cell'],method=method,fresh=r['fresh'],role=r['role'],stem=stem,cap_cpu=cap,shape=r['shape'],labels=r['labels'],f=r['f'],n=r['n'],length=r['length'],d=p['d'],shape_origin='ciphertext')
 if method=='kissat404':base.update(script='cnf785.py',args=[tag,cap,stem]+([f'generated/oracle/{tag}.json'] if phase=='pilot' else []))
 else:base.update(script='worker785.py',args=[tag,'first',cap,785800000+tag,stem]+([f'generated/oracle/{tag}.json'] if phase=='pilot' else []))
 return base
if __name__=='__main__':
 print('785_CONTROLLER_READY',flush=True);phase=sys.argv[1];now=clock(phase+'_before');end=read('START.json')['epoch']+14400-2400
 if phase=='rig':
  # Historical inputs are streamed, never copied. First rig packet may already have a saved result.
  run_jobs([dict(tag=774200010,cell='R3',method='kissat404',fresh=False,role='rig',stem='rig_774200010',cap_cpu=240,script='rig785.py',args=[774200010])],'RIG_RUN.json',end)
 elif phase=='pilot':
  assert read('PLANTED_WITNESS_SAT.json') and read('CATALOGUE_IDENTITY.json') and read('CONSTRUCTOR_AUTHENTICATION.json');assert all(r['status']=='DONE' for r in read('CONTROL_CHECKLIST.json') if r['kind']=='VERDICT')
  pilots=[r for r in read('COHORT.json') if r['role']=='pilot'];rr=run_jobs([job(r,m,'pilot',120) for r in pilots for m in METHODS],'PILOT_ROWS.json',end)
  rig=[]
  for tag in [774200009,774200010]:
   path=D/f'generated/solver/rig_{tag}.output.json';progress=D/f'generated/solver/rig_{tag}.progress.json';out=json.loads((path if path.exists() else progress).read_text());rig.append(dict(tag=tag,classes=len(out['classes']),cpu=out['cpu'],status=out['active']))
  gate={f:{m:sum(r['status']=='FOUND' for r in rr if r['cell']==('R4' if f=='R' else 'I4') and r['method']==m)==2 and sum(r['classes']>0 for r in rig)>=1 for m in METHODS} for f in ['R','I']};save('INSTRUMENT_GATE.json',dict(rig=rig,methods=gate,power=power()))
  st=ledger(D/'CONTROL_LEDGER.json')
  for f in ['R','I']:st['families'][f]['instruments']=gate[f]
  seal(st);save('FORECAST.json',dict(primary_max_cpu=24*240*2,report_max_cpu=8*240*2,parallel=2,remaining_before_validation=end-time.time(),pilot_cpu=[dict(tag=r['tag'],method=r['method'],status=r['status'],cpu=r['cpu']) for r in rr],policy='No pilot hit rate stops the study. Remaining stage minutes transfer to main; drop report-only, census5000->2000, primaries8->6 in frozen order only on measured forecast.'))
 elif phase=='main':
  st=ledger(D/'CONTROL_LEDGER.json');assert st['pre_search_controls_done'];st['first_study_started']=True;seal(st)
  files=['laws785.py','worker785.py','sampler785.py','decoder785.cpp','cnf_model785.py','cnf785.py','consumers785.py','schedule785.py','PROTOCOL.json','CONTROL_CHECKLIST.json','CONTROL_LEDGER.json'];save('PRE_MAIN_SEAL.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),files={p:sha(D/p) for p in files},inputs={str(r['tag']):r['input_sha'] for r in read('COHORT.json')}))
  jobs=[];dropped=[]
  for r in read('COHORT.json'):
   if not r['fresh'] or r['cell'] not in PRIMARY:continue
   for m in METHODS:
    j=job(r,m)
    if st['families'][packet(r['tag'])['params']['law']]['instruments'][m]:jobs.append(j)
    else:dropped.append({k:v for k,v in j.items() if k not in ['args','script']}|dict(status='DROPPED_INSTRUMENT',first_class_cpu=None,physical_verified=False))
  rr=run_jobs(jobs,'MAIN_ROWS.json',end);save('MAIN_ROWS.json',rr+dropped)
 elif phase=='census':
  jobs=[]
  for r in read('COHORT.json'):
   if not r['fresh'] or r['cell'] not in PRIMARY:continue
   j=job(r,'sampler','census');j.update(args=[r['tag'],'census',5000,785850000+r['tag'],j['stem']]);jobs.append(j)
  run_jobs(jobs,'CENSUS_UNGRADED.json',end)
 elif phase=='report':
  st=ledger(D/'CONTROL_LEDGER.json');jobs=[];dropped=[]
  for r in read('COHORT.json'):
   if not r['fresh'] or r['cell'] in PRIMARY:continue
   for m in METHODS:
    j=job(r,m,'report');fam=packet(r['tag'])['params']['law']
    if st['families'][fam]['instruments'][m]:jobs.append(j)
    else:dropped.append({k:v for k,v in j.items() if k not in ['args','script']}|dict(status='DROPPED_INSTRUMENT',first_class_cpu=None,physical_verified=False))
  rr=run_jobs(jobs,'REPORT_ROWS.json',end);save('REPORT_ROWS.json',rr+dropped)
 clock(phase+'_checkpoint')
