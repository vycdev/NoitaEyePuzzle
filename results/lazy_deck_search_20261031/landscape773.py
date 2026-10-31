print('773_LANDSCAPE_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
import sys;from pathlib import Path;sys.path.insert(0,str(Path(__file__).resolve().parent))
from native773 import *
from plant773 import truth
from reducers773 import summarize,rstar
import statistics
clock('stage1_landscape_before')
assert read('CONTROL_STATE.json')['pass_all']
tags=[749200000,749200001]+list(range(753500000,753500006))+[749200100,749200101]+list(range(753100000,753100004))
randoms={r['tag']:r for r in read('RANDOM_FRESH.json')};summaries=read('LANDSCAPE_ROWS.json') if (ROOT/'LANDSCAPE_ROWS.json').exists() else [];legalmoves=[]
for ti,tag in enumerate(tags):
 if sum(r['tag']==tag for r in summaries)==36:continue
 pk=packet(tag);p=pk['params'];plant=truth(tag)['key'];e=Eval(pk);base=e.run(plant,cap=10000000);assert base['DL']==e.L
 for kind,kindname in [(-1,'mixed'),(0,'pair'),(1,'S'),(2,'reader')]:
  for dose in [1,2,3,4,6,8,12,16,24]:
   start=time.process_time();values=[];unavailable=0
   try:mutate(plant,p,773000773,dose,kind)
   except ValueError:
    summaries.append(dict(tag=tag,kind=kindname,dose=dose,n=0,status='IMMOBILE_NO_LEGAL_READER_NEIGHBOR'));save('LANDSCAPE_ROWS.json',summaries);continue
   path=ROOT/f'generated/landscape{tag}_{kindname}_{dose}.jsonl'
   with path.open('w') as f:
    for i in range(1000):
     seed=773300000+ti*400000+((kind+1)*9+[1,2,3,4,6,8,12,16,24].index(dose))*1000+i
     k=mutate(plant,p,seed,dose,kind);assert legal(k,p);x=e.run(k)
     row=dict(seed=seed,**{v:x[v] for v in ['D','DL','nodes','capped','exact']});values.append(row);f.write(json.dumps(row,separators=(',',':'))+'\n')
   s=dict(tag=tag,kind=kindname,dose=dose,**summarize(values),cpu=time.process_time()-start)
   s['evaluations_per_cpu_second']=1000/s['cpu'];s['random_q99']=randoms[tag]['DL_summary']['DL']['q99'];s['DL_above_random_q999']=sum(v['DL']>randoms[tag]['DL_summary']['DL']['q999'] for v in values)/1000;s['D_above_random_q999']=sum(v['D']>randoms[tag]['DL_summary']['D']['q999'] for v in values)/1000
   summaries.append(s);save('LANDSCAPE_ROWS.json',summaries)
  print('LANDSCAPE',tag,kindname,[(r['dose'],r.get('D',{}).get('median'),r.get('DL',{}).get('median')) for r in summaries if r['tag']==tag and r['kind']==kindname],flush=True)
 # Frozen A4-only slope reducer; A3 and N7 stay descriptive.
 a4=[r for r in summaries if r['tag'] in [749200000,749200001]+list(range(753500000,753500006))]
 save('SLOPE.json',dict(rstar=rstar(a4),A4_packets_completed=len({r['tag'] for r in a4})))
clock('stage1_landscape_checkpoint')
