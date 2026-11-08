"""Remaining A3 time on the tightest certified first-death interval.

Original census receipts remain intact. Exact additional point certificates
can tighten their bounds; a capped point is never converted into a death.
"""
from m103_1187_models import *
from m103_1187_solver import model_spec
from m103_1187_independent import encrypt as independent_encrypt
from concurrent.futures import ThreadPoolExecutor
BOUNDARY=START+dt.timedelta(seconds=5580)

def one(name,i,c):
 seed=1187640000+1000*DESIGNS.index(name)+100*int(c)+i;ct=random_packet(seed,c);tag=f'refineA3_{name}_{int(c)}_{i}';out=G/f'outputs/{tag}.json';old=G/f'outputs/a3case_{name}_{int(c)}_{i}.json';base=read(old) if old.exists() else {};lo=base.get('last_sat',0);hi=base.get('first_unsat');trace=list(base.get('trace',[]));start=time.monotonic();stop=min(time.time()+240,BOUNDARY.timestamp())
 def save():write(out,dict(name=name,seed=seed,case=i,conditioned=c,last_sat=lo,first_unsat=hi,bracket=[lo+1,hi],first_death=hi if hi is not None and hi==lo+1 else None,exact=lo==1027 or (hi is not None and hi==lo+1),trace=trace,prior_census=pin(old) if old.exists() else None,seconds=time.monotonic()-start,querycap=60,additional_case_cap=240))
 def query(h):
  nonlocal lo,hi
  if time.time()+68>stop:return False
  qtag=tag+'_'+str(h);sp=model_spec(name,prefix(ct,h));ip=G/f'inputs/{qtag}.json';op=G/f'outputs/{qtag}.json';write(ip,dict(native_spec=sp,seconds=60,tag=qtag));cr=child('scripts/m103_1187_engine.py',[ip,op],67,qtag);r=read(op) if op.exists() else dict(status='CAPPED');rr=dict(horizon=h,status=r['status'],input=pin(ip),output=pin(op) if op.exists() else None,seconds=r.get('seconds'),cap=60)
  if r['status']=='SAT':
   qq=r['q'];key=dict(sigma=[qq.index(x) for x in range(83)]);pt=[[0]*len(row) for row in prefix(ct,h)]
   for loc,txt in zip(sp['locations'],r['segments']):
    for (b,t),a in zip(loc,txt):pt[b][t]=a
   assert independent_encrypt(name,key,pt)==prefix(ct,h);wp=G/f'outputs/{qtag}_witness.json';write(wp,dict(name=name,key=key,plaintext=pt,ciphertext=prefix(ct,h),horizon=h));rr['witness']=pin(wp);lo=max(lo,h)
  elif r['status']=='UNSAT':hi=h if hi is None else min(hi,h)
  trace.append(rr);save();return True
 if lo<254 and (hi is None or hi>254):query(254)
 if hi is None and lo<1027:query(1027)
 while lo<1027 and (hi is None or hi-lo>1) and time.time()+68<stop:
  top=hi or 1027;seen={x['horizon'] for x in trace};unknown=sorted(x['horizon'] for x in trace if x['status']=='CAPPED' and lo<x['horizon']<top);mids=[(lo+top)//2]
  cuts=[lo]+unknown+[top];mids += [(a+b)//2 for a,b in sorted(zip(cuts,cuts[1:]),key=lambda p:-(p[1]-p[0]))]
  h=next((h for h in mids if lo<h<top and h not in seen),None)
  if h is None or not query(h):break
 save();return read(out)

def main():
 clock('A3_tightest_interval_refinement_before');write(R/'A3_REFINE_FREEZE1187.json',dict(name='FERMENT25',selection='Tightestcompleted iidbracket160..255 vs next129..513; earlierSOWfocuscompleted16casecensusbutunmeasurable. RemainingStage2A3timegoestothisoneclosestengine.',model=pin('scripts/m103_1187_models.py'),solver=[pin('scripts/m103_1187_engine.py'),pin('scripts/m103_1187_cp.py'),pin('scripts/m103_1187_native.cpp')],controller=pin('scripts/m103_1187_refine.py'),seeds=dict(iid=list(range(1187653000,1187653008)),opening=list(range(1187653100,1187653108))),per_point_seconds=60,additional_per_case_seconds=240,boundary=BOUNDARY.isoformat(),order='Eightiidfirst,then8openingconditioned,twoallowedslots. Probe254forstrictnegative255bar,thenfullandbisection skippingknowncaps. Originals preserved; originalcase0canbetightenedbynewexactproofs,nofreshreplicationclaim.',rule='Medianboundscomputedfromall8iideach;RIGIDiffcertifiedmedianupper<255,FLEXIBLEiffcertifiedmedianlower>=255,elseUNRESOLVED. Exactpointmedianreportedonlyifall8deathsresolved. MorethanhalfcappedpointcallsflagUNMEASURABLEseparately.'))
 checkpoint('stage2 remaining A3 time frozen on tightest FERMENT25 boundary')
 jobs=[(i,c) for c in (False,True) for i in range(8)]
 with ThreadPoolExecutor(max_workers=2) as pool:rows=list(pool.map(lambda z:one('FERMENT25',*z),jobs))
 iid=[r for r in rows if not r['conditioned']];lower=sorted(r['last_sat']+1 for r in iid);upper=sorted(r['first_unsat'] if r['first_unsat'] is not None else 1028 for r in iid);lb=(lower[3]+lower[4])/2;ub=(upper[3]+upper[4])/2;unknown_upper=upper[4]==1028;label='RIGID' if not unknown_upper and ub<255 else 'FLEXIBLE' if lb>=255 else 'UNRESOLVED';qs=[q for r in rows for q in r['trace']];exactall=all(r['exact'] for r in iid);med=(sum(sorted(r['first_death'] for r in iid)[3:5])/2) if exactall and all(r['first_death'] is not None for r in iid) else None
 write(R/'A3_REFINE1187.json',dict(name='FERMENT25',rows=rows,iid_median_bound=[lb,None if unknown_upper else ub],iid_exact_median=med,threshold_verdict=label,point_caps=sum(q['status']=='CAPPED' for q in qs),point_queries=len(qs),unmeasurable=sum(q['status']=='CAPPED' for q in qs)>len(qs)/2,first_death_exact_cases=sum(r['exact'] for r in rows),original_census_unchanged=True))
 clock('A3_tightest_interval_refinement_complete',verdict=label,median_bound=[lb,None if unknown_upper else ub]);checkpoint('stage2 additional exact FERMENT25 flexibility bounds before decoder freeze')
if __name__=='__main__':main()
