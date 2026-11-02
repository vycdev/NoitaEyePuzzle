"""Frozen pilot/curve/refutation controller; at most two solver children."""
from common888 import *
from concurrent.futures import ThreadPoolExecutor
def pilot():
 assert read(D/'CONTROLS.json')['passed'];clock('pilot_before',limit_s=1500);tic=time.monotonic()
 old=[r for r in read(OLD/'B_CURVE.json')['rows']if r['L']==48 and r['status']=='UNKNOWN'];jobs=[]
 for r in old:
  p=read(G/'inputs'/(r['id']+'.json'));a=read(G/'plants'/(r['plant_id']+'.json'));jobs.append((p,a,300,'LU2'))
 with ThreadPoolExecutor(max_workers=2)as pool:rows=list(pool.map(run_case,jobs))
 for r,o in zip(rows,old):r.update(old_deepest=o['deepest'],twice_deepest=r['deepest']>=2*o['deepest'],old_nodes=o['nodes'])
 passed=sum(r['pass_case']for r in rows)>=2 or sum(r['twice_deepest']for r in rows)>=3
 write(D/'PILOT.json',dict(passed=passed,rows=rows,pass_cases=sum(r['pass_case']for r in rows),double_depth_cases=sum(r['twice_deepest']for r in rows),seconds=time.monotonic()-tic))
 checkpoint('pilot_complete',passed=passed,deepest=[r['deepest']for r in rows],old_deepest=[r['old_deepest']for r in rows])
def curve():
 assert read(D/'PILOT.json')['passed'];clock('curve_before',limit_s=4800);tic=time.monotonic()
 plants={k:[plant('curve888_'+k+str(j),888500000+(0 if k=='GIBBS'else 100)+j,j,k)for j in range(4)]for k in ('GIBBS','PLAIN')}
 rows=[];stopped=set();complete=True
 for ell in (48,64,83):
  jobs=[(packet(a,ell),a,600,'LU2')for k in plants if k not in stopped for a in plants[k]]
  if not jobs:break
  if time.monotonic()-tic+600*math.ceil(len(jobs)/2)>4800 or elapsed()+600*math.ceil(len(jobs)/2)+300>14400:complete=False;break
  clock('curve_L'+str(ell)+'_before',cases=len(jobs))
  with ThreadPoolExecutor(max_workers=2)as pool:
   for r in pool.map(run_case,jobs):
    rows.append(r);write(D/'CURVE.json',dict(rows=rows,complete=False));csvwrite(D/'CURVE.csv',rows);print('CURVE',r['id'],r['status'],r['deepest'],r['seconds'],flush=True)
  for k in plants:
   if k in stopped:continue
   rr=[r for r in rows if r['kind']==k and r['L']==ell]
   if sum(r['pass_case']for r in rr)<3:stopped.add(k)
  checkpoint('curve_L'+str(ell)+'_complete',stopped=sorted(stopped),seconds=time.monotonic()-tic)
 out=dict(rows=rows,complete=complete,label=label(True,rows,complete=complete),seconds=time.monotonic()-tic)
 write(D/'CURVE.json',out);csvwrite(D/'CURVE.csv',rows);checkpoint('curve_complete',label=out['label'],seconds=out['seconds'])
def refute():
 clock('refute_before',limit_s=2400);tic=time.monotonic();pilot=read(D/'PILOT.json')
 # Fix solver choice using only the historical pilot, before fresh draws.
 old=[r for r in read(OLD/'B_CURVE.json')['rows']if r['L']==48 and r['status']=='UNKNOWN']
 arm='LU2'if (sum(r['pass_case']for r in pilot['rows']),sum(r['deepest']for r in pilot['rows']))>=(0,sum(r['deepest']for r in old))else 'LU'
 if arm=='LU':(G/'LU').write_bytes((OLD/'generated/LU').read_bytes());(G/'LU').chmod(0o755)
 write(D/'REFUTE_SELECTION.json',dict(arm=arm,rule='lexicographic completed historical failures, then sum deepest; tie LU2',before_fresh_plants=True))
 plants=[plant('walk888_'+str(j),888600000+j,j,'GIBBS'if j<2 else'PLAIN','WALK')for j in range(4)]
 positives=[(packet(a,83,'walk888_true'+str(j)),a,60,arm)for j,a in enumerate(plants)]
 with ThreadPoolExecutor(max_workers=2)as pool:positive_rows=list(pool.map(run_case,positives))
 for r,a in zip(positive_rows,plants):r.update(parameter=a['key']['parameter'],role='positive')
 write(D/'REFUTE_POSITIVES.json',dict(rows=positive_rows,passed=all(r['status']=='SAT'and r['reencrypt']for r in positive_rows)))
 if not all(r['status']=='SAT'and r['reencrypt']for r in positive_rows):
  out=dict(label='FAILED_CONTROL',arm=arm,positive_rows=positive_rows,rows=[],n=0,planned_wrong=64,reason='true WALK parameter did not reach SAT within 60s with all 83 labels unknown; wrong-parameter stage stopped',refuted=None,capped=None,loop_price=None,seconds=time.monotonic()-tic)
  write(D/'REFUTE.json',out);csvwrite(D/'REFUTE.csv',positive_rows);checkpoint('refute_complete',label=out['label'],positive_sat=sum(r['status']=='SAT'for r in positive_rows),wrong_run=0);return
 jobs=[];meta={}
 allparams=list(itertools.product([x for x in range(1,14)if math.gcd(x,14)==1],range(1,13),range(14),range(13)))
 allparams=[list(p)for p in allparams if p[2:]!=[0,0]];assert len(allparams)==13032
 for j,a in enumerate(plants):
  true=a['key']['parameter'];adj=[]
  # Eight closest distinct offset neighbors; enumerate radius rings deterministically.
  for radius in (1,2):
   for dx,dy in itertools.product(range(-radius,radius+1),repeat=2):
    if max(abs(dx),abs(dy))!=radius:continue
    q=true[:2]+[(true[2]+dx)%14,(true[3]+dy)%13]
    if q[2:]!=[0,0]and q!=true and q not in adj:adj.append(q)
   if len(adj)>=8:break
  adj=adj[:8];rng=random.Random(888610000+j);randoms=[]
  while len(randoms)<8:
   q=rng.choice(allparams)
   if q!=true and q not in adj+randoms:randoms.append(q)
  for w,q in enumerate(adj+randoms):
   k=B.schedule('WALK',a['key'],0,q);assert k['swaps']!=a['key']['swaps']
   p=packet(a,83,'walk888_wrong'+str(j)+'_'+str(w),k);jobs.append((p,a,60,arm));meta[p['id']]=dict(parameter=q,true_parameter=true,role='wrong',neighbor='offset'if w<8 else'random')
 rows=[]
 with ThreadPoolExecutor(max_workers=2)as pool:
  for r in pool.map(run_case,jobs):
   r.update(meta[r['id']]);rows.append(r);write(D/'REFUTE.json',dict(rows=rows,complete=False));csvwrite(D/'REFUTE.csv',positive_rows+rows)
 assert time.monotonic()-tic<2400
 times=sorted(r['seconds']for r in rows if r['status']=='UNSAT');capped=sum(r['status']=='UNKNOWN'for r in rows);med=times[len(times)//2]if times else None;p90=times[min(len(times)-1,math.ceil(.9*len(times))-1)]if times else None
 charged=sum(min(r['seconds'],60)for r in rows)/len(rows);loop=dict(parameters=13032,mean_charged_seconds=charged,sequential_days=charged*13032/86400,two_workers_days=charged*13032/172800,censoring='single capped pass cost only; capped candidates unresolved, no uncensored completion/refutation price')
 out=dict(label='REFUTATION_MEASURED',arm=arm,positive_rows=positive_rows,rows=rows,n=len(rows),refuted=len(times),capped=capped,refuted_share=len(times)/len(rows),capped_share=capped/len(rows),median_refutation_seconds=med,p90_refutation_seconds=p90,loop_price=loop,seconds=time.monotonic()-tic,complete=True)
 write(D/'REFUTE.json',out);checkpoint('refute_complete',refuted=len(times),capped=capped,seconds=out['seconds'])
if __name__=='__main__':globals()[sys.argv[1]]()
