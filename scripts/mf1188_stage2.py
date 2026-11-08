from mf1188_common import *
from mf1188_bounds import merge
from mf1188_stage1 import admit
END=START+dt.timedelta(seconds=6600)
def classify(rows):
 vals=[v['result'].get('first_death_cell') for v in rows if v['kind']=='iid'];exact=[v for v in vals if v is not None];med=statistics.median(exact) if len(exact)==8 else None
 bounds=[v['result'].get('first_death_bracket',[1,None]) for v in rows if v['kind']=='iid'];lower=statistics.median(v[0] for v in bounds);u=statistics.median(v[1] if v[1] is not None else float('inf') for v in bounds);upper=u if math.isfinite(u) else None
 label='RIGID' if upper is not None and upper<200 else 'FLEXIBLE' if lower>=250 else 'BETWEEN' if med is not None else 'UNKNOWN_CAPPED'
 return dict(label=label,exact_iid=len(exact),median=med,median_interval=[lower,upper],interval_is_certified=True)
def main():
 clock('stage2_start');engine=read(R/'DEV_LADDER1188.json')['strongest_engine'];look=read(R/'LOOKAHEAD_FREEZE1188.json')['L']
 write(R/'FLEX_FREEZE1188.json',dict(before_calls=True,probe=read(R/'PROBE_CONTROLS1188.json'),engine=engine,binary=pin(active_binary()),L=look,seeds=dict(iid=list(range(1188600000,1188600008)),opening_conditioned=list(range(1188600100,1188600108))),initial_cap=60,retry_cap=180,first_death='Budgeted row-major exponential probes plus exact monotone bisection; capped probes shrink only a computational ceiling, never a proved death upper bound. EverySATprefix is physically replayed. Caps keep brackets; no cap becomes death/survival.',budget='16x60=960s first, then up to16x180=2880s retries. Maximum3840s exceeds35min Stage2 slice; admit each retry only if full cap fits before110min. Record omitted180s retries as time-limit incomplete. Hard total/stage cap takes precedence.',labels='RIGID iff certified iid median<200; FLEXIBLE iff>=250; BETWEEN iff exactmedian200..249.5; otherwiseUNKNOWN_CAPPED.'))
 rows=[]
 for kind,base in [('iid',1188600000),('opening_conditioned',1188600100)]:
  for i in range(8):
   assert admit(1,60,f'flex_initial_{kind}_{i}',deadline=END)
   spec=dict(model=host('LP'),ct=random_packet(base+i,kind=='opening_conditioned'),lookahead=look,first_death=True);r=call(spec,60,f'flex_{kind}_{i}_initial');rows.append(dict(kind=kind,case=i,seed=base+i,result=r));write(R/'FLEXIBILITY1188.json',dict(rows=rows,summary=classify(rows) if len(rows)>=8 else None))
 # Interleave iid/conditioned retries so a stage cap does not omit one type.
 for i in range(8):
  for kind,base in [('iid',1188600000),('opening_conditioned',1188600100)]:
   v=next(v for v in rows if v['kind']==kind and v['case']==i);r=v['result']
   if r['status']=='SAT' or r.get('first_death_cell') is not None:continue
   if not admit(1,180,f'flex_retry_{kind}_{i}',deadline=END):r['retry']=dict(status='NOT_RUN_TIME_LIMIT',reason='No180s retry fits before Stage2 110min boundary.');continue
   rr=call(dict(model=host('LP'),ct=random_packet(base+i,kind=='opening_conditioned'),lookahead=look,first_death=True),180,f'flex_{kind}_{i}_retry');rr=merge(rr,r);v['result']=rr;write(R/'FLEXIBILITY1188.json',dict(rows=rows,summary=classify(rows)))
 write(R/'FLEXIBILITY1188.json',dict(rows=rows,summary=classify(rows),engine=engine,retries_missing=sum(v['result'].get('retry',{}).get('status')=='NOT_RUN_TIME_LIMIT' for v in rows)));clock('stage2_complete',summary=classify(rows));checkpoint('stage2 binary LP flexibility with certified first-death intervals')
if __name__=='__main__':main()
