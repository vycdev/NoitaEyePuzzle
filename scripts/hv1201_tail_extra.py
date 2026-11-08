"""Final300second prefix wave under the owner absorbing-tail direction."""
from hv1201_harness import *
from hv1201_model import *
from hv1201_tail import cut
if __name__=='__main__':
 clock('stage5_final_prefix_wave');cap=300
 old=read(R/'FIRST_DEATH1201.json');assert read(R/'DEATH_PROBE1201.json')['rows'][0]['status']=='SAT';assert read(R/'DEATH_PROBE1201.json')['rows'][0]['cap_each']==cap
 write(R/'FIRST_DEATH_BEFORE_EXTRA1201.json',old)
 plan=[]
 for j,b in enumerate(old['rows']):
  if b['hi']-b['lo']==1:continue
  last=b['trace'][-1]if b['trace']else None;upper=last['h']if last and last['status']=='CAPPED'else b['hi'];h=(b['lo']+upper)//2;assert h>b['lo']
  assert not any(t['h']==h and t['cap_each']>=cap for t in b['trace']);plan.append(dict(index=j,label=b['label'],h=h))
 write(R/'FINAL_PREFIX_FREEZE1201A.json',dict(parent=pin(R/'TAIL_FREEZE1201A.json'),previous_bounds=pin(R/'FIRST_DEATH_BEFORE_EXTRA1201.json'),code=pin(__file__),binary=pin(G/'old'),cap_each=cap,plan=plan,rule='Return to the certified300second probe budget for new smaller-prefix predicates after capped midpoints; every completed comparison has equalcap, no repeated predicate at a lowercap. Frozen Eye,null0,null1,null2,null3 order. Admit only before final20minutes.',remaining_seconds=remaining()))
 checkpoint('stage5 final300second smaller-prefix wave frozen before new predicates')
 packet=read(G/'inputs/Eye.json');packets=[packet.get('ct',packet.get('ciphertext'))]+[read(G/f'outputs/death_parent{i}.json')['ciphertext']for i in range(4)];rows=old['rows'];done=[]
 for z in range(0,len(plan),2):
  if remaining()<cap+1250:break
  pp=plan[z:z+2];oo=batch([(dict(config=config(),ct=cut(packets[p['index']],p['h'])),cap,'death_extra_'+str(p['index']),'old')for p in pp])
  for p,o in zip(pp,oo):
   check(o,config(),cut(packets[p['index']],p['h']));b=rows[p['index']];b['trace'].append(dict(h=p['h'],status=o['status'],seconds=o['seconds'],cap_each=cap,output=o['output'],final_wave=True));done.append(p['label'])
   if o['status']=='SAT':b['lo']=max(b['lo'],p['h'])
   elif o['status']=='UNSAT':b['hi']=min(b['hi'],p['h'])
  e=rows[0];write(R/'FIRST_DEATH1201.json',dict(status='EXACT'if all(b['hi']-b['lo']==1 for b in rows)else'INCOMPLETE_TIME_LIMIT',rows=rows,cap_each=cap,Eye_rank_interval=[1+sum(b['hi']<e['lo']+1 for b in rows[1:]),1+sum(b['lo']+1<=e['hi']for b in rows[1:])],reason='Final equal300second smaller-prefix wave; earlier capped bounds preserved.',final_wave_completed=done,remaining_seconds=remaining()))
 checkpoint('stage5 final smaller-prefix outcomes preserve censored rank')
