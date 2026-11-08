"""Bounded original-host prefix bisection, absorbing the authorized tail."""
from hv1201_harness import *
from hv1201_model import *
def cut(ct,n):
 out=[]
 for row in ct:
  if n<=0:break
  out.append(row[:n]);n-=len(out[-1])
 return out
def main():
 clock('stage5_first_death');assert(R/'FREEZE1201A.json').exists();assert pin(G/'old')==read(R/'PINS1201.json')['binary']
 write(R/'TAIL_FREEZE1201A.json',dict(parent_freeze=pin(R/'FREEZE1201A.json'),code=pin('scripts/hv1201_tail.py'),engine=pin(G/'old'),initial_cap=300,cap_rule='Common cap>=300 per round. Escalate after capped probe/predicates when the new cap fits before final20minutes; no identical predicate repeated at the same cap. Frozen Eye,null0,null1,null2,null3 order; finish any equal-cap partial wave that fits, report unrun packets and censoring.',admission_amendment='Owner new2043 requires an absorbing tail until deadline minus20minutes. This replaces the extra self-imposed full-five-packet-wave reservation in FREEZE1201A; no model, solver, input, null seed, initial budget or verdict rule changes. Pushed before any tail Eye predicate.',null_seeds=list(range(1201300000,1201300004)),probe_rule='No full comparison until an unsupplied49cell probe returns SAT at that round cap.',rank='Ascending first-death rank;1 means earliest contradiction; unresolved intervals retain a rank range.'))
 checkpoint('stage5 tail admission freeze preserves equal caps and uses partial waves under owner new2043')
 packet=read(G/'inputs/Eye.json');ct=packet.get('ct',packet.get('ciphertext'));cap=300;probes=[]
 if remaining()<cap+1250:
  write(R/'FIRST_DEATH1201.json',dict(status='UNRUN_TIME_LIMIT',blocker='Less than300seconds plus20minute closeout reserve.'));return
 while True:
  probe=call(dict(config=config(),ct=cut(ct,49)),cap,'death_probe49_'+str(cap),'old');check(probe,config(),cut(ct,49));probes.append(dict(status=probe['status'],solved_horizon=49 if probe['status']=='SAT'else probe.get('solved_horizon',0),seconds=probe['seconds'],cap_each=cap,output=probe['output']));write(R/'DEATH_PROBE1201.json',dict(rows=probes))
  if probe['status']in('SAT','UNSAT'):break
  nextcap=min(2*cap,int(remaining()-1250))
  if nextcap<=cap:break
  cap=nextcap
 if probe['status']!='SAT':
  write(R/'FIRST_DEATH1201.json',dict(status='NOT_ADMITTED_PROBE_UNSAT'if probe['status']=='UNSAT'else'NOT_ADMITTED_PROBE_CAPPED',reason='Required49cell feasibility was not certified; UNSAT ends the probe, a cap remains unknown and cannot be increased within the remaining reserve.',probe=pin(R/'DEATH_PROBE1201.json'),remaining_seconds=remaining()));checkpoint('stage5 first-death admission probe censored');return
 packets=[ct];names=['Eye']
 for j in range(4):
  ip=G/f'inputs/death_parent{j}.json';op=G/f'outputs/death_parent{j}.json';write(ip,dict(parent=ct,seed=1201300000+j));child(['scripts/hv1201_null.py',ip,op],60,f'death_parent{j}');p=read(op);assert p['status']=='PASS';packets.append(p['ciphertext']);names.append('null'+str(j));write(R/f'DEATH_PARENT_{j}1201.json',{k:v for k,v in p.items()if k!='ciphertext'})
 bounds=[dict(label=n,lo=49 if j==0 else 0,hi=1028,trace=[])for j,n in enumerate(names)];round=0
 def save(reason):
  e=bounds[0];write(R/'FIRST_DEATH1201.json',dict(status='EXACT'if all(b['hi']-b['lo']==1 for b in bounds)else'INCOMPLETE_TIME_LIMIT',rows=bounds,cap_each=cap,reason=reason,remaining_seconds=remaining(),Eye_rank_interval=[1+sum(b['hi']<e['lo']+1 for b in bounds[1:]),1+sum(b['lo']+1<=e['hi']for b in bounds[1:])],scope='Ascending body-major first-death rank. Death=max feasible prefix+1;1028 denotes full survival. Caps leave intervals unchanged; partial waves do not produce an exact rank.'))
 save('Probe passed; comparisons not yet started.')
 while remaining()>cap+1250:
  jobs=[];indices=[]
  for j,b in enumerate(bounds):
   if b['hi']-b['lo']==1:continue
   h=1027 if not b['trace']else(b['lo']+b['hi'])//2;tried={t['h']for t in b['trace']if t['cap_each']>=cap}
   if h in tried:
    candidates=sorted((v for v in range(b['lo']+1,b['hi'])if v not in tried),key=lambda v:abs(v-h))
    if not candidates:continue
    h=candidates[0]
   indices.append(j);jobs.append((dict(config=config(),ct=cut(packets[j],h)),cap,f'death_{round}_{j}','old'))
  if not jobs:break
  finished=[]
  for z in range(0,len(jobs),2):
   if remaining()<cap+1250:break
   oo=batch(jobs[z:z+2])
   for n,o in enumerate(oo,z):
    j=indices[n];h=sum(map(len,jobs[n][0]['ct']));check(o,config(),jobs[n][0]['ct']);b=bounds[j];b['trace'].append(dict(h=h,status=o['status'],seconds=o['seconds'],cap_each=cap,output=o['output']));finished.append(o['status'])
    if o['status']=='SAT':b['lo']=max(b['lo'],h)
    elif o['status']=='UNSAT':b['hi']=min(b['hi'],h)
   save('Bisection in frozen order; equal-cap partial wave retained.')
  checkpoint(f'stage5 first-death bisection round{round} with honest censored intervals');round+=1
  if all(b['hi']-b['lo']==1 for b in bounds):break
  if 'CAPPED'in finished:
   nextcap=min(2*cap,int(remaining()-1250))
   if nextcap>cap:cap=nextcap
 save('Tail stopped at final20minute admission reserve or complete exact bounds.')
if __name__=='__main__':main()
