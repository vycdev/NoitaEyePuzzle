"""Step326 serial orchestration; original feature and learner modules unchanged."""
from common import *
from study import extract,pair,SETS
from features import BLOCKS,NAMES_FEATURES
from learn import *
import pickle

def check_inputs():
 for name in ['FEATURE_SEAL.json','INPUTS.json']:
  for q in load(name)['files']:assert pin(q['path'])==q

def generate(name,jobs,factors=False):
 clock(name+' before generation');check_inputs()
 src=G/(name+'_jobs.json');dst=G/(name+'_packets.jsonl');src.write_text(json.dumps(jobs)+'\n')
 worker='worker_factors.cjs' if factors else 'worker.cjs'
 seconds=min(3600,clock(name+' worker start')['remaining_seconds']-300)
 with (G/(name+'.log')).open('x') as f:
  subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(O/worker),str(src),str(dst),str(time.time()+seconds)],env=env(),cwd=ROOT,stdout=f,stderr=f,check=True,timeout=seconds)
 z=extract(dst,name)
 clock(name+' generation/extraction checkpoint');return z

def null_jobs(base,n,factor=None):
 return [dict(id=a,trial=t,**({'factor':factor} if factor and a=='K0-independent' else {})) for t in balanced(base,n) for a in ['K0','K0-independent']]

def metrics(data,swap=None):
 result={}
 for s in ['out','all']:
  X,y,g=pair(data,'K0','K0-independent',SETS[s])
  if swap is not None:y=y^np.array([swap[int(t)] for t in g])
  result[s]={k:nested(X,y,g,k)['AUC'] for k in ['logistic','knn']}
 return result

def summary(values):
 return {s:{k:dict(n=len(values),mean=float(np.mean(v:=[z[s][k] for z in values])),SD=float(np.std(v,ddof=1)),central95=np.quantile(v,[.025,.975]).tolist(),q95=float(np.quantile(v,.95)),q99=float(np.quantile(v,.99)),observed320_percentile=float(np.mean(np.array(v)<=.6357421875)),upper_rank_p=float((1+np.sum(np.array(v)>=.6357421875))/(len(v)+1))) for k in ['logistic','knn']} for s in ['out','all']}

def diagnosis():
 clock('Stage1 before null diagnosis')
 save('DIAGNOSIS_PLAN.json',dict(namespace=326000000,permutations=500,minimum_permutations=200,fresh_replicates=40,sizes=[32,64],factor_replicates=40,factors=['same_source','same_key'],primary='all/logistic, as320; NOISE requires both size means <=.55 and observed320 inside32 central95; all other cells descriptive',seeds='permutation326000000; independent32 base326010000+r*1000; independent64 base326060000+r*1000; same_source326110000+r*1000; same_key326160000+r*1000',observed=.6357421875,thread_limit=1,code=[pin(O/f) for f in ['v2.py','worker.cjs','worker_factors.cjs','features.py','learn.py']]))
 with (G/'pilot_features.pkl').open('rb') as f:data=pickle.load(f)
 rng=np.random.default_rng(326000000);groups=sorted(set(q['trial'] for q in data['meta']));perms=[]
 for r in range(500):
  swaps=dict(zip(groups,map(int,rng.integers(0,2,len(groups)))))
  perms.append(metrics(data,swaps))
  with (G/'permutation_progress.jsonl').open('a') as f:f.write(json.dumps(dict(replicate=r,result=perms[-1]))+'\n')
  if (r+1)%25==0:clock('Stage1 permutation '+str(r+1)+' checkpoint')
  if r>=199 and clock_remaining()<7200:break
 save('PERMUTATIONS.json',dict(n=len(perms),summary=summary(perms),values=perms))
 families={}
 for name,n,base,factor in [('independent32',32,326010000,None),('independent64',64,326060000,None),('same_source32',32,326110000,'same_source'),('same_key32',32,326160000,'same_key')]:
  vals=[]
  for r in range(40):
   d=generate(name+'_'+str(r),null_jobs(base+r*1000,n,factor),factors=bool(factor))
   for i in range(0,len(d['meta']),2):
    a,b=d['meta'][i:i+2]
    assert (a['source_hash']==b['source_hash'])==(factor=='same_source')
    assert (a['key_hash']==b['key_hash'])==(factor=='same_key')
   vals.append(metrics(d));print(json.dumps(dict(family=name,replicate=r,result=vals[-1])),flush=True)
   with (G/'replicate_progress.jsonl').open('a') as f:f.write(json.dumps(dict(family=name,replicate=r,result=vals[-1]))+'\n')
  families[name]=dict(summary=summary(vals),values=vals);save(name.upper()+'.json',families[name]);clock('Stage1 '+name+' complete checkpoint')
 a=families['independent32']['summary']['all']['logistic'];b=families['independent64']['summary']['all']['logistic']
 noise=a['mean']<=.55 and b['mean']<=.55 and a['central95'][0]<=.6357421875<=a['central95'][1]
 source=families['same_key32']['summary']['all']['logistic']['mean'];key=families['same_source32']['summary']['all']['logistic']['mean']
 driving='fresh_source' if source>key else 'fresh_key'
 save('NULL_DIAGNOSIS.json',dict(classification='NOISE' if noise else 'ARTEFACT',ambiguous=not noise and max(a['mean'],b['mean'])<=.55,primary='all/logistic',observed320=.6357421875,independent32=a,independent64=b,factor_means=dict(fresh_source_same_key=source,same_source_fresh_key=key),driving_factor=None if noise else driving,permutation=summary(perms),families={k:v['summary'] for k,v in families.items()},eye_reads=0))
 clock('Stage1 diagnosis sealed checkpoint')

def clock_remaining():
 start=load('START.json');return 12600-max((dt.datetime.now(dt.timezone.utc)-dt.datetime.fromisoformat(start['start_utc'])).total_seconds(),time.monotonic()-start['start_monotonic_estimate'])

if __name__=='__main__':globals()[sys.argv[1]]()
