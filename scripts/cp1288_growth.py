"""Retractable outside-support assumptions with exact TCCORE conflict cuts.

The master contains global support membership and exact-s cardinality. Each
restricted-pool UNSAT from TCCORE implies a sound disjunction: at least one
currently excluded member must enter. Add that disjunction to the master and
extract an assumption core. This avoids eagerly encoding full-deck word
channels. It is a separation solver, not a claim of native word-CNF cores.
Large cores use only cards read at a conflicting word edge; every released
assumption belongs to the returned core. No planted support is read here.
"""
from cp1288_edges import *
from cp1288_puzzle import verify
import numpy as np

def release_cards(backend,core,pools,probs,limit=8):
 n=backend.n;rs=backend.rs;edge=getattr(backend,'conflict_edge',None)
 if edge and getattr(backend,'explanation',None)is not None and getattr(backend,'failure_phase',None)=='word_edge':
  u,j,v,du,dv=edge;back=(dv>>1)|((dv&1)<<(n-1));pairs=[]
  if j in pools:
   for r in bits(du):
    for image in bits(back):
     if r==image or (r in rs and (image+1)%n==rs[j]):continue
     missing={(j,c)for c in (r,image)if c not in pools[j]}
     if missing and missing<=core:
      pairs.append((len(missing),-float(probs[j,r,image]),r,image,missing))
   chosen=set()
   for _,_,r,image,missing in sorted(pairs,key=lambda z:z[:4]):
    if len(chosen|missing)>limit:continue
    chosen|=missing
    if len(chosen)>=limit:break
   if chosen:return chosen,dict(mode='conflicting_word_edge',letter=j,source_domain=list(bits(du)),target_domain=list(bits(dv)),edge=[u,j,v],possible_missing_pairs=len(pairs))
 action=getattr(backend,'conflict_action',None)
 preferred=getattr(backend,'failure_letter',None)if getattr(backend,'explanation',None)is not None else None
 candidates=[(j,c)for j,c in core if j==preferred]or list(core)
 candidates.sort(key=lambda t:(-float(1-probs[t[0],t[1],t[1]]),t))
 return set(candidates[:limit]),dict(mode='conflict_action_or_core_fallback',preferred_letter=preferred)

def solve(p,output):
 output=Path(output);start=float(os.environ.get('TC1245_CASE_STARTED_MONO',time.monotonic()))
 os.environ['TC1245_CASE_STARTED_MONO']=str(start)
 n=p.get('n',83);a=p.get('a',27);unknown=sorted(set(range(a))-{int(j)for j in p.get('fixed_actions',{})}-{0})
 warm_meta=None
 if p.get('growth_warm'):
  from cp1288_soft import relax
  probs,warm_meta=relax(p,min(120.,p['cap']/5),seed=1254)
  np.save(str(output)+'.warm.npy',probs);prob_path=str(output)+'.warm.npy'
 else:
  prob_path=p['diagnostic_marginals'];probs=np.load(prob_path)
 rank={j:sorted(range(n),key=lambda c:(-float(1-probs[j,c,c]),c))for j in unknown}
 initial={j:set(rank[j][:min(n,p['support']+8)])for j in unknown}
 pools={j:set(v)for j,v in initial.items()};ids=IDPool();master=Solver(name='cadical195')
 members={(j,c):ids.id()for j in unknown for c in range(n)}
 for j in unknown:
  master.append_formula(CardEnc.equals([members[j,c]for c in range(n)],bound=p['support'],vpool=ids,encoding=EncType.seqcounter).clauses)
 rounds=[];keys=[];status='CAPPED';reason='TIME_LIMIT';total_conflicts=total_visits=0
 try:
  while time.monotonic()-start<p['cap']-10:
   index=len(rounds);pp=dict(p,candidate_supports={str(j):sorted(v)for j,v in pools.items()},diagnostic_marginals=prob_path)
   op=Path(str(output)+f'.round{index}.json');backend=EdgeSupportWords(pp,op);out=backend.run()
   sat=(out.get('progress')or{}).get('sat',{});prop=(out.get('progress')or{}).get('propagation',{})
   total_conflicts+=sat.get('conflicts',0);total_visits+=prop.get('arc_visits',0)
   row=dict(round=index,status=out['status'],reason=out['reason'],seconds_at_finish=time.monotonic()-start,pool_sizes={str(j):len(v)for j,v in pools.items()},pool_total=sum(map(len,pools.values())),sat_conflicts=sat.get('conflicts',0),arc_visits=prop.get('arc_visits',0),output=pin(op),released=[])
   if out['keys']:
    for key in out['keys']:verify(pp,key)
    keys=out['keys'];status='SAT';reason='INDEPENDENT_PHYSICAL_PULL_DECODER_AND_ARRAY_REPLAY';rounds.append(row);break
   if out['status']!='UNSAT':
    reason=out['reason'];rounds.append(row);break
   excluded={(j,c)for j in unknown for c in range(n)if c not in pools[j]}
   # Sound cut: UNSAT with every excluded member fixed false proves that
   # some excluded member must be true in any unrestricted legal puzzle key.
   explanation=getattr(backend,'explanation',None)
   proved=excluded if explanation is None else {(k//n,k%n)for k in bits(explanation)}
   assert proved<=excluded,('EXPLANATION_NOT_ACTIVE',proved-excluded)
   master.add_clause([members[t]for t in sorted(proved)])
   assumptions=[-members[t]for t in sorted(excluded)]
   assert not master.solve(assumptions=assumptions)
   inverse={-members[t]:t for t in excluded};core={inverse[v]for v in master.get_core()or[]}
   row.update(outside_assumptions=len(excluded),proved_cut_size=len(proved),proved_cut=sorted(map(list,proved)),assumption_core_size=len(core),assumption_core=sorted(map(list,core)),provenance=explanation is not None)
   if not core:
    status='UNSAT';reason='UNCONDITIONAL_MEMBERSHIP_MASTER_CONTRADICTION';rounds.append(row);break
   if len(core)<=8:released=core;detail=dict(mode='entire_small_assumption_core')
   else:released,detail=release_cards(backend,core,pools,probs)
   assert released and released<=core and released<=excluded
   for j,c in released:pools[j].add(c)
   row.update(released=sorted(map(list,released)),release_context=detail)
   rounds.append(row)
   write(str(output)+'.growth.progress.json',dict(utc=utc(),rounds=rounds,seconds=time.monotonic()-start))
 finally:master.delete()
 result=dict(utc=utc(),status=status,reason=reason,keys=keys,seconds=time.monotonic()-start,rounds=rounds,initial_pools={str(j):sorted(v)for j,v in initial.items()},final_pools={str(j):sorted(v)for j,v in pools.items()},total_conflicts=total_conflicts,total_arc_visits=total_visits,warm=warm_meta,master='exact-s membership SAT with sound TCCORE UNSAT separation cuts; native assumption cores on those cuts',core_threshold=8,large_core_release_limit=8,complete=status=='UNSAT')
 write(output,result);print('GROWTH',status,len(rounds),round(result['seconds'],3),flush=True);return result
if __name__=='__main__':solve(read(sys.argv[1]),sys.argv[2])
