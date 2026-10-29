from common import *
import solver_v3 as S
S.install()
from main_v2 import *

def replicate(name,base):
 started=time.monotonic();clock(name+' before size-matched null')
 data=generate(name,null_jobs(base,128)+null_jobs(base+500,64))
 trials=set(balanced(base,128));mask=np.array([q['trial'] in trials for q in data['meta']])
 result={s:{} for s in ['out','all']}
 for s in result:
  X,y,g=pair(data,'K0','K0-independent',SETS[s]);assert len(mask)==len(X)
  for kind in ['logistic','knn']:
   S.context(stage='null',replicate=name,feature_set=s,learner=kind)
   param,errors=tune(X[mask],y[mask],g[mask],kind)
   m=(fit_log if kind=='logistic' else fit_knn)(X[mask],y[mask],param)
   result[s][kind]=auc(y[~mask],predict(m,X[~mask]))
 return dict(name=name,base=base,result=result,seconds=time.monotonic()-started)

def pilot():
 clock('Stage1 before two-replicate runtime pilot')
 vals=[replicate('pilot_null_'+str(r),346000000+1000*r) for r in range(2)]
 timing=max(q['seconds'] for q in vals);remaining=clock('Stage1 pilot complete checkpoint')['remaining_seconds']
 N=min(127,int((remaining-2400)//timing))
 passed=N>=120
 save('RUNTIME_PILOT.json',dict(replicates=vals,maximum_replicate_seconds=timing,remaining_seconds=remaining,reserve_seconds=2400,forecast_127_seconds=127*timing,selected_count=N if passed else 0,minimum=120,status='PASS' if passed else 'RUNTIME_STOP',before_any_main_null_draw=True,main_null_namespace=346100000))
 clock('Stage1 runtime choice sealed checkpoint')

def main():
 clock('Stage2 before fresh null replicates')
 plan=load('RUNTIME_PILOT.json');assert plan['status']=='PASS'
 assert load('SOLVER_EQUIVALENCE.json')['passed_cells']==237
 vals=[];timings=[]
 for r in range(plan['selected_count']):
  z=replicate('main_null_'+str(r),346100000+1000*r);vals.append(z['result']);timings.append(z['seconds'])
  with (G/'main_null_progress.jsonl').open('a') as f:f.write(json.dumps(dict(replicate=r,**z))+'\n')
  clock('Stage2 null '+str(r+1)+' checkpoint')
 save('MAIN_NULL.json',dict(n=len(vals),training_groups=128,test_groups=64,values=vals,summary=summary(vals),namespace=346100000,seconds=timings,selection_plan=pin(O/'RUNTIME_PILOT.json')))
 clock('Stage2 null complete checkpoint')

if __name__=='__main__':globals()[sys.argv[1]]()
