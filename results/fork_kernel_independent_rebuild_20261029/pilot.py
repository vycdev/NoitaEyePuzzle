import itertools,json,time
from pathlib import Path
from cohorts import load,physical
from pipeline import writer,reader,predict
from rebuild import START
from oracle import sums
root=Path(__file__).resolve().parent;t=time.monotonic();groups=load();sub=[]
for study,lang in itertools.product(('229','234'),('en','fi')):sub.extend(sorted([q for q in groups if q['study']==study and q['language']==lang],key=lambda q:q['trial'])[:4])
x=[];maxerr=0.
for q in sub:
 physical(q); p=predict(q['pt'],START);s,e,n=sums(q['pt'],START);maxerr=max(maxerr,abs(p['S2']-s),abs(p['early_mass']-e));assert n==p['opportunities']
 x.append({'id':f"{q['study']}:{q['trial']}",'split':q['split'],'pt':q['pt'],'beta':START})
p=root/'generated'/'pilot_forecasts.jsonl';seal=writer(p,x,START);reader(p,{q['id']:q for q in x},seal);assert maxerr<1e-10
seconds=time.monotonic()-t
print(json.dumps({'pilot_groups':len(x),'characters':sum(sum(map(len,q['pt'])) for q in x),'oracle_max_abs':maxerr,'writer_reader':'PASS','seconds_including_loading':seconds,'estimated_full_seconds_conservative':seconds*60+1200,'forecast_method':'pilot wall time multiplied by 60 plus 1200 seconds closeout; includes loading 4 times in 16-group sample', 'pass':seconds*60+1200<10800},indent=2))
