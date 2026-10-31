print('773_PROXIMITY_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
import sys;from pathlib import Path;sys.path.insert(0,str(Path(__file__).resolve().parent))
from common773 import *
mode=sys.argv[1];clock('proximity_'+mode+'_before')
if mode=='export':
 from plant773 import truth
 from native773 import mutate,legal
 rows=[]
 for ti,tag in enumerate([749200000,749200001]+list(range(753500000,753500006))):
  p=packet(tag)['params'];k=truth(tag)['key']
  for dose in [1,2,4,8]:
   for i in range(16):
    seed=773700000+ti*10000+dose*100+i;kk=mutate(k,p,seed,dose,-1);assert legal(kk,p);rows.append(dict(tag=tag,dose=dose,i=i,seed=seed,key=kk))
 save('generated/proximity_inputs.json',rows);save('PROXIMITY_FREEZE.json',dict(rows=512,per_start_cpu_cap=.25,per_start_evaluation_cap=2000,schedule=read('SCHEDULE.json')['selected'],report_only=True,success='Full depth, tree and physical replay; source probability is not a search objective for this report-only diagnostic. Initial supplied perturbed state is evaluated first.'))
else:
 from guard773 import install
 install()
 from native773 import *
 from independent773 import replay
 from source773 import tree
 from search773 import run
 rows=[]
 for init in read('generated/proximity_inputs.json'):
  pk=packet(init['tag']);p=pk['params'];e=Eval(pk);start=time.process_time();x=e.run(init['key']);hit=None
  if x['DL']==e.L:
   kk=complete_key(init['key'],x['binding']);tx=split(x['text'],p['lengths'])
   if tree(tx)==p['prefix']:
    assert replay(kk,tx)==pk['ciphertext'];hit=dict(status='FULL_TREE',key=kk,text=tx,physical=True,tree=True,source_positive=None,cpu=time.process_time()-start,evaluations=1,best_DL=e.L)
  if hit is None:hit=run(init['tag'],init['seed']+500000,read('SCHEDULE.json')['selected'],.25,'proximity',initial=init['key'],maxeval=2000,source_check=False)
  rows.append(dict(tag=init['tag'],dose=init['dose'],i=init['i'],seed=init['seed'],phase='proximity',**{k:v for k,v in hit.items() if k not in ['tag','seed','phase']}));save('generated/proximity_rows.json',rows)
 sums=[]
 for tag in sorted({r['tag'] for r in rows}):
  for dose in [1,2,4,8]:
   rr=[r for r in rows if r['tag']==tag and r['dose']==dose];sums.append(dict(tag=tag,dose=dose,n=len(rr),successes=sum(r['status']=='FULL_TREE' for r in rr),share=sum(r['status']=='FULL_TREE' for r in rr)/len(rr)))
 pooled=[dict(dose=d,n=128,successes=sum(r['status']=='FULL_TREE' for r in rows if r['dose']==d)) for d in [1,2,4,8]]
 save('PROXIMITY_ROWS.json',sums);save('R50.json',dict(pooled=pooled,R50=max([0]+[r['dose'] for r in pooled if r['successes']>=64]),per_packet={str(t):max([0]+[r['dose'] for r in sums if r['tag']==t and r['share']>=.5]) for t in sorted({r['tag'] for r in rows})},interpretation='0 means below the smallest sampled dose1 under this frozen short budget; not a proved zero-radius basin.'))
clock('proximity_'+mode+'_checkpoint')
