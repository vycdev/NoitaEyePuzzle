#!/usr/bin/env python3
"""Post-outcome serialized analysis-fixture finalizer; preserves frozen science."""
import os,sys,json,hashlib,copy,datetime,time
from pathlib import Path
for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE'):os.environ[k]='1'
sys.dont_write_bytecode=True
import study_375 as s
O=s.O;D=s.G/'continuation_375'; START=1793317611

def clock(stage):
 now=time.time();entry={'stage':stage,'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'elapsed_since_original_start_seconds':now-START}
 print(json.dumps(entry),flush=True)
 with (O/'CONTINUATION_CLOCK.jsonl').open('a') as f:f.write(json.dumps(entry)+'\n')
 if now-START+1200>=10800:raise RuntimeError('Original three-hour limit with 1,200-second delivery reserve')
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def recipe(case):
 return {'version':1,'kind':'analysis_only','case':case,'groups':32,'language_rule':'first 16 en, last 16 fi','arms':list(s.ARMS),'controls':[False,True],'bootstrap_seed':375200000,'bootstrap_samples':2000,'base_count':1,'base_opportunity':10,'missing':'group 0 lags 1-4','zero_return':'group 1 all lags only in mixed case','shift':'K0 lags 1-4 count 2/opportunity 10 and lags 33-64 count 0 only in shifted case'}
def build(case):
 groups=[{'trial':i,'language':'en' if i<16 else 'fi'} for i in range(32)];rows=[]
 for g in groups:
  for arm in s.ARMS:
   for null in (False,True):
    h=[1]*64;o=[10]*64
    if g['trial']==0:h[:4]=[0]*4;o[:4]=[0]*4
    if case=='mixed' and g['trial']==1:h=[0]*64
    if case=='shifted' and arm=='K0':h[:4]=[2]*4;o[:4]=[10]*4;h[32:]=[0]*32
    q={'trial':g['trial'],'language':g['language'],'arm':arm,'null':null,'lag':{'h':h,'o':o}}
    rows.append({'row':q,'sha256':s.hashobj(q)})
 return groups,rows

def finalize(path,case):
 """Validate serialized artificial records against the prespecified fixture oracle."""
 record=json.loads(Path(path).read_text());groups,expected=build(case)
 if record['recipe']!=recipe(case) or record['groups']!=groups:raise ValueError('recipe, seed, or language')
 by={}
 for z in record['rows']:
  q=z['row'];key=(q['trial'],q['arm'],q['null'])
  if key in by or z['sha256']!=s.hashobj(q):raise ValueError('duplicate or hash')
  if len(q['lag']['h'])!=64 or len(q['lag']['o'])!=64 or not all(type(h)==type(o)==int and 0<=h<=o for h,o in zip(q['lag']['h'],q['lag']['o'])):raise ValueError('lag domain')
  by[key]=z
 want={(z['row']['trial'],z['row']['arm'],z['row']['null']):z for z in expected}
 if by!=want:raise ValueError('missing, extra, substituted or altered vector')
 return groups,[by[(g['trial'],a,c)]['row'] for g in groups for a in s.ARMS for c in (False,True)]
def render(folder,case):
 folder.mkdir(parents=True,exist_ok=False);groups,rows=build(case)
 s.write(folder/'input.json',{'recipe':recipe(case),'groups':groups,'rows':rows})
 g,q=finalize(folder/'input.json',case);draws=s.draws(g);s.write(folder/'draws.json',draws)
 # The original whole-group report and all status/denominator calculations are unmodified.
 s.write(folder/'report.json',s.report(q,g,draws))
 return json.loads((folder/'report.json').read_text())
def negatives(folder):
 path=folder/'input.json';base=json.loads(path.read_text());bad=folder/'corrupt.json';fails=[]
 def reject(obj,name):
  s.write(bad,obj)
  try:finalize(bad,'base')
  except (ValueError,KeyError,TypeError):fails.append(name);return
  raise AssertionError('accepted '+name)
 x=copy.deepcopy(base);x['rows'][0]['row']['lag']['h'][0]=1;x['rows'][0]['sha256']=s.hashobj(x['rows'][0]['row']);reject(x,'rehashed count')
 x=copy.deepcopy(base);x['rows'][0]['row']['lag']['o'][0]=1;x['rows'][0]['sha256']=s.hashobj(x['rows'][0]['row']);reject(x,'rehashed opportunity')
 x=copy.deepcopy(base);x['rows']=x['rows'][:-1];reject(x,'missing')
 x=copy.deepcopy(base);x['rows'].append(x['rows'][0]);reject(x,'duplicate')
 x=copy.deepcopy(base);x['rows'][0]['row']['language']='fi';x['rows'][0]['sha256']=s.hashobj(x['rows'][0]['row']);reject(x,'wrong language')
 x=copy.deepcopy(base);x['recipe']['bootstrap_seed']+=1;reject(x,'seed substitution')
 bad.unlink();return fails

def main():
 clock('before serialized fixture continuation');D.mkdir(parents=True,exist_ok=False)
 code=sha(__file__);freeze=json.loads((O/'FREEZE.json').read_text());pins={p:sha(O/p) for p in freeze['files']};assert pins==freeze['files']
 s.write(O/'CONTINUATION_FREEZE.json',{'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'helper_sha256':code,'original_freeze_sha256':sha(O/'FREEZE.json'),'cases':[recipe(c) for c in ('base','shifted','mixed')],'inference':'same frozen report, 2000 stratified group bootstrap samples, no changes to physical cohort'})
 clock('fixture helper and recipe sealed')
 reports={}
 for case in ('base','shifted','mixed'):
  reports[case]=render(D/'first'/case,case);clock('completed '+case+' first report')
 z=reports['base'];shift=reports['shifted'];mixed=reports['mixed']
 assert sha(D/'first/base/report.json')==sha(s.G/'preparation/fixture_report.json')
 assert sha(D/'first/shifted/report.json')==sha(s.G/'preparation/fixture_shift_report.json')
 assert z['cells']['K0/original/pooled']['windows'][0]['missing']==1
 assert all(x['mean_paired_packet_rate_difference']==0 and x['bootstrap95']['mean_paired_packet_rate_difference']==[0,0] for x in z['differences']['K0-LF4/original/pooled'])
 assert shift['differences']['K0-LF4/original/pooled'][0]['bootstrap95']['mean_paired_packet_rate_difference'][0]>0
 assert shift['differences']['K0-LF4/original/pooled'][4]['bootstrap95']['mean_paired_packet_rate_difference'][1]<0
 assert mixed['cells']['K0/original/pooled']['windows'][0]['missing']==1 and mixed['cells']['K0/original/pooled']['windows'][0]['share_missing']==1
 failures=negatives(D/'first/base');assert len(failures)==6
 for case in ('base','shifted','mixed'):
  render(D/'rebuild'/case,case)
  for name in ('input.json','draws.json','report.json'):assert sha(D/'first'/case/name)==sha(D/'rebuild'/case/name)
  clock('rebuilt '+case+' report')
 s.write(O/'CONTINUATION_FIXTURES.json',{'status':'PASS','cases':3,'groups_per_case':32,'records_per_case':192,'resamples':2000,'bootstrap_seed':375200000,'equal_arm_zero':True,'early_interval':shift['differences']['K0-LF4/original/pooled'][0]['bootstrap95']['mean_paired_packet_rate_difference'],'late_interval':shift['differences']['K0-LF4/original/pooled'][4]['bootstrap95']['mean_paired_packet_rate_difference'],'mixed_missing_rate':mixed['cells']['K0/original/pooled']['windows'][0]['missing'],'mixed_missing_share':mixed['cells']['K0/original/pooled']['windows'][0]['share_missing'],'rejected':failures,'baseline_and_shift_match_pre_pilot_report':True,'empty_destination_rebuild':True,'scope':'Post-outcome analysis fixture; no physical key is asserted for artificial vectors; distinct fixture finalizer, unchanged numerical report.'})
 clock('serialized fixtures complete')
if __name__=='__main__':main()
