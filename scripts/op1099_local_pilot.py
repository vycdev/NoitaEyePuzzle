"""Conditional local pruning sample with exact first two tree levels."""
from op1099_local import *

def freeze():
 assert_fallback();clock('stage2b_freeze_before');assert read(R/'LOCAL_CONTROLS1099.json')['status']=='PASS'
 rng=random.Random(1099260000);paths=[]
 while len(paths)<128:
  p=[rng.randrange(27)for _ in range(9)]
  if p not in paths:paths.append(p)
 write(R/'LOCAL_FREEZE1099.json',dict(status='FROZEN_REPORT_ONLY',before_local_pilot=True,shape9=SHAPE9,shape5=SHAPE5,lookahead=8,window9=17,window5=13,cap_seconds=1,unknown_rule='UNKNOWN passes to expansion; only proven EMPTY prunes.',branching='Chronological parity first under FIXED_SEARCH, then residual CPvariables; literal known-prefix origin collision precheck.',sample_seed=1099260000,paths=paths,design='Exactly visit all reachable prefixes at depths0,1,2. Then128uniform complete paths, testing all remaining prefixes until proven EMPTY. Same paths on both rungs and both exposed plants/strictnulls. No true-prefix injection in pruning-rate sample.',pricing='Uniform complete-path sample estimates reachable nodes and per-depth filter CPU using27^depth weights. Exact depth0..2population. Also report Wilson95%upper retained-leaf fraction and five/300second full-leaf envelopes, one parent+fournulls/two workers. This is a sampling estimate, not an exhaustive full-tree runtime bound.',draft_rule='Only an unsubmitted REQUEST_DRAFT_1099_READY if conservative95% retained-leaf plus observedfilter price is <=48hours; no gate, Eye or submission in fallback.',controls=pin(R/'LOCAL_CONTROLS1099.json'),files=[pin(ROOT/'scripts'/n)for n in ['op1099_local.py','op1099_local_solver.py','op1099_local_controls.py','op1099_local_pilot.py']]))
 clock('stage2b_frozen');checkpoint('stage2b freeze local parity pruning pilot')

def run(i):
 assert_fallback();clock('stage2b_pilot_before',case=i);f=read(R/'LOCAL_FREEZE1099.json');seals=[]
 for kind in ['plant','null']:
  x=read(G/f'inputs/pilot{i}_{kind}.json')
  for D,shape in [(9,SHAPE9),(5,SHAPE5)]:
   cache={};exact=[];samples=[];out=G/f'local/pilot{i}_{kind}_rung{D}.json'
   def check(p):
    key=tuple(p)
    if key not in cache:
     label=f'local{i}_{kind}_r{D}_'+('root'if not p else'_'.join(map(str,p)))
     cache[key]=local(x['recipe'],x['ciphertext'],p,shape,label,cap=f['cap_seconds'],lookahead=f['lookahead'])
    return cache[key]
   for d in range(3):
    for p in itertools.product(range(27),repeat=d):
     parent_ok=True
     for k in range(d):
      if check(p[:k])['status']=='EMPTY':parent_ok=False;break
     z=check(p)if parent_ok else None
     exact.append(dict(depth=d,prefix=list(p),status=z['status']if z else'ANCESTOR_EMPTY',seconds=z['seconds']if z else 0))
   for j,path in enumerate(f['paths']):
    alive=True;rows=[]
    for d in range(D+1):
     z=check(path[:d])if alive else None
     rows.append(dict(depth=d,status=z['status']if z else'ANCESTOR_EMPTY',seconds=z['seconds']if z else 0))
     if z and z['status']=='EMPTY':alive=False
    samples.append(dict(path=path[:D],rows=rows))
    write(out,dict(case=i,kind=kind,rung=D,exact=exact,samples=samples,checks=list(cache.values())))
   seals.append(dict(case=i,kind=kind,rung=D,output=pin(out),unique_checks=len(cache),seconds=sum(r['seconds']for r in cache.values())))
 write(R/f'LOCAL{i}_OUTPUT_SEAL1099.json',dict(before_grading=True,rows=seals));clock('stage2b_pilot_complete',case=i)

def upper(k,n):
 z=1.959963984540054;v=k/n
 return(v+z*z/(2*n)+z*math.sqrt(v*(1-v)/n+z*z/(4*n*n)))/(1+z*z/n)

def grade():
 assert_fallback();clock('stage2b_grade_before');results=[]
 for i in range(2):
  for z in read(R/f'LOCAL{i}_OUTPUT_SEAL1099.json')['rows']:
   assert sha(ROOT/z['output']['path'])==z['output']['sha256'];o=read(ROOT/z['output']['path']);stats=[];total=0
   for d in range(o['rung']+1):
    rr=[r for r in o['exact']if r['depth']==d]if d<=2 else[s['rows'][d]for s in o['samples']];n=len(rr);reachable=[r for r in rr if r['status']!='ANCESTOR_EMPTY'];empties=sum(r['status']=='EMPTY'for r in rr);retained=sum(r['status']in ['LOCAL_SAT','UNRESOLVED']for r in rr);scale=27**d/n;cost=scale*sum(r['seconds']for r in rr);total+=cost
    stats.append(dict(depth=d,design='exact_population'if d<=2 else'uniform_complete_path_sample',trials=n,checked=len(reachable),ancestor_pruned=n-len(reachable),EMPTY=empties,LOCAL_SAT=sum(r['status']=='LOCAL_SAT'for r in rr),capped=sum(r['status']=='UNRESOLVED'for r in rr),prune_rate_among_reached=empties/len(reachable)if reachable else None,retained_path_fraction=retained/n,retained_fraction_95upper=upper(retained,n)if d>2 else retained/n,estimated_reached_nodes=scale*len(reachable),estimated_filter_cpu_seconds=cost))
   last=stats[-1];H=27**o['rung'];ret=H*last['retained_path_fraction'];hi=H*last['retained_fraction_95upper'];counts=collections.Counter(c['status']for c in o['checks'])
   results.append(dict(case=i,kind=o['kind'],rung=o['rung'],unique_checks=len(o['checks']),counts=counts,stats=stats,filter_cpu_seconds=total,retained_leaves_point=ret,retained_leaves_95upper=hi,census5_price_cpu_seconds=total+5*ret,census5_upperleaf_cpu_seconds=total+5*hi,historical300_price_cpu_seconds=total+300*ret,historical300_upperleaf_cpu_seconds=total+300*hi,seal=z['output']))
 nine=[r for r in results if r['rung']==9];plants=[r for r in nine if r['kind']=='plant'];nulls=[r for r in nine if r['kind']=='null']
 def price(field):return(max(r[field]for r in plants)+4*max(r[field]for r in nulls))/2
 price5=price('census5_price_cpu_seconds');hi5=price('census5_upperleaf_cpu_seconds');price300=price('historical300_price_cpu_seconds');hi300=price('historical300_upperleaf_cpu_seconds')
 draft=hi300<=48*3600
 write(R/'PRICE1099.json',dict(status='REPORT_ONLY',rows=results,nine_letter_H=27**9,one_parent_four_nulls_two_worker_seconds=dict(five_second_census_point=price5,five_second_census_95upperleaf=hi5,historical300second_leaf_point=price300,historical300second_leaf_95upperleaf=hi300),pricing_is_extrapolation=True,confidence_scope='Wilson95% retained-path upper fractions conditional on128uniformpaths percase; across-depth costs and maximumcase transfer are estimates, not simultaneous coverage or a proven runtime upper bound. No zero-survivor sample becomes zero legal population by assertion.',within48hours=draft,request_draft='UNSUBMITTED_READY'if draft else'NOT_JUSTIFIED',Eye_calls=0,gate_calls=0))
 if draft:write(R/'REQUEST_DRAFT_1099_READY.json',dict(submitted=False,report_only=True,price=pin(R/'PRICE1099.json'),needs_new_direction=True))
 clock('stage2b_complete',draft=draft,price300=price300,price5=price5);checkpoint('stage2b measured sound opening pruning and nine-letter tree price')
if __name__=='__main__':
 if sys.argv[1]=='run':run(int(sys.argv[2]))
 else:globals()[sys.argv[1]]()
