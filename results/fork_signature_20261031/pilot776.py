print('776_PILOT_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from reference776 import *
from reduce776 import selected
clock('stage2_pilot_before');check=load(P/'CONTROL_CHECKLIST.json');assert all(c['status']=='DONE'for c in check.values());assert not state()['failed_control']
bb=books();pro=load(P/'PROTOCOL.json');out={};pilot=G/'pilot';pilot.mkdir(exist_ok=True)
for mi,m in enumerate(PRIMARY):
 clock('pilot_machine_before',machine=m);kk=list(rows(G/(m+'_control_keys.jsonl')));arrays=[np.zeros((40,len(menu),len(mask['runs'])),np.uint64)for mask,menu in zip(pro['masks'],pro['menus'])];draws=0;cycles=0;started=time.process_time();raw=0
 while time.process_time()-started<300:
  for ki,q in enumerate(kk):
   n=Native(q['key']);b=bb[q['book_index']]
   for maski,(mask,menu)in enumerate(zip(pro['masks'],pro['menus'])):
    c,h,_=n.census(b,mask,menu,776030000+mi*1000000+cycles*100000+ki*2+maski,128);arrays[maski][ki]+=c;raw+=128*len(menu)
  draws+=128;cycles+=1;clock('pilot_cycle',machine=m,draws_per_key=draws,cycles=cycles,cpu=time.process_time()-started)
 elapsed=time.process_time()-started;res={}
 for maski,a in enumerate(arrays):
  np.save(pilot/(m+f'_MASK{maski+1}.npy'),a);v=selected(a,pro['menus'][maski],draws,kk,776040000+mi*2+maski);res['MASK'+str(maski+1)]={k:x for k,x in v.items()if k not in ['bootstrap','key_hits','heldout_indices']}
 out[m]=dict(cpu_seconds=elapsed,trials_all_S=raw,trials_per_cpu=raw/elapsed,draws_per_key=draws,keys=40,selected=res,seconds_per_draw_per_key=elapsed/(draws*40));save('PILOT_TABLES.json',dict(status='RUNNING',machines=out));clock('pilot_machine_checkpoint',machine=m,cpu=elapsed,trials=raw)
save('PILOT_TABLES.json',dict(status='DONE',machines=out));save('STAGE2_PILOT_CHECKPOINT.json',dict(status='DONE',clock=clock('stage2_pilot_checkpoint')))
