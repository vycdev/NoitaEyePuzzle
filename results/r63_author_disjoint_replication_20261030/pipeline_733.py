"""Serial 733 pilot and main, with physical and independent reporting checks."""
import os
for n in ['OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS']:os.environ[n]='1'
import json,pathlib,time,datetime,sys,subprocess,hashlib
import numpy as np
import measure_733 as M,audit_733 as A,consumer_733 as C,rebuild_733 as R,bootstrap_733 as B
D=pathlib.Path(__file__).resolve().parent;G=D/'generated';P=json.loads((D/'PROTOCOL_733.json').read_text());deadline=datetime.datetime.fromisoformat(P['deadline_utc'].replace('Z','+00:00')).timestamp();reserve=1500

def stamp(stage,**data):
 now=time.time();entry={'stage':stage,'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'remaining_seconds':deadline-now,**data}
 with (D/'CLOCK_733.jsonl').open('a') as f:f.write(json.dumps(entry)+'\n')
 if now>=deadline:raise TimeoutError('four-hour cap reached')
 return deadline-now

def save(p,x):p.write_text(json.dumps(x,ensure_ascii=False,indent=2,sort_keys=True,allow_nan=False)+'\n')
def digest(x):return hashlib.sha256(json.dumps(x,ensure_ascii=False,separators=(',',':')).encode()).hexdigest()
def identities(rows):return {f"{r['trial']}:{r['id']}":{k:r[k] for k in ('source_hash','deck_hash','core_hash','key_hash')} for r in rows}
def generate(jobs,dest):
 stamp('generation_before',path=str(dest));save(dest/'jobs.json',jobs);start=time.monotonic()
 with (dest/'worker.log').open('x') as log:
  r=subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(D/'generate_733.cjs'),str(dest/'jobs.json'),str(dest/'packets.jsonl'),str(deadline-reserve)],stdout=log,stderr=subprocess.STDOUT,env={**os.environ,'UV_THREADPOOL_SIZE':'1'},timeout=max(1,deadline-reserve-time.time()))
 assert r.returncode==0,('worker exit',r.returncode);seconds=time.monotonic()-start;stamp('generation_checkpoint',path=str(dest),seconds=seconds);return seconds

def load_packets(path):return [json.loads(x) for x in path.read_text().splitlines() if x]
def analyze(dest,audit_all=False):
 stamp('physical_and_reduction_before',path=str(dest));start=time.monotonic();packets=load_packets(dest/'packets.jsonl');rows=[];physical=graph=counter=0
 for p in packets:
  assert digest(p['pt'])==p['source_hash'] and digest(p['key'])==p['key_hash'];t=time.monotonic();r=M.measure(p);counter+=time.monotonic()-t;t=time.monotonic();assert M.physical(p)==1027;physical+=time.monotonic()-t
  if audit_all:
   t=time.monotonic();g=A.audit(p['S'],p['H']);assert all(r[k]==v for k,v in g.items());graph+=time.monotonic()-t
  rows.append(r)
 ids=identities(rows);save(dest/'rows.json',rows);save(dest/'identities.json',ids);stamp('physical_and_reduction_checkpoint',packets=len(rows));return packets,rows,ids,{'physical_seconds':physical,'primary_graph_lag_seconds':counter,'independent_graph_seconds':graph,'elapsed_seconds':time.monotonic()-start}

def reporting(dest,rows,jobs,ids):
 stamp('report_before',path=str(dest));t=time.monotonic();tab,draw=C.report(rows,jobs,P['bootstrap_seed'],ids);tt=time.monotonic();other,draw2=R.rebuild(rows,jobs,P['bootstrap_seed'],ids);assert tab==other and draw==draw2 and C.markdown(tab)==R.render(other);reb=time.monotonic()-tt;save(dest/'tables.json',tab);(dest/'tables.md').write_text(C.markdown(tab));(dest/'draws.json').write_text(json.dumps(draw,separators=(',',':')));pairs,missing=C.join(rows,jobs,ids);t2=time.monotonic();all_draws,meta=B.draws(pairs,P['bootstrap_seed'],audit=True);np.savez_compressed(dest/'all_draws.npz',**all_draws);save(dest/'draws_metadata.json',meta);expanded=time.monotonic()-t2;elapsed=time.monotonic()-t;stamp('report_checkpoint',path=str(dest),seconds=elapsed);return tab,{'seconds':elapsed,'independent_consumer_seconds':reb,'expanded_all_statistics_seconds':expanded}

def slow(packets,jobs):
 stamp('slow_audit_before');t=time.monotonic();index={(p['trial'],p['id']):p for p in packets};out=[]
 for j in jobs:
  for arm in C.ARMS:
   p=index[j['trial'],arm];h=M.discover(p['S']);assert h==p['H'];r=M.measure(p);g=A.audit(p['S'],h);assert all(r[k]==v for k,v in g.items());out.append({'trial':j['trial'],'id':arm,'book':j['book'],'language':j['language']})
 stamp('slow_audit_checkpoint',objects=len(out));return {'seconds':time.monotonic()-t,'objects':out}

def regen(dest,jobs,packets):
 stamp('regeneration_before');t=time.monotonic();dest.mkdir();sec=generate(jobs,dest);generated=load_packets(dest/'packets.jsonl');index={(p['trial'],p['id']):p for p in packets};assert len(generated)==2*len(jobs)
 for p in generated:
  assert p==index[p['trial'],p['id']];M.physical(p);assert M.measure(p)==M.measure(index[p['trial'],p['id']])
 stamp('regeneration_checkpoint',objects=len(generated));return {'seconds':time.monotonic()-t,'generation_seconds':sec,'objects':len(generated),'empty_storage':True,'complete_object_equality':True,'ids':[[x['trial'],x['id']] for x in generated]}

def main(stage):
 stamp(stage+'_start');assert stage in ('pilot','main')
 for name in ('ADAPTER_PROOF.json','OLD_CONTROLS.json','CONTROLS_733.json','BOOTSTRAP_CONTROL_733.json','REGENERATION_REHEARSAL_733.json','REFERENCE_733.json'):
  assert json.loads((D/name).read_text())['status']=='PASS',name
 assert json.loads((D/'POWER_733.json').read_text())['positive']['exact95'][0]>=.8
 for pin in json.loads((D/'INSTRUMENT_FREEZE_733.json').read_text())['files']:
  q=D/pin['path'];assert q.stat().st_size==pin['bytes'] and hashlib.sha256(q.read_bytes()).hexdigest()==pin['sha256'],pin['path']
 if stage=='main':assert json.loads((D/'PILOT_733.json').read_text())['status']=='PASS'
 jobs=P[stage];dest=G/stage;dest.mkdir();gen=generate(jobs,dest);packets,rows,ids,timing=analyze(dest,stage=='pilot');tab,rt=reporting(dest,rows,jobs,ids)
 attempts=[json.loads(x) for x in (dest/'packets.jsonl.attempts').read_text().splitlines()];assert len(attempts)==len(jobs);complete=tab['full']['n'];slowjobs=([next(j for j in jobs if j['language']==l) for l in ('en','fi')] if stage=='pilot' else P['slow_audit']);available={p['trial'] for p in packets};slowjobs=[j for j in slowjobs if j['trial'] in available];sa=slow(packets,slowjobs);regenjobs=([next(j for j in jobs if j['language']==l and j['trial'] in available) for l in ('en','fi')] if stage=='pilot' else [j for j in P['regenerate'] if j['trial'] in available]);re=regen(dest/'regeneration',regenjobs,packets)
 receipt={'stage':stage,'planned':len(jobs),'attempted':len(attempts),'completed_pairs':complete,'packets':len(packets),'missing':tab['missing'],'generation_seconds':gen,'measurement':timing,'reporting':rt,'slow':sa,'regeneration':re,'states':tab['full']['states'],'J5':{a:tab['full']['arms'][a]['J5'] for a in C.ARMS},'C5':{a:tab['full']['arms'][a]['C5'] for a in C.ARMS},'status':'PASS' if complete==len(jobs) else 'INCOMPLETE'}
 if stage=='pilot':
  assert complete==32 and len(sa['objects'])==4 and re['objects']==4
  ref=json.loads((D/'REFERENCE_733.json').read_text());forecast=gen*32+timing['elapsed_seconds']*32+sa['seconds']*8+re['seconds']*4+rt['seconds']*2+ref['seconds']+180;remaining=deadline-time.time();required=2*forecast+reserve;receipt.update(forecast_seconds=forecast,remaining_seconds=remaining,twice_forecast_plus_delivery_reserve=required,release='controls, power and runtime only; pilot natural counts do not select')
  assert required<remaining,('runtime reserve',required,remaining)
 if stage=='main' and complete==1024:assert len(sa['objects'])==32 and re['objects']==16 and len(packets)==2048
 save(D/(stage.upper()+'_733.json'),receipt);stamp(stage+'_checkpoint',complete=complete);print(stage,receipt['status'],complete,receipt['C5'],flush=True)
if __name__=='__main__':main(sys.argv[1])
