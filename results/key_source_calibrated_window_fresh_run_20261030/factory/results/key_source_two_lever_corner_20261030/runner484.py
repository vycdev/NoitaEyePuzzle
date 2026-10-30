import os
os.environ.update({k:'1' for k in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE']})
import study474 as S
from inherited474 import *
import metrics474 as M
import numpy as np
import audit484 as A
O=OUT; B=S.B
TOP=O.parents[2]; WINDOW=json.loads((TOP/'WINDOW_RECEIPT.json').read_text())['window_inclusive']
TRIALS={'pilot':B.balanced(484050000,8),'main':B.balanced(484100000,32)}
SETTINGS={'NAT':S.spec('K0','NAT',0),'OR4_SUF_0.375':S.spec('OR4','SUF',.375),'OR3_SUF_0.875':S.spec('OR3','SUF',.875),'OR2_FULL_0.3125':S.spec('OR2','FULL',.3125)}
PILOT={**SETTINGS,'PLANT_FULL':S.spec('K0','PLANT',1)}
MATCH=[x for x in SETTINGS if x!='NAT']
def configure(phase): M.CTX.update(phase=phase,matched=MATCH,controls=True,stop=None)
def assert_products(dest,arms,trials,phase):
 configure(phase); raw=B.rows(dest/'packets.jsonl'); scores=B.rows(dest/'scores.jsonl'); B.validate(raw,scores,arms,trials)
 z=M.finalizer(scores,arms); A.audit(scores,z,arms); A.physical(raw,scores); assert z==B.read(dest/'tables.json'); assert M.render(z)==(dest/'report.md').read_text();return z

def rehearse_extra():
 B.clock('additional rehearsal before')
 # Exercise actual exported routes, zero/zero, undefined E8, UNKNOWN and inclusive boundaries.
 trials=B.balanced(484000000,8); raw=[]
 for t in trials:
  for a in ['NAT','TEST','NAT_NULL','TEST_NULL']:
   v=S.fixture(.3);raw.append(dict(id=a,trial=t,language='en' if t%9<3 else 'fi',stage='extra',control=a.endswith('_NULL'),artificial=True,measurements=v))
 M.CTX.update(phase='main',matched=['TEST'],controls=True,stop=None)
 z,ss=B.export_finalize(raw,['NAT','TEST'],trials,GEN/'extra'); assert z['verdict']=='NO_TWO_LEVER_ESCAPE' and z['cells']['TEST']['corner']==0 and z['cells']['TEST_NULL']['corner']==0
 zz,_=B.export_finalize(raw,['NAT','TEST'],trials,GEN/'extra_rebuild'); assert z==zz and (GEN/'extra/report.md').read_bytes()==(GEN/'extra_rebuild/report.md').read_bytes()
 v=S.fixture(.1);v.update(S2=0,E8=None,lag_counts=[0]*64);v['closure_status']='UNKNOWN';v['hits']['closures']=None;v['joint']=None
 rr=copy.deepcopy(raw)
 for q in rr:
  if q['id']=='TEST':q['measurements']=copy.deepcopy(v)
 zz,_=B.export_finalize(rr,['NAT','TEST'],trials,GEN/'undefined');assert zz['cells']['TEST']['E8']['median'] is None and zz['cells']['TEST']['unknowns']['closures']==8 and zz['cells']['TEST']['joint']==0 and zz['verdict']=='TWO_LEVER_PARTIAL'
 for e,s,expect in [(.227,55,True),(.227,80,True),(.228,55,False),(.227,54,False),(.227,81,False)]:
  x={'E8':e,'S2':s,'joint':True};assert M.corner(x)==expect
 # Rehashing a modified score cannot make it agree with recomputation from packets.
 faults=[]
 for typ in ['missing','duplicate','symbol','count','denominator','threshold','table','prose']:
  qs=copy.deepcopy(raw);ts=copy.deepcopy(ss);table=copy.deepcopy(z);prose=M.render(z)
  if typ=='missing':qs.pop()
  elif typ=='duplicate':qs.append(qs[0]);ts.append(ts[0])
  elif typ=='symbol':qs[0]['measurements']['lag_counts'][0]+=1
  elif typ=='count':ts[0]['lag_counts'][0]+=1
  elif typ=='denominator':ts[0]['opportunities'][0]+=1
  elif typ=='threshold':ts[0]['hits']['passages']=False
  elif typ=='table':table['cells']['TEST']['joint']+=1
  else:prose+='altered\n'
  # In-memory reserialization and hash models attacker updating manifest.
  hashlib.sha256(json.dumps([qs,ts,table,prose],sort_keys=True).encode()).hexdigest()
  try:
   B.validate(qs,ts,['NAT','TEST'],trials)
   assert table==M.finalizer(ts,['NAT','TEST']) and prose==M.render(table)
  except (AssertionError,KeyError,ValueError):faults.append(typ)
 assert len(faults)==8
 B.save(TOP/'EXTRA_REHEARSAL.json',dict(status='PASS',zero_zero='NO_TWO_LEVER_ESCAPE',undefined='TWO_LEVER_PARTIAL',unknown_floors=8,boundary_tests=5,rehash_faults_rejected=faults,scope='Artificial rows through actual scorer, validator, finalizer and renderer; physical packets validated separately.'))
 B.clock('additional rehearsal checkpoint')

def freeze():
 B.clock('freeze before');assert len(set(TRIALS['pilot']) & set(TRIALS['main']))==0
 proto={'task':484,'start_utc':'2026-10-30T04:39:14Z','cap_seconds':10800,'reserve_seconds':1200,'pilot_trials':TRIALS['pilot'],'main_trials':TRIALS['main'],'settings':SETTINGS,'pilot_extra':{'PLANT_FULL':PILOT['PLANT_FULL']},'window_inclusive':WINDOW,'S2_control':[45,95],'reference_S2':'descriptive only','null':'unchanged own isomorph block, 2048 conditioned proposals','bootstrap_reps':4000,'bootstrap_seed':474005000,'power_seeds':[484009000,484009001],'power':'2000 outer stratified resamples size 16+16, 1000 inner stratified resamples; nearest-rank 97.5% upper <0; >=80% rejection','forecast':'twice measured pilot per-group cost for 32 main groups plus 1200 seconds delivery','decision':'474 fixed kill-first rules; UNKNOWN never passes','edit_namespace':271000000,'no_cell_dropping':True}
 B.save(TOP/'PROTOCOL.json',proto)
 pins=[]
 for p in sorted([x for x in (TOP/'factory').rglob('*') if x.is_file() and 'generated' not in x.parts and x.name not in ['FREEZE.json','PROTOCOL.json','REHEARSAL.json','PRIORITY.jsonl','CLOCK.jsonl']] + [TOP/'PROTOCOL.json',TOP/'WINDOW_RULE.json',TOP/'WINDOW_RECEIPT.json',TOP/'DEPENDENCY_ALLOWLIST.json',TOP/'EXTRA_REHEARSAL.json',TOP/'PHYSICAL_REHEARSAL.json',TOP/'PROVENANCE.json']):pins.append(B.pin(p))
 B.save(TOP/'FREEZE.json',dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),before_scientific_draw=True,pins=pins));B.clock('freeze checkpoint')
def check():
 for p in B.read(TOP/'FREEZE.json')['pins']:assert B.pin(p['path'])==p

def run(name,settings):
 B.clock(name+' before draw');check();start=time.monotonic();trials=TRIALS[name];jobs=[dict(id=a,trial=t,stage=name,**v) for t in trials for a,v in settings.items()]
 src=GEN/(name+'_jobs.json');raw=GEN/(name+'_raw.jsonl');B.save(src,jobs);env=B.environment();env['TASK_DEADLINE']=str(time.time()+B.CAP-B.clock(name+' deadline')-1200)
 with (GEN/(name+'.log')).open('x') as f:subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(O/'worker474.cjs'),str(src),str(raw)],env=env,cwd=ROOT,stdout=f,stderr=f,check=True)
 configure(name);z,ss=B.export_finalize(B.rows(raw),list(settings),trials,GEN/name);assert_products(GEN/name,list(settings),trials,name)
 elapsed=time.monotonic()-start;B.save(TOP/(name.upper()+'.json'),z);B.save(TOP/(name.upper()+'_RUNTIME.json'),{'seconds':elapsed,'seconds_per_group':elapsed/len(trials)})
 B.clock(name+' checkpoint');return z,ss

def rebuild(name,settings):
 B.clock(name+' replay before');check();env=B.environment();env['TASK_DEADLINE']=str(time.time()+B.CAP-B.clock(name+' replay deadline')-1200)
 dst=GEN/(name+'_replay.jsonl')
 with (GEN/(name+'_replay.log')).open('x') as f:subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(O/'worker474.cjs'),str(GEN/(name+'_jobs.json')),str(dst)],env=env,cwd=ROOT,stdout=f,stderr=f,check=True)
 assert dst.read_bytes()==(GEN/(name+'_raw.jsonl')).read_bytes()
 configure(name);z,ss=B.export_finalize(B.rows(dst),list(settings),TRIALS[name],GEN/(name+'_rebuild'))
 assert z==B.read(TOP/(name.upper()+'.json'));assert (GEN/name/'scores.jsonl').read_bytes()==(GEN/(name+'_rebuild')/'scores.jsonl').read_bytes();assert (GEN/name/'report.md').read_bytes()==(GEN/(name+'_rebuild')/'report.md').read_bytes();assert_products(GEN/(name+'_rebuild'),list(settings),TRIALS[name],name)
 B.save(TOP/(name.upper()+'_REPLAY.json'),{'status':'PASS','byte_identical_packets_scores_and_prose':True,'validation':B.read(GEN/(name+'_rebuild')/'validation.json')});B.clock(name+' replay checkpoint');return ss

def power(ss):
 B.clock('power before');by={(s['id'],s['trial']):s for s in ss};pools=[]
 for lang in ['en','fi']:
  pools.append(np.array([by['PLANT_FULL',t]['E8']-by['NAT',t]['E8'] for t in TRIALS['pilot'] if by['NAT',t]['language']==lang]))
 shifts=np.concatenate(pools);rng=np.random.default_rng(484009000);bs=np.concatenate([rng.choice(p,(4000,len(p))) for p in pools],axis=1).mean(axis=1);interval=M.interval(bs.tolist());physical={'median_shift':float(np.median(shifts)),'mean_shift':float(np.mean(shifts)),'bootstrap95':interval,'paired_shifts':shifts.tolist()}
 # Serialized exact measurement effect goes through production export and finalizer.
 raw=[]
 for j,t in enumerate(TRIALS['pilot']):
  for a,e in [('NAT',.4),('TEST',.3)]:
   for suffix in ['', '_NULL']:raw.append(dict(id=a+suffix,trial=t,stage='measurement',language='en' if t%9<3 else 'fi',control=bool(suffix),artificial=True,measurements=S.fixture(e,100)))
 M.CTX.update(phase='pilot',matched=['TEST'],controls=True,stop=None);_,ps=B.export_finalize(raw,['NAT','TEST'],TRIALS['pilot'],GEN/'measurement')
 ds=[next(x['E8'] for x in ps if x['id']=='TEST' and x['trial']==t)-next(x['E8'] for x in ps if x['id']=='NAT' and x['trial']==t) for t in TRIALS['pilot']]
 outer=np.random.default_rng(484009000);inner=np.random.default_rng(484009001);reject=0
 for _ in range(2000):
  sample=[outer.choice(p,16) for p in pools];v=np.concatenate([inner.choice(p,(1000,16)) for p in sample],axis=1).mean(axis=1);reject+=M.interval(v.tolist())[1]<0
 z={'physical':physical,'serialized_shifts':ds,'outer_rejections':int(reject),'outer_total':2000,'estimated_power':reject/2000,'checks':{'physical':physical['median_shift']<=-.1 and interval[1]<0,'serialized':all(abs(x+.1)<1e-12 for x in ds),'planned_power':reject>=1600}}
 B.save(TOP/'POWER.json',z);B.clock('power checkpoint');return z

def pilot():
 z,ss=run('pilot',PILOT);rebuild('pilot',PILOT);p=power(ss)
 checks={'NAT_E8':z['cells']['NAT']['E8']['median'] is not None and WINDOW[0]<=z['cells']['NAT']['E8']['median']<=WINDOW[1], 'retained_S2':all(45<=z['cells'][a]['S2']['median']<=95 for a in MATCH),'physical_null_replay':True}
 rate=B.read(TOP/'PILOT_RUNTIME.json')['seconds_per_group'];remaining=B.CAP-B.clock('pilot forecast')-1200;forecast=2*rate*32
 verdict='FAILED_CONTROL' if not all(checks.values()) else 'PILOT_STOP' if not all(p['checks'].values()) else 'TIME_LIMIT' if forecast>remaining else 'PILOT_PASS'
 B.save(TOP/'PILOT_CONTROL.json',{'verdict':verdict,'checks':checks,'forecast_seconds':forecast,'remaining_science_seconds':remaining,'power_checks':p['checks']});B.clock('pilot control checkpoint')
 return verdict

def main():
 assert B.read(TOP/'PILOT_CONTROL.json')['verdict']=='PILOT_PASS';z,ss=run('main',SETTINGS);rebuild('main',SETTINGS);B.save(TOP/'VERDICT.json',{'verdict':z['verdict'],'qualifiers':z['qualifiers']});B.clock('main checkpoint')
if __name__=='__main__':
 cmd=sys.argv[1]
 if cmd=='rehearse':rehearse_extra()
 elif cmd=='freeze':freeze()
 elif cmd=='pilot':pilot()
 elif cmd=='main':main()
