"""Frozen stratified synthetic pricing; zero Eye or Eye-derived input access."""
from cn1139_runner import *

def source(e):return f"1089:{e.get('origin','UNKNOWN')}" if e['menu_step']==1089 else f"1132:{e['source']}"
def sample_indices(real,count=1000):
 groups=collections.defaultdict(list)
 for i,e in enumerate(real):groups[source(e)].append(i)
 # Proportional allocation with one representative minimum, then exact deterministic fill.
 alloc={s:max(1,len(v)*count//len(real)) for s,v in groups.items()}
 while sum(alloc.values())<count:
  s=max(groups,key=lambda s:(len(groups[s])*count/len(real)-alloc[s],s));alloc[s]+=1
 while sum(alloc.values())>count:
  s=max((s for s in groups if alloc[s]>1),key=lambda s:(alloc[s]-len(groups[s])*count/len(real),s));alloc[s]-=1
 indices=sorted(i for s,v in groups.items() for i in random.Random(1139190000+sum(map(ord,s))).sample(v,alloc[s]));assert len(indices)==count and len(set(indices))==count;return indices,alloc

def main():
 clock('stage2_price_before');power=read(R/'POWER1139.json');assert power['status'] in ['FULL_POWERED','SCREEN_POWERED'];rung=power['chosen_rung'];menus={r['kind']:read(ROOT/r['union']['path']) for r in read(R/'MENU1139.json')['rows']};indices,alloc=sample_indices(menus['real']);sample=G/'price/sample.json';write(sample,dict(indices=indices,allocation=alloc,real=[menus['real'][i] for i in indices],decoy=[menus['decoy'][i] for i in indices]));members=read(R/'MEMBERS1139.json');seal=read(R/'PILOT_INPUT_SEAL1139.json');plants=[read(ROOT/c['packet']['path'])['ciphertext'] for c in seal['cases']];nulls=[read(ROOT/c['packet']['path'])['ciphertext'] for c in seal['nulls']]
 write(R/'PRICE_CONTRACT1139.json',dict(before_calls=True,sample=pin(sample),entries_each=1000,sources=alloc,members=122,rung=rung,workers=1,parents='For each member one fresh pilot plant (member index mod4), plus all4strict pilot nulls. Synthetic only.',actual_Eye_parent_null_seeds=list(range(1122300000,1122300004)),actual_Eye_parent_nulls='Deferred untilStage4: the explicit synthetic-only rule forbids their Stage2access. No raw/cached Eye or Eye-derived packet opened. Frozen actual run will include all4requested Eye-parent nulls under exactly these caps.',runner=pin(ROOT/'scripts/cn1139_runner.py'),consumer=pin(ROOT/'scripts/cn1139_native.cpp'),binary=pin(G/'batch'),caps=dict(real=60,decoy=10,null=10,nodes=10000000),price_rule='1.5times largest per-call end-to-end mean across all member/parent batches. Full menu122*9360*2*5calls;60minutes at one worker. Largest whole-member prefix in1108familyorder first; if no whole member fits, paired entry prefix for first member. Frozen order never outcome ranked.',qualification='Empirical synthetic forecast, including block/job construction, serialization, circuit setup, packet load, process launch, parsing and output hashes; not a worst-case time guarantee. Actual Eye-parent null pricing cannot precede pushedFREEZE1139 under task input rule. The60minuteprice reserves an additional stratified1000entrieseach over all122members/fouractualnulls; selectedprefixnullcalls are reused, and only missing samplepairs are added afterprefix.'))
 checkpoint('stage2 freeze stratified price sample and synthetic-only input boundary')
 per=[];receipts=[];start=time.perf_counter();deadline=time.perf_counter()+max(.01,7200-clock('stage2_price_schedule')-90)
 for mi,m in enumerate(members):
  if time.perf_counter()>=deadline:break
  for pi,ct in enumerate([plants[mi%4],*nulls]):
   if time.perf_counter()>=deadline:break
   before=time.perf_counter();jobs=[dict(label=f'price_m{mi}_p{pi}_{kind}{ci}',crib=[r[:n] for r,n in zip(menus[kind][i]['crib'],SHAPES[rung])],seconds=60 if pi==0 and kind=='real' else 10) for kind in ['real','decoy'] for ci,i in enumerate(indices)];rows,rec=run_blocks([(m,ct,jobs)],f'price/m{mi}_p{pi}',deadline=deadline,allow_partial=True);wall=time.perf_counter()-before
   receipts.append(dict(member=m['name'],parent=pi,receipt=rec));per.append(dict(member=m['name'],family=m['family'],parent=pi,calls=len(rows),empty=sum(r['status']=='EMPTY' for r in rows),caps=sum(r['status']=='CAPPED' for r in rows),witnesses=sum(len(r['keys']) for r in rows),wall_seconds=wall,per_call_seconds=wall/len(rows) if rows else None,complete=not rec['interrupted']))
   if rec['interrupted']:break
  print('PRICE_MEMBER',mi,m['name'],round(time.perf_counter()-start,3),flush=True);write(G/'price/progress.json',dict(per_batch=per,receipts=receipts))
 bench=G/'price/benchmark.json';write(bench,dict(per_batch=per,receipts=receipts));complete=len(per)==122*5 and all(r['complete'] and r['calls']==2000 for r in per)
 if not complete:
  write(R/'WALL1139.json',dict(status='WALL1139',stage='price',failure='TIME_LIMIT: stage2two-hour checkpoint prevents completing the frozen122member stratified synthetic sample.',benchmark=pin(bench),batches=len(per),planned_batches=610,Eye_reads=0));clock('stage2_price_time_limit');checkpoint('stage2 price time limit no Eye authorization');return
 rate=1.5*max(r['per_call_seconds'] for r in per);whole=max(0,min(122,math.floor((3600/rate-122*8000)/(93600-8000))));prefix=[]
 if whole:prefix=[dict(member=m['name'],entries_each=9360) for m in members[:whole]]
 else:
  fit=max(0,min(9360,math.floor((3600/rate-122*8000)/10)))
  if fit:prefix=[dict(member=members[0]['name'],entries_each=fit)]
 if not prefix:write(R/'WALL1139.json',dict(status='WALL1139',failure='PRICE_WALL: even one paired entry cannot fit60minutes at the measured conservative rate.',Eye_reads=0));checkpoint('stage2 price wall');return
 chosen=sum(p['entries_each'] for p in prefix);extra_null_calls=sum(8*sum(i>=next((p['entries_each'] for p in prefix if p['member']==m['name']),0) for i in indices) for m in members);prefp=G/'price/prefix.json';write(prefp,prefix);remaining=[dict(member=m['name'],start_each=next((p['entries_each'] for p in prefix if p['member']==m['name']),0),stop_each=9360) for m in members];remaining=[r for r in remaining if r['start_each']<r['stop_each']];rest=G/'price/remainder.json';write(rest,remaining)
 price=dict(status='PRICED' if not remaining else 'PREFIX_PRICED',PRICED=True,rung=rung,full_calls=122*9360*10,full_forecast_seconds=122*9360*10*rate,per_call_seconds=rate,safety_factor=1.5,whole_members=whole,prefix=pin(prefp),frozen_member_entry_pairs_each=chosen,frozen_prefix_calls=chosen*10,extra_actual_null_sample_calls=extra_null_calls,actual_null_sample_calls_required=122*8000,frozen_calls=chosen*10+extra_null_calls,frozen_forecast_seconds=(chosen*10+extra_null_calls)*rate,budget_seconds=3600,benchmark=pin(bench),sample=pin(sample),sample_calls=sum(r['calls'] for r in per),sample_caps=sum(r['caps'] for r in per),sample_empty=sum(r['empty'] for r in per),sample_witnesses=sum(r['witnesses'] for r in per),actual_Eye_parent_nulls_priced=False,input_boundary='Synthetic-only until pushedStage4freeze. Requested four actual Eye-parent nulls will be generated after the sole import; measured Stage4costs are reported separately. No actual-null preflight is silently claimed.',wall_seconds=time.perf_counter()-start)
 write(R/'PRICE1139.json',price);write(R/'REQUEST_DRAFT_1139_READY.json',dict(status='NO_REMAINDER' if not remaining else 'DRAFT_ONLY_NOT_SUBMITTED',mode='SCREEN' if power['status']=='SCREEN_POWERED' else 'GATE_REQUIRED',rung=rung,remaining=pin(rest),remaining_member_entry_pairs_each=122*9360-chosen,remaining_calls=(122*9360-chosen)*10,menu=pin(R/'MENU1139.json'),members=pin(R/'MEMBERS1139.json'),consumer=pin(ROOT/'scripts/cn1139_native.cpp'),runner=pin(ROOT/'scripts/cn1139_runner.py'),price=pin(R/'PRICE1139.json'),queue='Lane3request draft only. No long-job, queue namespace, scheduler or other process was touched.'))
 clock('stage2_price_complete',whole_members=whole,entries_each=chosen,calls=chosen*10+extra_null_calls,forecast=price['frozen_forecast_seconds']);checkpoint('stage2 union price whole-member prefix and unsubmitted remainder draft')
if __name__=='__main__':main()
