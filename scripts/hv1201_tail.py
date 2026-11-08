from hv1201_harness import *
from hv1201_model import *
def cut(ct,n):
 out=[]
 for row in ct:
  if n<=0:break
  out.append(row[:n]);n-=len(out[-1])
 return out
def main():
 clock('stage5_first_death');assert(R/'FREEZE1201A.json').exists();packet=read(G/'inputs/Eye.json');ct=packet.get('ct',packet.get('ciphertext'));cap=300
 if remaining()<cap+1250:
  write(R/'FIRST_DEATH1201.json',dict(status='UNRUN_TIME_LIMIT',blocker='Less than300seconds plus20minute closeout reserve.'));return
 probes=[]
 while True:
  probe=call(dict(config=config(),ct=cut(ct,49)),cap,'death_probe49_'+str(cap),'old');check(probe,config(),cut(ct,49));probes.append(dict(status=probe['status'],solved_horizon=49 if probe['status']=='SAT'else probe.get('solved_horizon',0),seconds=probe['seconds'],cap_each=cap,output=probe['output']));write(R/'DEATH_PROBE1201.json',dict(rows=probes))
  if probe['status']=='SAT'or remaining()<8*cap+1300:break
  cap*=2
 if probe['status']!='SAT':
  write(R/'FIRST_DEATH1201.json',dict(status='NOT_ADMITTED_PROBE_CAPPED',reason='Required49cell certification did not finish at300second batch cap; no frontier batch launched.',probe=pin(R/'DEATH_PROBE1201.json')));checkpoint('stage5 first-death probe boundary');return
 packets=[ct];names=['Eye']
 for j in range(4):
  ip=G/f'inputs/death_parent{j}.json';op=G/f'outputs/death_parent{j}.json';write(ip,dict(parent=ct,seed=1201300000+j));child(['scripts/hv1201_null.py',ip,op],60,f'death_parent{j}');p=read(op);assert p['status']=='PASS';packets.append(p['ciphertext']);names.append('null'+str(j));write(R/f'DEATH_PARENT_{j}1201.json',{k:v for k,v in p.items()if k!='ciphertext'})
 # Bisection predicates are independent full legality calls under the original binary.
 bounds=[dict(label=n,lo=49 if j==0 else 0,hi=1028,trace=[])for j,n in enumerate(names)];round=0
 write(R/'FIRST_DEATH1201.json',dict(status='UNRUN_FULL_BATCH_TIME_LIMIT',rows=bounds,cap_each=cap,Eye_rank_interval=[1,5],reason='49cell probe certified; full five-packet equal-cap wave must fit before final20minutes.'))
 while remaining()>3*cap+1250:
  jobs=[]
  for j,b in enumerate(bounds):
   h=1027 if round==0 else (b['lo']+b['hi'])//2
   tried={t['h']for t in b['trace']if t['cap_each']==cap}
   if h in tried:
    candidates=sorted((v for v in range(b['lo']+1,b['hi'])if v not in tried),key=lambda v:abs(v-h))
    if candidates:h=candidates[0]
   jobs.append((dict(config=config(),ct=cut(packets[j],h)),cap,f'death_{round}_{j}','old'))
  for z in range(0,5,2):
   oo=batch(jobs[z:z+2])
   for j,o in enumerate(oo,z):
    h=sum(map(len,jobs[j][0]['ct']));check(o,config(),jobs[j][0]['ct']);b=bounds[j];b['trace'].append(dict(h=h,status=o['status'],seconds=o['seconds'],cap_each=cap,output=o['output']))
    if o['status']=='SAT':b['lo']=max(b['lo'],h)
    elif o['status']=='UNSAT':b['hi']=min(b['hi'],h)
   write(R/'FIRST_DEATH1201.json',dict(status='EXACT'if all(b['hi']-b['lo']==1 for b in bounds)else'INCOMPLETE_TIME_LIMIT',rows=bounds,cap_each=cap,Eye_rank_interval=[1+sum(b['hi']<bounds[0]['lo']+1 for b in bounds[1:]),1+sum(b['lo']+1<=bounds[0]['hi']for b in bounds[1:])],scope='Death=maximum feasible body-major prefix+1. Caps retain interval; no exact rank under unresolved censoring.'))
  checkpoint(f'stage5 exact first-death bisection round{round} with censored intervals');round+=1
  if all(b['hi']-b['lo']==1 for b in bounds):break
  # Repeat unchanged predicates only at a strictly larger common cap.
  if all(b['trace'][-1]['status']=='CAPPED'for b in bounds):
   if remaining()<6*cap+1250:break
   cap*=2
if __name__=='__main__':main()
