"""Fair exact prefix queries for the always-run Eye/control legality leftover."""
from fs1182_common import *
from fs1182_census import query
from concurrent.futures import ThreadPoolExecutor,as_completed

def candidate(c):
 H=sum(map(len,c['packet']));lo=c['lo'];hi=c['hi'];seen=c['tested']
 if lo==H or hi==lo+1:return None
 if hi is None and H not in seen:return H
 end=H+1 if hi is None else hi;width=end-lo
 den=2
 while den<=max(2,2*width):
  fractions=sorted(range(1,den),key=lambda j:(abs(2*j-den),j))
  for j in fractions:
   h=lo+width*j//den
   if lo<h<end and h<=H and h not in seen:return h
  den*=2
 return None

def run(jobs,deadline):
 cases=[dict(name=n,mode=mode,seed=seed,packet=packet,lo=0,hi=None,tested=set(),trace=[],cap_count=0) for n,mode,seed,packet in jobs];rounds=0
 while (deadline-dt.datetime.now(dt.timezone.utc)).total_seconds()>7:
  todo=[(i,candidate(c)) for i,c in enumerate(cases)];todo=[x for x in todo if x[1] is not None]
  if not todo:break
  rounds+=1
  def one(item):
   i,h=item;c=cases[i];rem=(deadline-dt.datetime.now(dt.timezone.utc)).total_seconds()-5
   if rem<=1:return i,h,None,None
   tag=f"eye_{c['name']}_{c['mode']}_{c['seed'] if c['seed'] is not None else 'actual'}_fair_{h}";cap=min(180 if h==1027 else 60,rem);rr,row=query(dict(name=c['name'],ct=prefix(c['packet'],h)),tag,cap);return i,h,rr,row
  with ThreadPoolExecutor(max_workers=2) as pool:
   futures=[pool.submit(one,item) for item in todo]
   for f in as_completed(futures):
    i,h,rr,row=f.result();c=cases[i]
    if rr is None:continue
    c['tested'].add(h);c['trace'].append(row|dict(horizon=h,round=rounds))
    if rr['status']=='SAT':c['lo']=max(c['lo'],h)
    elif rr['status']=='UNSAT':c['hi']=h if c['hi'] is None else min(c['hi'],h)
    else:c['cap_count']+=1
    assert c['hi'] is None or c['lo']<c['hi']
    print('RANK_PREFIX',c['name'],c['mode'],c['seed'],h,rr['status'],'bracket',[c['lo']+1,c['hi']],flush=True)
  write(R/'EYE_FAIR_PROGRESS1182.json',dict(rounds=rounds,cases=[dict(name=c['name'],mode=c['mode'],seed=c['seed'],bracket=[c['lo']+1,c['hi']],cap_count=c['cap_count'],queries=len(c['trace'])) for c in cases]))
 results=[]
 for c in cases:
  H=sum(map(len,c['packet']));lo=c['lo'];hi=c['hi'];results.append(dict(name=c['name'],mode=c['mode'],seed=c['seed'],first_death_cell=hi if hi==lo+1 else None,first_death_bracket=[lo+1,hi],exact_survival_through=lo,cap_count=c['cap_count'],trace=c['trace'],complete=hi==lo+1 or lo==H,route='EXPLICIT_FREE_NAMING_LEGALITY',stop_reason='EXACT_OR_ALL_UNTESTED_PREFIXES_EXHAUSTED' if candidate(c) is None else 'STAGE4_TIME_LIMIT'))
 return results
