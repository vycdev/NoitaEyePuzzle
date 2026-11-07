"""Validate sound prefilter and measure a literal-opening menu pipeline."""
from tf1172_common import *
from tf1172_prefilter import Prefilter,numeric,tables
from tf1172_sources import boundary_candidates,menu_entries,tree_check,decoy_entry
from tf1172_run import call,control

def main():
 clock('stage2_before')
 assert read(R/'REGRADE1169.json')['status']=='AGREES';books=read(R/'SOURCES1172.json')['books'];candidates,counts=boundary_candidates(books);menu,stats=menu_entries(candidates,4096,1172500001);assert menu
 write(G/'menu_development.json',dict(entries=menu,stats=stats,boundary_counts=counts))
 tick=time.monotonic();tables();table_seconds=time.monotonic()-tick
 old=ROOT/'results/marathon100_1169_20261107';gate=next(x for x in read(old/'OWNER_GATE1169.json')['rows']if x['id']=='TOFFOLI19');true_rows=[]
 for i,p in enumerate(gate['packets']):
  ans=read(p['answer']);ct=read(p['input'])['ct'];pre=Prefilter(ct).run([r[:12]for r in ans['plaintext']]);assert pre['status']=='PASS','FAILED_CONTROL: rejected historical true crib';true_rows.append(dict(kind='1169',case=i,**pre))
 timings=[];validations=[];true_times=[]
 for case in range(2):
  ans=read(G/'answers'/f'natural{case}.json');ct=ans['ciphertext'];true=[r[:12]for r in ans['plaintext']];pf=Prefilter(ct);pre=pf.run(true);assert pre['status']=='PASS','FAILED_CONTROL: rejected natural true crib';true_rows.append(dict(kind='1172',case=case,**pre))
  chosen=[e for e in menu if numeric(e['prefixes'])!=true][:32]
  rng=random.Random(1172500000+case);decoys=[]
  while len(decoys)<32:
   rows=decoy_entry(rng)
   if numeric(rows)!=true:decoys.append(dict(id=f'DevD{len(decoys):02d}',prefixes=rows))
  entries=[]
  for a,b in zip(chosen,decoys):entries.extend([a,b])
  assert len(entries)==64
  for index,e in enumerate(entries):
   crib=numeric(e['prefixes']);tick=time.monotonic();pre=pf.run(crib);pipeline_seconds=time.monotonic()-tick;full=None;spec=dict(name='TOFFOLI19',ct=ct,crib=crib,horizons=True)
   # First32per plant give64 forced independent full-solver checks, including
   # entries that the prefilter has already proved impossible.
   forced=index<32
   if forced or pre['status']=='PASS':
    if pre['status']=='PASS':
     z=control(spec,f'cost_{case}_{index}',600,900);pipeline_seconds=time.monotonic()-tick;full=z
    else:full=control(spec,f'validate_{case}_{index}',30,120)
   if full is not None:
    if pre['status']=='UNSAT'and full['status']=='SAT':raise RuntimeError('FAILED_CONTROL: prefilter false rejection')
    validations.append(dict(case=case,index=index,prefilter=pre['status'],full=full['status'],forced=forced,agrees=full['status']=='UNSAT'if pre['status']=='UNSAT'else full['status']in('SAT','UNSAT'),output=full['effective_output']))
   timings.append(dict(case=case,index=index,entry_id=e['id'],entry_hash=digest(crib),prefilter=pre,pipeline_seconds=pipeline_seconds,full_status=full['status']if full else 'SKIPPED_PROVED_UNSAT'))
   write(R/'PREFILTER_PROGRESS1172.json',dict(true= true_rows,timings=timings,validations=validations))
  tick=time.monotonic();pre=pf.run(true);full=control(dict(name='TOFFOLI19',ct=ct,crib=true,horizons=True),f'cost_{case}_true',600,900);elapsed=time.monotonic()-tick
  if full['status']=='UNSAT':raise RuntimeError('FAILED_CONTROL: true crib full solver UNSAT')
  true_times.append(dict(case=case,prefilter=pre,status=full['status'],pipeline_seconds=elapsed,output=full['effective_output']))
 seconds=sorted(x['pipeline_seconds']for x in timings);median=float(np_median(seconds));p95=seconds[math.ceil(.95*len(seconds))-1]
 # Reserve two entire600second successful/full calls,240seconds overhead,
 # and a3x p95 empirical wrong-entry planning margin for all menu/null entries.
 mean=sum(seconds)/len(seconds);cost=max(.001,3*p95,3*mean);available=3600-1200-240-128*cost;M=max(0,min(4096,len(menu),int(available/(2*cost))if available>0 else 0));M=max(1,M)if menu else 0
 forecast=(2*M+128)*cost+1200+240
 passed=all(x['agrees']for x in validations if x['forced'])and sum(x['forced']for x in validations)==64
 write(R/'PREFILTER1172.json',dict(status='PASS'if passed else 'INCOMPLETE_CAPPED_VALIDATION',true_cribs_never_rejected=true_rows,forced_full_solver_checks=64,validations=validations,wrong_entries_timed_per_plant=64,median_seconds=median,p95_seconds=p95,mean_seconds=mean,table_build_seconds=table_seconds,true_entry_times=true_times,M=M,menu_available=len(menu),full_call_cap_seconds=600,raised_control_cap_seconds=900,full_call_horizons=True,forecast_seconds=forecast,planning_cost_per_wrong_entry=cost,planning_rule='3*max(mean,p95) wrong pipeline cost plus two whole600second full-call reserves and240seconds overhead;128parent-null entries included. Empirical forecast, not a worst-case runtime theorem. Every unresolved call retains a reachable600second cap.',timings=timings,menu_source_stats=stats,boundary_counts=counts))
 write(G/'menu_selection.json',dict(entries=menu[:M],all_entries=menu,M=M))
 if M<32:write(R/'REQUEST_DRAFT_1172_READY.json',dict(status='UNSUBMITTED',name='toffcrib1172_full_menu',step=1172,workers=1,max_hours=44,purpose='Full4096entry TOFFOLI19C12 literal opening menu with equal decoys; submit only under a later explicit direction.',reason='Short-job empirical affordableM<32',menu_source=pin(G/'menu_development.json')))
 clock('stage2_complete',status='PASS'if passed else'INCOMPLETE_CAPPED_VALIDATION',M=M,median=median,p95=p95)

def np_median(x):
 n=len(x);return x[n//2]if n%2 else(x[n//2-1]+x[n//2])/2
if __name__=='__main__':main()
