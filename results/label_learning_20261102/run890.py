"""Fixed two-worker staged experiment, using serialized synthetic packets only."""
from common890 import *
WALL=ROOT/'results/label_wall_20261102'

def pilot():
 c=read(D/'CONTROLS.json');assert c['passed'];clock('pilot_before',stage_cap_s=2700);tic=time.monotonic();old=[]
 old +=[r for r in read(WALL/'PILOT.json')['rows']if r['kind']=='GIBBS']
 old +=[r for r in read(WALL/'CURVE.json')['rows']if not r['pass_case']]
 assert len(old)==8 and sum(r['kind']=='GIBBS'for r in old)==4
 jobs=[];meta={r['id']:r for r in old}
 for arm in c['surviving']:
  for r in old:
   p=read(WALL/'generated/inputs'/(r['id']+'.json'));a=read(WALL/'generated/plants'/(r['plant_id']+'.json'));write(G/'inputs'/(p['id']+'.json'),p);write(G/'plants'/(a['id']+'.json'),a);jobs.append((p,a,240,arm))
 rows=run_batch(jobs);arms={}
 for r in rows:r.update(old_deepest=meta[r['id']]['deepest'],old_seconds=meta[r['id']]['seconds'])
 for arm in c['surviving']:
  rr=[r for r in rows if r['arm']==arm];g=sum(r['pass_case']for r in rr if r['kind']=='GIBBS');p=sum(r['pass_case']for r in rr if r['kind']=='PLAIN');arms[arm]=dict(gibbs_solves=g,plain_solves=p,solves=g+p,seconds=sum(r['seconds']for r in rr),passed=g>=3 or p>=2)
 passed=any(r['passed']for r in arms.values());chosen=min(c['surviving'],key=lambda arm:(-arms[arm]['solves'],arms[arm]['seconds']))if passed else None
 out=dict(passed=passed,arms=arms,rows=rows,selected_arm=chosen,selection='more complete successful solves across eight, then smaller sum case seconds; frozen before fresh plants',seconds=time.monotonic()-tic)
 assert out['seconds']<2700;write(D/'PILOT.json',out);checkpoint('pilot_complete',passed=passed,selected_arm=chosen,arms=arms)
 write(D/'FREEZE.json',dict(arm=chosen,pilot_passed=passed,case_cap_s=480,seeds=dict(GIBBS=list(range(890500000,890500004)),PLAIN=list(range(890500100,890500104))),ladder=[48,64,83],success='complete legal labels, >=98%characters, exact physical reencryption, within cap',before_fresh_plants=True,posthoc='ladder, caps and arm designs after888 diagnosis',solver_files=[pin(D/f)for f in ('LU3.cpp','native890.cpp','CDCL890.py')]))
 if not passed:write(D/'CURVE.json',dict(rows=[],complete=True,not_run='pilot power rule failed',label='LC_SAME'));csvwrite(D/'CURVE.csv',[])

def curve():
 freeze=read(D/'FREEZE.json');assert freeze['pilot_passed'];arm=freeze['arm'];clock('curve_before',stage_cap_s=6000);tic=time.monotonic()
 plants={k:[plant('curve890_'+k+str(j),freeze['seeds'][k][j],j,k)for j in range(4)]for k in ('GIBBS','PLAIN')};rows=[];stopped=set();complete=True
 for ell in (48,64,83):
  jobs=[(packet(a,ell),a,480,arm)for k in plants if k not in stopped for a in plants[k]]
  if not jobs:break
  clock('curve_L'+str(ell)+'_before',cases=len(jobs))
  worst=480*math.ceil(len(jobs)/2)
  if time.monotonic()-tic+worst>6000 or elapsed()+worst+600>14400:complete=False;break
  rr=run_batch(jobs);rows+=rr
  for k in plants:
   if k in stopped:continue
   if sum(r['pass_case']for r in rr if r['kind']==k)<3:stopped.add(k)
  write(D/'CURVE.json',dict(rows=rows,complete=False));csvwrite(D/'CURVE.csv',rows);checkpoint('curve_L'+str(ell)+'_complete',stopped=sorted(stopped),seconds=time.monotonic()-tic)
 out=dict(rows=rows,complete=complete,label=label(True,rows,complete=complete),seconds=time.monotonic()-tic,stopped=sorted(stopped))
 write(D/'CURVE.json',out);csvwrite(D/'CURVE.csv',rows);checkpoint('curve_complete',label=out['label'],seconds=out['seconds'])

def refute():
 clock('refute_before');curve=read(D/'CURVE.json');freeze=read(D/'FREEZE.json')
 if not freeze['pilot_passed']or not curve['rows']or elapsed()>12600:
  write(D/'REFUTE_SKIPPED.json',dict(reason='pilot failed or no main curve or less than30minutes remain',remaining_s=14400-elapsed()));checkpoint('refute_skipped');return
 levels=[l for l in (48,64,83)if any(sum(r['pass_case']for r in curve['rows']if r['kind']==k and r['L']==l)>=3 for k in ('GIBBS','PLAIN'))]
 if not levels:write(D/'REFUTE_SKIPPED.json',dict(reason='no rung passed3of4 for either source'));checkpoint('refute_skipped');return
 ell=max(levels);arm=freeze['arm'];tic=time.monotonic();write(D/'REFUTE_SELECTION.json',dict(L=ell,arm=arm,labels_supplied=83-ell,rule='deepest qualifying source rung; balanced fresh source positives',before_draw=True))
 plants=[plant('walk890_'+str(j),890600000+j,j,'GIBBS'if j<2 else'PLAIN','WALK')for j in range(4)]
 positives=[(packet(a,ell,'walk890_true'+str(j)),a,60,arm)for j,a in enumerate(plants)];pos=run_batch(positives)
 for r,a in zip(pos,plants):r.update(parameter=a['key']['parameter'],role='positive')
 write(D/'REFUTE_POSITIVES.json',dict(rows=pos,passed=all(r['status']=='SAT'and r['reencrypt']for r in pos)))
 if not all(r['status']=='SAT'and r['reencrypt']for r in pos):
  write(D/'REFUTE.json',dict(label='FAILED_CONTROL',L=ell,labels_supplied=83-ell,positive_rows=pos,rows=[],reason='true WALK parameter failed SAT at60s',complete=True));csvwrite(D/'REFUTE.csv',pos);checkpoint('refute_complete',label='FAILED_CONTROL',positive_sat=sum(r['status']=='SAT'for r in pos));return
 allparams=[list(q)for q in itertools.product([x for x in range(1,14)if math.gcd(x,14)==1],range(1,13),range(14),range(13))if list(q[2:])!=[0,0]];assert len(allparams)==13032
 jobs=[];meta={}
 for j,a in enumerate(plants):
  true=a['key']['parameter'];adj=[]
  for radius in (1,2):
   for dx,dy in itertools.product(range(-radius,radius+1),repeat=2):
    if max(abs(dx),abs(dy))!=radius:continue
    q=true[:2]+[(true[2]+dx)%14,(true[3]+dy)%13]
    if q[2:]!=[0,0]and q!=true and q not in adj:adj.append(q)
   if len(adj)>=8:break
  adj=adj[:8];rng=random.Random(890610000+j);randoms=[]
  while len(randoms)<8:
   q=rng.choice(allparams)
   if q!=true and q not in adj+randoms:randoms.append(q)
  for w,q in enumerate(adj+randoms):
   k=B.schedule('WALK',a['key'],0,q);assert k['swaps']!=a['key']['swaps'];p=packet(a,ell,'walk890_wrong'+str(j)+'_'+str(w),k);jobs.append((p,a,60,arm));meta[p['id']]=dict(parameter=q,true_parameter=true,role='wrong',neighbor='adjacent'if w<8 else'random')
 rows=[];complete=True
 for begin in range(0,len(jobs),2):
  if elapsed()+60+300>14400:complete=False;break
  rr=run_batch(jobs[begin:begin+2])
  for r in rr:r.update(meta[r['id']])
  rows+=rr;write(D/'REFUTE.json',dict(rows=rows,positive_rows=pos,complete=False));csvwrite(D/'REFUTE.csv',pos+rows)
 times=sorted(r['seconds']for r in rows if r['status']=='UNSAT');alltimes=sorted(r['seconds']for r in rows)
 def quant(v,q):return v[min(len(v)-1,math.ceil(q*len(v))-1)]if v else None
 out=dict(label='REFUTATION_MEASURED'if complete else'INCOMPLETE',L=ell,labels_supplied=83-ell,positive_rows=pos,rows=rows,complete=complete,refuted=len(times),n=len(rows),refuted_share=len(times)/len(rows)if rows else None,refutation_median_s=quant(times,.5),refutation_p90_s=quant(times,.9),all_attempt_median_s=quant(alltimes,.5),all_attempt_p90_s=quant(alltimes,.9),capped=sum(r['status']=='UNKNOWN'for r in rows),seconds=time.monotonic()-tic,scope='loop pricing only with83-L labels supplied, not all-unknown labels; capped trials remain unresolved')
 write(D/'REFUTE.json',out);csvwrite(D/'REFUTE.csv',pos+rows);checkpoint('refute_complete',label=out['label'],refuted=len(times),n=len(rows))
if __name__=='__main__':globals()[sys.argv[1]]()
