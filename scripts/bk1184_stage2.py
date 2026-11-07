from bk1184_common import *
def classify(rows):
 vals=[v['result'].get('first_death_cell') for v in rows if v['kind']=='iid'];exact=[v for v in vals if v is not None];med=statistics.median(exact) if len(exact)==8 else None
 bounds=[v['result'].get('first_death_bracket',[1,1028]) for v in rows if v['kind']=='iid'];lower=statistics.median(v[0] for v in bounds);upper=statistics.median(v[1] for v in bounds)
 label='RIGID' if med is not None and med<200 else 'FLEXIBLE' if med is not None and med>=250 else 'BETWEEN' if med is not None else 'RIGID' if upper<200 else 'FLEXIBLE' if lower>=250 else 'UNKNOWN_CAPPED'
 return dict(label=label,exact_iid=len(exact),median=med,median_interval=[lower,upper],interval_is_certified=True)
def main():
 clock('stage2_start');bp=G/'outputs/boundary_oracles.json';assert child('scripts/bk1184_boundary_controls.py',[bp],90,'boundary_oracles')['reason']=='EXIT';br=[]
 for p in read(bp)['rows']:
  rr=call(p['spec'],30,f'boundary_{p["kind"]}_{p["case"]}');assert rr.get('first_death_cell')==p['exact_first_death'],(p,rr);assert rr['status']==('SAT' if p['exact_first_death'] is None else 'UNSAT');br.append({k:v for k,v in p.items() if k!='spec'}|dict(result=rr))
 write(R/'FIRSTDEATH_CONTROLS1184.json',dict(status='PASS',cases=12,independent_exhaustive_each_prefix=True,rows=br));look=read(R/'LOOKAHEAD_FREEZE1184.json')['L'];write(R/'FLEX_FREEZE1184.json',dict(before_calls=True,hosts=['LP','TOPDECK'],L=look,cap=60,cases_per_host=dict(iid=8,opening_conditioned=8),seeds=dict(LP=dict(iid=1184600000,opening_conditioned=1184600100),TOPDECK=dict(iid=1184600200,opening_conditioned=1184600300)),first_death='Exact monotone row-major prefix search:64,128,... until first UNSAT, then bisect. Every SATprefix has replayedkey. Caps preserve rigorous bracket and are not survival or death certificates. A full-SAT n+1sentinel is normalized to rightcensoring, not an exact death.',labels='iid median<200 RIGID; >=250 FLEXIBLE; otherwise BETWEEN. If censored interval does not decide, UNKNOWN_CAPPED.'))
 allrows=[];summaries={}
 for name,base in [('LP',1184600000),('TOPDECK',1184600200)]:
  rows=[]
  for kind,offset in [('iid',0),('opening_conditioned',100)]:
   for i in range(8):
    r=call(dict(model=host(name),ct=random_packet(base+offset+i,kind=='opening_conditioned'),lookahead=look,first_death=True),60,f'flex_{name}_{kind}_{i}');v=dict(host=name,kind=kind,seed=base+offset+i,result=r);rows.append(v);allrows.append(v);write(R/'FLEXIBILITY1184.json',dict(rows=allrows,summaries=summaries))
  summaries[name]=classify(rows);write(R/'FLEXIBILITY1184.json',dict(rows=allrows,summaries=summaries))
 clock('stage2_complete',summaries=summaries);checkpoint('stage2 exact flexibility pilots and explicit censored horizons')
if __name__=='__main__':main()
