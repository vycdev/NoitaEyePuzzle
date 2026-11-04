import sys;sys.dont_write_bytecode=True
from hy1019_batch import *

def freeze():
 clock('stage1_development_freeze');assert read(R/'CONTROLS1019.json')['status']=='PASS'
 jobs=[dict(id='gate_A27_p0',A=27,input=str(PG/'inputs/gate_A27_p0_plant.json'),answer=str(PG/'answers/gate_A27_p0.json')),dict(id='gate_A30_p0',A=30,input=str(PG/'inputs/gate_A30_p0_plant.json'),answer=str(PG/'answers/gate_A30_p0.json')),dict(id='gate_A30_p2',A=30,input=str(PG/'inputs/gate_A30_p2_plant.json'),answer=str(PG/'answers/gate_A30_p2.json')),dict(id='pilot2',A=30,input=str(PG/'inputs/pilot_packet2.json'),answer=str(PG/'answers/pilot2.json'))]
 f=dict(candidates=['P1','P2'],jobs=jobs,calls=8,selection='more exact development recoveries by600seconds; tiesP1',cap_rule='C600if selected candidate has more development recoveries by600than by300; else 300',gate_order='more development recoveries; English on a tie',shares='1:4 at both300and600seconds',development_budget='Each600second call runs120secondsANNEAL then480secondsLDS (P1) or anneal-seeded completeLDS(P2). First witness elapsed time measured; 300second count is the observed prefix of that600second development run, not a separate300second run. Gates use frozenCwith1:4shares. This distinction has no owner-gate credit.',bounded_subset='Four primary exposed hard cases consume all8paired calls. Other151ladder misses are tabulated read-only in historical table, not rerun under the8call limit.',negative_caps='UNRESOLVED_NO_TEXT, not rejection',stop='first complete physical witness; no tuning/retry',search_seeds='retain original1013packet seed (common across candidates)',h_seed='perkeyword ANNEALbest mapping; candidate site moved first if present, then unchanged language order; no state deleted')
 write(R/'DEVELOPMENT_FREEZE1019.json',f)
 table=[]
 pilot=read(PR/'PILOT1013.json')
 for r in pilot['rows']:
  if r['arm']not in[1,2]:continue
  table.append(dict(cohort='pilot',plant=r['plant'],A=r['A'],arm=r['arm'],truth=r['truth_found'],time_to_truth_seconds=None,total_seconds=r['seconds'],reason='Original census emits no witness timestamps; total runtime is not time to first truth.',counter_to_truth=r['evaluations_to_truth']if r['arm']==2 else r['nodes_to_truth']))
 for c in read(PR/'LADDER1013.json')['cells']:
  if c['rung']!=0:continue
  for r in c['calls']:
   if r['kind']=='plant':table.append(dict(cohort='151ladder',plant=r['plant'],A=c['A'],arm=c['arm'],truth=r.get('pass_owner',False),time_to_truth_wall_upper_seconds=r.get('seconds')if r.get('keys')else None,total_seconds=r.get('seconds'),status=r['status'],time_basis='first-witness-limit call wall; includes startup'))
 for c in read(PR/'GATE_RESULTS1013.json')['grades']:
  for r in c['calls']:
   if r['kind']=='plant':table.append(dict(cohort='gate',plant=r['plant'],A=c['A'],arm=c['arm'],truth=bool(r.get('keys')),time_to_truth_wall_upper_seconds=r.get('seconds')if r.get('keys')else None,total_seconds=r.get('seconds'),status=r['status']))
 write(R/'HISTORICAL_TIMES1019.json',dict(rows=table,no_imputed_censored_times=True))

def portfolio(batch,name,p,candidate,C):
 p=dict(p);p.update(limit=1,cap=C/5);out,s=batch.solve(name+'_anneal',p,2);hs=[r for r in out if r['type']=='witness'];stages=[s]
 if hs:return hs,stages,hs[0].get('seconds_at_emit',s['seconds'])
 if s['status']=='EMPTY':return [],stages,None
 p['seed_names']=[r for r in out if r['type']=='anneal_best'];p['cap']=4*C/5
 out2,t=batch.solve(name+'_lds',p,1 if candidate=='P1'else 5);stages.append(t);hs=[r for r in out2 if r['type']=='witness']
 return hs,stages,s['seconds']+hs[0].get('seconds_at_emit',t['seconds'])if hs else None

def run():
 f=read(R/'DEVELOPMENT_FREEZE1019.json');results=[];sums=[]
 for job in f['jobs']:
  with Batch(job['A'])as b:
   for candidate in f['candidates']:
    clock('development_before_call',plant=job['id'],candidate=candidate)
    assert(datetime.datetime.now(datetime.timezone.utc)-START).total_seconds()+610<4800,'stage1 time limit'
    p=read(job['input']);name=f'develop_{job["id"]}_{candidate}';hs,stages,first=portfolio(b,name,p,candidate,600);sums+=stages
    seal(f'DEVELOP_SEAL_{name}.json',stages)
    ans=read(job['answer']);truth=bool(hs)and verify(hs[0],p)==ans['text'];r=dict(plant=job['id'],A=job['A'],candidate=candidate,truth=truth,first_witness_seconds=first,recovered300=truth and first<=300,recovered600=truth and first<=600,caps=sum(s['status']=='UNKNOWN'for s in stages),stage_calls=[s['name']for s in stages]);results.append(r);write(G/'development_progress.json',results);print(canon(r),flush=True)
 counts={c:sum(r['recovered600']for r in results if r['candidate']==c)for c in f['candidates']};chosen=max(f['candidates'],key=lambda c:(counts[c],c=='P1'));rr=[r for r in results if r['candidate']==chosen];n300=sum(r['recovered300']for r in rr);n600=sum(r['recovered600']for r in rr);by={A:sum(r['recovered600']for r in rr if r['A']==A)for A in[27,30]};order=sorted([27,30],key=lambda A:(-by[A],A))
 write(R/'DEVELOPMENT1019.json',dict(rows=results,counts600=counts,selected=chosen,recovered300=n300,recovered600=n600,C=600 if n600>n300 else 300,gate_order=order,baseline_same_cases=dict(LDS=0,ANNEAL=0,qualification='Only recorded calls count; the other historical gate arm was not run. Both arms failedpilot2; recorded gate calls capped. No unrun historical recovery is invented.'),regression=False));seal('DEVELOPMENT_OUTPUT_SEAL1019.json',sums);clock('stage1_development_complete',selected=chosen,counts=counts)
if __name__=='__main__':{'freeze':freeze,'run':run}[sys.argv[1]]()
