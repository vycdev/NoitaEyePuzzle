"""Frozen iid/opening-conditioned exact first-death census; caps are brackets."""
from fs1182_common import *
from fs1182_solver import model_spec
from concurrent.futures import ThreadPoolExecutor,as_completed
import statistics
STAGE_END=START+dt.timedelta(seconds=6300)

# One timed child per query. Both worker slots carry case chains, never an
# unmonitored nested solver or a third numerical thread.
def query(spec,tag,cap):
 ip=G/f'inputs/{tag}.json';op=G/f'outputs/{tag}.json';write(ip,dict(spec,tag=tag,seconds=max(.05,cap-.5)));m=child('scripts/fs1182_engine.py',[ip,op],cap,tag);rr=read(op) if op.exists() else dict(status='CAPPED',seconds=m['seconds'],reason=m['reason']);
 if tag.startswith('eye_') and rr['status']=='SAT' and ('_Eye_' in tag or sum(map(len,spec.get('ct',[])))==1027):
  for w in rr.get('witnesses',[]):print('RETURNED_SAT_TEXT',tag,w['horizon'],json.dumps([''.join(ABC[a] for a in row) for row in w['plaintext']]),flush=True)
 return rr,dict(tag=tag,status=rr['status'],seconds=rr['seconds'],input=pin(ip),output=pin(op) if op.exists() else None,monitor_reason=m['reason'])

def firstdeath(name,ct,tag,deadline,fullcap=180,prefixcap=60,initial=None):
 H=sum(map(len,ct));lo=initial['exact_survival_through'] if initial else 0;hi=initial['first_death_bracket'][1] if initial else None;trace=[];caps=0;tested={x['horizon'] for x in initial.get('trace',[]) if x['status']=='CAPPED'} if initial else set();stopped=None
 # Full query first, then bisection. If a hard midpoint caps, use alternative
 # quarter-points to tighten both certified endpoints without regrading it.
 pending=[H] if hi is None else [(lo+hi)//2]
 while pending:
  rem=(deadline-dt.datetime.now(dt.timezone.utc)).total_seconds()-5
  if rem<=1:stopped='STAGE_TIME_LIMIT';break
  h=pending.pop(0)
  if h in tested or h<=lo or (hi is not None and h>=hi):continue
  tested.add(h);cap=min(fullcap if h==H else prefixcap,rem)
  rr,row=query(dict(name=name,ct=prefix(ct,h)),tag+'_'+str(h),cap);row['horizon']=h;trace.append(row)
  if rr['status']=='SAT':lo=max(lo,h)
  elif rr['status']=='UNSAT':hi=h if hi is None else min(hi,h)
  else:caps+=1
  if hi==lo+1:break
  end=H+1 if hi is None else hi
  mids=[(lo+end)//2]
  # Probe other points only when exact midpoint is capped/already tested.
  if mids[0] in tested:mids=[(3*lo+end)//4,(lo+3*end)//4]
  pending=[v for v in mids if lo<v<end and v not in tested]
  if not pending and hi is None and H not in tested:pending=[H] if hi is None else [(lo+hi)//2]
 return dict(first_death_cell=hi if hi==lo+1 else None,first_death_bracket=[lo+1,hi],exact_survival_through=lo,cap_count=caps,trace=trace,stop_reason=stopped,complete=hi==lo+1 or lo==H)

def power_one(i):
 # A source of two letters can emit at most two distinct glyphs. A third glyph
 # first appears at the declared cell, giving an independent exact Hall proof.
 death=[100,103,400,403][i];ct=[j%2 for j in range(500)];ct[death-1]=2;sp=dict(M=3,A=2,T=[[0,1]],N=[[0,0]],charts=[[0,1,2]],segments=[])
 lo=0;hi=500;trace=[]
 while hi-lo>1:
  h=(hi+lo)//2;sp['segments']=[[[g,0,-1] for g in ct[:h]]];rr,row=query(dict(native_spec=sp),f'power_{i}_{h}',10);trace.append(row|dict(horizon=h));assert rr['status'] in ('SAT','UNSAT')
  if rr['status']=='SAT':lo=h
  else:hi=h
 assert hi==death
 return dict(case=i,known_death=death,returned_death=hi,proof='All earlier cells use two glyphs with an explicit alternating witness; the new third glyph exceeds the two-coordinate reachable support.',naming_hidden=True,trace=trace)

def intervals_median(cases):
 lows=sorted(x['first_death_bracket'][0] for x in cases);ups=sorted(float('inf') if x['first_death_bracket'][1] is None else x['first_death_bracket'][1] for x in cases)
 low=(lows[3]+lows[4])/2;up=(ups[3]+ups[4])/2
 exact=low==up;label='FLEXIBLE' if low>=255 else 'RIGID' if up<255 else 'UNRESOLVED'
 return dict(median=low if exact else None,median_bracket=[low,None if math.isinf(up) else up],median_exact=exact,label=label)

def freeze():
 paths=['scripts/fs1182_native.cpp','scripts/fs1182_solver.py','scripts/fs1182_engine.py','scripts/fs1182_cp.py','scripts/fs1182_census.py','scripts/fs1182_common.py','scripts/fs1182_limit.py','scripts/fs1182_prepass.py']
 write(R/'CENSUS_FREEZE1182.json',dict(files=[pin(p) for p in paths],table_pin=pin(G/'pinned/finite_tables.json'),cases=8,iid_seeds={n:[1182630000+1000*NAMES.index(n)+i for i in range(8)] for n in NAMES},opening_seeds={n:[1182630100+1000*NAMES.index(n)+i for i in range(8)] for n in NAMES},full_cap=180,prefix_cap=60,stage_end=STAGE_END.isoformat(),label_rule='RIGID iff certified iid median upper bound<255; FLEXIBLE iff median lower bound>=255; otherwise UNRESOLVED. Exact point median reported only when endpoints coincide. >1027 is right-censored.',first_death='Row-major prefixes, all public resets preserved. A0.05s native bound pass touches everycase; it is not the paid final cap. Fast designs receive full exact bisection first. Remainingcases receive the254-cell threshold query at60s, then exact bisection/raised180sfull calls while the declaredStage2time remains. No cap becomes a death.',no_Eye=True))
 checkpoint('stage2 census freeze before fresh random strings')

def main():
 clock('stage2_start');freeze()
 with ThreadPoolExecutor(max_workers=2) as pool:power=list(pool.map(power_one,range(4)))
 write(R/'POWER1182.json',dict(status='PASS',cases=power,reachable_cap=10))
 pilot=read(R/'ENGINE_PILOT1182.json');order=sorted(NAMES,key=lambda n: next(x['255']['median_seconds'] for x in pilot['summary'] if x['name']==n));fast={x['name'] for x in pilot['summary'] if x['255']['median_seconds']<1 and x['98']['median_seconds']<1};jobs=[(n,mode,i) for n in order if n in fast for i in range(8) for mode in ('iid','opening')]+[(n,mode,i) for i in range(8) for n in order if n not in fast for mode in ('iid','opening')];rows=[]
 with ThreadPoolExecutor(max_workers=2) as pool:pre_mon=list(pool.map(lambda w:child('scripts/fs1182_prepass.py',[w],45,'census_prepass_'+str(w)),range(2)))
 pre=sum([read(G/f'outputs/census_prepass_{w}.json') for w in range(2)],[]);write(R/'CENSUS_PREPASS1182.json',dict(rows=pre,all192=True,scope='Native preprocessing only; a cap is not a final rejection or a completed60/180secondcall.'))
 def raised(n):
  initial=next(p for p in pre if (p['name'],p['mode'],p['index'])==(n,'iid',0))
  if initial['status'] in ('SAT','UNSAT'):return dict(name=n,status=initial['status'],inferred_from_native_prepass=True)
  rem=(STAGE_END-dt.datetime.now(dt.timezone.utc)).total_seconds()-5
  if rem<=1:return dict(name=n,status='CAPPED',reason='STAGE_TIME_LIMIT')
  ct=read(ROOT/initial['packet']['path'])['ciphertext'];result,meta=query(dict(name=n,ct=ct),'census_raisedfull_'+n,min(180,rem));return dict(name=n,**meta)
 with ThreadPoolExecutor(max_workers=2) as pool:raised_rows=list(pool.map(raised,order))
 write(R/'CENSUS_RAISED_FULL1182.json',dict(rows=raised_rows,full_cap=180,scope='One full-length raised-cap case per design; completed native full verdicts need no redundant query.'))
 def work(arg):
  name,mode,i=arg;seed=1182630000+1000*NAMES.index(name)+(100 if mode=='opening' else 0)+i;tag=f'census_{name}_{mode}_{i}';ct=random_packet(seed,mode=='opening');write(G/f'inputs/{tag}_packet.json',dict(ciphertext=ct,seed=seed,mode=mode))
  initial=next(p for p in pre if (p['name'],p['mode'],p['index'])==(name,mode,i))
  effective=initial['status']
  if mode=='iid' and i==0:effective=next(x['status'] for x in raised_rows if x['name']==name)
  if name in fast:rr=firstdeath(name,ct,tag,STAGE_END)
  else:
   hi=1027 if effective=='UNSAT' else None;lo=1027 if effective=='SAT' else 0;trace=[];caps=0;stop=None
   rem=(STAGE_END-dt.datetime.now(dt.timezone.utc)).total_seconds()-5
   if rem>1 and not lo:
    result,rq=query(dict(name=name,ct=prefix(ct,254)),tag+'_threshold254',min(60,rem));trace.append(rq|dict(horizon=254))
    if result['status']=='SAT':lo=254
    elif result['status']=='UNSAT':hi=254
    else:caps+=1
   elif not lo:stop='STAGE_TIME_LIMIT'
   rr=dict(first_death_cell=None,first_death_bracket=[lo+1,hi],exact_survival_through=lo,cap_count=caps,trace=trace,stop_reason=stop,complete=lo==1027,prepass=initial)
  rr.update(name=name,mode=mode,index=i,seed=seed,packet=pin(G/f'inputs/{tag}_packet.json'));write(G/f'outputs/{tag}_case.json',rr);return rr
 with ThreadPoolExecutor(max_workers=2) as pool:
  futures=[pool.submit(work,arg) for arg in jobs]
  for f in as_completed(futures):
   r=f.result();rows.append(r);write(R/'CENSUS_PROGRESS1182.json',dict(cases=[{k:v for k,v in x.items() if k!='trace'} for x in rows],completed=len(rows),total=192));print(r['name'],r['mode'],r['index'],r['first_death_bracket'],r['cap_count'],flush=True)
 # Raised full calls and bisection use only leftover Stage2time, with the same fixedcaps.
 def refine(case):
  if case['complete'] or (STAGE_END-dt.datetime.now(dt.timezone.utc)).total_seconds()<7:return case
  ct=read(ROOT/case['packet']['path'])['ciphertext'];rr=firstdeath(case['name'],ct,'refine_'+case['name']+'_'+case['mode']+'_'+str(case['index']),STAGE_END,initial=case)
  case['refinement']=rr;lo=max(case['exact_survival_through'],rr['exact_survival_through']);a,b=case['first_death_bracket'][1],rr['first_death_bracket'][1];hi=b if a is None else a if b is None else min(a,b);case.update(first_death_bracket=[lo+1,hi],exact_survival_through=lo,first_death_cell=hi if hi==lo+1 else None,complete=hi==lo+1 or lo==1027,cap_count=case['cap_count']+rr['cap_count']);return case
 with ThreadPoolExecutor(max_workers=2) as pool:rows=list(pool.map(refine,sorted(rows,key=lambda x:(x['name'] not in fast,x['first_death_bracket'][1] is None,x['cap_count']))))
 summary=[]
 for n in NAMES:
  cases=[x for x in rows if x['name']==n];iid=[x for x in cases if x['mode']=='iid'];op=[x for x in cases if x['mode']=='opening'];s=dict(name=n,**intervals_median(iid),opening=intervals_median(op),cap_count=sum(x['cap_count'] for x in cases),case_brackets=[dict(mode=x['mode'],index=x['index'],bracket=x['first_death_bracket'],cap_count=x['cap_count']) for x in sorted(cases,key=lambda x:(x['mode'],x['index']))]);summary.append(s)
  write(R/f'CENSUS_{n}_1182.json',dict(summary=s,cases=cases))
 write(R/'CENSUS1182.json',dict(summary=summary,labels_frozen=True,power='PASS',cases=192));clock('stage2_complete');checkpoint('stage2 exact census first-death intervals and flexibility labels')
if __name__=='__main__':main()
