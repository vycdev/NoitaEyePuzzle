"""Additional deterministic checks and sealed reconstruction of the exposed cohort.
No new cipher draws: all jobs are exactly those in the original frozen protocol.
"""
import json,datetime,time,hashlib,statistics,collections,math,sys
from pathlib import Path
from fractions import Fraction
import study_366 as s
O=s.O;G=s.G;D=Path(sys.argv[1]).resolve() if len(sys.argv)>1 else G/'continuation_366';START=datetime.datetime.now(datetime.timezone.utc)
assert D.is_relative_to(G.resolve()) and not D.exists()
D.mkdir(exist_ok=False)
def stage(label):
 now=datetime.datetime.now(datetime.timezone.utc);seconds=(now-START).total_seconds()
 with (D/'clock.jsonl').open('a') as f:f.write(json.dumps({'stage':label,'utc':now.isoformat(),'elapsed_seconds':seconds})+'\n')
 print(label,seconds,flush=True);assert seconds<10800
 return seconds
s.clock=stage

def verify_pins():
 for p in (O/'INPUT_CLOSURE.json',O/'PIPELINE_SEAL.json'):
  for x in json.loads(p.read_text())['files']:assert s.pin(x['path'])==x,x['path']
def packet_status(rows,jobs):
 assert len(rows)==2*len(jobs) and len({(r['trial'],r['arm']) for r in rows})==2*len(jobs)
 z={}
 for arm in ('original','null'):
  z[arm]={}
  for group in ('pooled','en','fi'):
   subset=[r for r in rows if r['arm']==arm and (group=='pooled' or r['language']==group)]
   z[arm][group]={'records':len(subset),'S2_zero':sum(x['metrics']['S2']==0 for x in subset),'components':{k:{'valid':sum(x['metrics']['values'][k] is not None for x in subset),'missing':sum(x['metrics']['values'][k] is None for x in subset),'infinite':sum(x['metrics']['values'][k]=='+Infinity' for x in subset)} for k in s.NAMES}}
 return z

def fixture():
 p=D/'fixture';p.mkdir();jobs=s.jobs(366100000,64,8,'fixture');ds=s.draws(jobs)
 def vector(c,opp):
  h=[0]*64;o=[opp]*64
  for (a,b),v in zip(s.EDGES,c):
   for i in range(a,b):
    k=min(v,opp);h[i]=k;v-=k
   assert v==0
  return {'h':h,'o':o}
 # Artificial aggregate count vectors; these are instrument tests, not cipher plants.
 a=vector([1,8,8,32],36);b=vector([8,8,8,1],36)
 ma=s.metrics(a)['values'];mb=s.metrics(b)['values']
 for name,ref in zip(s.NAMES,s.REF):assert min(ma[name],mb[name])<float(ref)<max(ma[name],mb[name]),(name,ma[name],mb[name])
 def make(lags):
  rows=[]
  for j,v in zip(jobs,lags):
   for arm in ('original','null'):rows.append({'trial':j['trial'],'language':'en' if j['trial']%9<3 else 'fi','arm':arm,'lag':v,'metrics':s.metrics(v)})
  return rows
 def serialize(label,rows):
  s.write(p/(label+'_rows.json'),rows);q=json.loads((p/(label+'_rows.json')).read_text());assert q==rows
  report=s.summarize(q,ds);s.write(p/(label+'_report.json'),report);return report
 base=serialize('base',make([a,b]*32));same=serialize('unchanged',make([a,b]*32));assert base==same
 outcomes={}
 for name in s.NAMES:
  lo,hi=(a,b) if ma[name]<mb[name] else (b,a)
  down=serialize(name+'_down',make([lo]*64));up=serialize(name+'_up',make([hi]*64))
  x=base['original']['pooled'][name];d=down['original']['pooled'][name];u=up['original']['pooled'][name]
  assert x['contains'] and not d['contains'] and not u['contains']
  assert d['interval'][1]<x['interval'][1] and u['interval'][0]>x['interval'][0]
  outcomes[name]={'base':x['interval'],'down':d['interval'],'up':u['interval'],'containment':[d['contains'],x['contains'],u['contains']]}
 # A true counter-to-writer mixed-status fixture with unequal opportunity vectors.
 mixed=[]
 for i,j in enumerate(jobs):
  length=34 if i%2 else 66;x=[0,1]+[5]*length;y=[0,2]+[6]*length
  for k in (() if i%3==0 else ((1,5,17) if i%3==1 else (1,5))):y[1+k]=5
  S=[x,y]+[[10+k,20+k] for k in range(7)];v=s.count(S);assert v==s.recount(S)
  for arm in ('original','null'):mixed.append({'trial':j['trial'],'language':'en' if j['trial']%9<3 else 'fi','arm':arm,'lag':v,'metrics':s.metrics(v)})
 mix=serialize('mixed',mixed)['original']['pooled']['ratio'];assert (mix['missing'],mix['infinite'],mix['n_valid'])==(22,21,42) and mix['bootstrap_valid']==2000
 s.write(p/'draws.json',ds);s.write(p/'receipt.json',{'sensitivity':outcomes,'unchanged_equal':True,'mixed':{'missing':22,'infinite':21,'valid':42},'note':'artificial nonphysical counts; no power claim'})
 return outcomes

def reconstruction(stage_name):
 jobs=json.loads((O/'PROTOCOL.json').read_text())[stage_name+'_jobs'];dest=D/stage_name
 packets,rows=s.generate(jobs,dest);nulls=json.loads((dest/'nulls.json').read_text());s.validate(rows,jobs,packets,nulls);s.check_independent(rows)
 ds=s.draws(jobs);s.write(dest/'draws.json',ds);status=packet_status(rows,jobs);s.write(dest/'complete_status.json',status)
 files=[dest/n for n in ('jobs.json','packets.jsonl','nulls.json','rows.json','draws.json','complete_status.json')];s.write(dest/'pre_summary_seal.json',{'files':s.seal(files),'scope':'reconstruction only; original outcomes already exposed'})
 summary=s.summarize(rows,ds);s.write(dest/'report.json',summary)
 old=G/stage_name
 for name in ('jobs.json','packets.jsonl','nulls.json','rows.json','draws.json','report.json'):assert (dest/name).read_bytes()==(old/name).read_bytes(),name
 # Verify the status denominators against the regenerated report.
 for arm in status:
  for group in status[arm]:
   for name in s.NAMES:
    x=status[arm][group]['components'][name];y=summary[arm][group][name];assert (x['valid'],x['missing'],x['infinite'])==(y['n_valid'],y['missing'],y['infinite'])
 return {'groups':len(jobs),'records':len(rows),'all_vectors_and_summaries':'PASS','full_regeneration':'byte-identical','seal':'before reconstruction summary; historical results exposed'}

stage('start');verify_pins();stage('fixture before');outcomes=fixture();stage('fixture complete');stage('pilot reconstruction before');pilot=reconstruction('pilot');stage('pilot reconstruction complete');stage('main reconstruction before');main=reconstruction('main');stage('main reconstruction complete');verify_pins()
result={'start_utc':START.isoformat(),'fixture':outcomes,'pilot':pilot,'main':main,'source_and_pipeline_pins':'PASS','limitation':'Original 64 jobs were already generated, summarized and compared; rebuilding cannot change that history. New job IDs would violate the fixed protocol and exactly-64/no-escalation rule.'};s.write(D/'receipt.json',result);stage('checkpoint')
