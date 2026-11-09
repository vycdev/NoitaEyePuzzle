"""Exact one-cell release oracle with sound root-core orientation pruning.

No language objective or planted answer enters the oracle. Every returned
upper bound is a complete legal host witness; root contradictions supply only
sound lower bounds. This is separate from the frozen first release pilot.
"""
from s3c1230_release import *
from s3c1230_root import key_s3
ES=[(e['source'],e['target'])for e in PROV]
def support(rec,ct,pool):
 if 'base'in rec:return set()
 why=rec['reason']
 if why=='CLAUSE_PAIR_GLYPH_CONFLICT':ids=set(rec['edges'])
 elif why=='SELF_GLYPH_EQUALITY':ids={j for j,(a,b)in enumerate(ES)if ct[a[0]][a[1]]==ct[b[0]][b[1]]==rec['glyph']}
 elif why=='ARC_EMPTY_DOMAIN':
  ids={j for j,(a,b)in enumerate(ES)if ct[a[0]][a[1]]==ct[b[0]][b[1]]}
  ids.update(rec['edges'])
  for s in rec.get('trace',[])or[]:ids.update(s['edges'])
 else:ids=set(range(len(ES)))
 return {tuple(PROV[j]['target'])for j in ids if PROV[j]['kind']=='copy'and tuple(PROV[j]['target'])in pool}
def retained(c):return [(e['source'],e['target'])for e in PROV if not(e['kind']=='copy'and tuple(e['target'])==c)]
def solve_pruned(spec,cap):
 assert spec.get('max_cost')==1
 tick=time.monotonic();d=spec['host'];keys=spec.get('keys',d['orientation_keys']);pool=set(map(tuple,spec['pool']));zeros=[];base=[];attempts=[];best=None
 def done(status,lower,upper=None,exact=None):return dict(status=status,lower=lower,upper=upper,k_min=exact,witness=best,seconds=time.monotonic()-tick,attempts=attempts,zero_root_proofs=zeros,algorithm='Exact one-cell support pruning + original full-host CP with sound conditional image-domain restrictions.')
 for k in keys:
  if time.monotonic()-tick>=cap:return done('UNKNOWN',0)
  rr,dd=key_s3(d,k,spec['ct'],ES,True);zeros.append(dict(key=k,**rr));base.append((k,rr,dd))
 zero_rejected=all(r['status']=='REJECTS'for k,r,dd in base)
 global_lb=1 if zero_rejected else 0;complete=True;key_lb={k:(1 if rr['status']=='REJECTS'else 0)for k,rr,dd in base}
 for k,rr,dd in base:
  if time.monotonic()-tick>=cap:complete=False;break
  candidates=None;domains={}
  if rr['status']=='REJECTS':
   cc=support(rr,spec['ct'],pool)
   if not cc:key_lb[k]=2;attempts.append(dict(key=k,status='ROOT_IMPOSSIBLE_EVEN_ONE_RELEASE',support=[]));continue
   candidates=[];local_complete=True
   for c in sorted(cc):
    if time.monotonic()-tick>=cap:complete=False;local_complete=False;break
    r,dom=key_s3(d,k,spec['ct'],retained(c),False)
    if r['status']=='SURVIVES':candidates.append(c);domains[c]=dom
   if not local_complete:break
   if not candidates:key_lb[k]=2;attempts.append(dict(key=k,status='ALL_ONE_CELL_ROOTS_REJECT',support=sorted(cc)));continue
  built,br=construct_release(spec,k)
  if built is None:key_lb[k]=2;attempts.append(dict(key=k,status='BASE_ROOT_UNSAT'));continue
  m,xs,aa,v=built
  if candidates is not None:
   m.add(sum(v[c]for c in candidates)==1)
   for c,z in v.items():
    if c not in domains:m.add(z==0)
   for c,dom in domains.items():
    for g,bits in dom.items():m.add_allowed_assignments([xs[g]],[[x]for x in range(83)if bits>>x&1]).only_enforce_if(v[c])
  else:
   iszero=m.new_bool_var('no_release');m.add(sum(v.values())==0).only_enforce_if(iszero);m.add(sum(v.values())==1).only_enforce_if(~iszero)
   for g,bits in dd.items():m.add_allowed_assignments([xs[g]],[[x]for x in range(83)if bits>>x&1]).only_enforce_if(iszero)
  remaining=cap-(time.monotonic()-tick)
  if remaining<=.02:complete=False;break
  s=cp_model.CpSolver();s.parameters.num_search_workers=1;s.parameters.random_seed=1230;s.parameters.max_time_in_seconds=remaining/max(1,len(base)-len(attempts));st=s.solve(m);attempts.append(dict(key=k,status=s.status_name(st),candidate_cells=candidates,seconds=s.wall_time,lower=math.ceil(s.best_objective_bound-1e-6),branches=s.num_branches,conflicts=s.num_conflicts))
  key_lb[k]=2 if st==cp_model.INFEASIBLE else max(key_lb[k],math.ceil(s.best_objective_bound-1e-6))
  if st in (cp_model.FEASIBLE,cp_model.OPTIMAL):
   inv=[s.value(x)for x in xs];sigma=[inv.index(x)for x in range(83)];pt=[[s.value(a)for a in row]for row in aa];V=sorted(c for c,z in v.items()if s.value(z));assert valid_ties(pt,V)and encode(d,k,sigma,pt)==spec['ct'];w=dict(key=k,sigma=sigma,plaintext=pt,V=V,cost=len(V),exact_reencryption=True)
   if best is None or w['cost']<best['cost']:best=w
   if not V:return done('OPTIMAL',0,0,0)
   if zero_rejected:return done('OPTIMAL',1,1,1)
  if st not in (cp_model.OPTIMAL,cp_model.INFEASIBLE):complete=False
 if best:
  lb=min(key_lb.values())
  if lb==best['cost']:return done('OPTIMAL',lb,best['cost'],best['cost'])
  return done('UNKNOWN',lb,best['cost'])
 if complete:return done('NO_SOLUTION_AT_COST_CAP',2)
 return done('UNKNOWN',global_lb)
if __name__=='__main__':write(sys.argv[2],solve_pruned(read(sys.argv[1]),float(sys.argv[3])))
