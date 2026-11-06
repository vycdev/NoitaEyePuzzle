"""Exact unary-fact inversion with hidden per-letter tick variables.

No naming injection, language score, chosen source name, or plaintext is used.
An OPEN witness is a jointly consistent tick schedule and a nonempty physical
site domain per glyph, exactly the unary facts (Hall constraints are deferred).
"""
from lt1105_facts import *
from ortools.sat.python import cp_model

def build(m,ct,facts=None,assumptions=False,supplied=None,injective=False):
 facts=[(b,t) for b,row in enumerate(ct) for t in range(len(row))] if facts is None else list(facts);factset=set(facts);n=m['n'];model=cp_model.CpModel();ys=sorted({ct[b][t] for b,t in facts});positions={y:model.new_int_var(0,n-1,f'site_{y}') for y in ys};counters=[];bits=[];guards={};onehot={};observed_bybody=collections.defaultdict(list)
 for b,t in facts:observed_bybody[b].append(t)
 if injective:model.add_all_different(list(positions.values()))
 if supplied is not None:
  for y,v in positions.items():model.add(v==supplied.index(y))
 for b in range(len(ct)):
  h=max(observed_bybody[b],default=-1)+1;ks=[model.new_int_var(0,t,f'k_{b}_{t}') for t in range(h+1)];model.add(ks[0]==0);bb=[];p=charts(n,tuple(m['bank']),m['switch'],b);iv=[p.index(x) for x in range(n)];inverse_vars={}
  for t in range(h):
   bit=model.new_bool_var(f'tick_{b}_{t}');z=model.new_int_var_from_domain(cp_model.Domain.from_values(m['bank']),f'offset_{b}_{t}');
   if len(m['R'])==1:
    target=m['bank'][m['R'][0]];model.add(z==target).only_enforce_if(bit);model.add(z!=target).only_enforce_if(bit.Not())
   else:model.add_allowed_assignments([z,bit],[(x,int(a in m['R'])) for a,x in enumerate(m['bank'])])
   model.add(ks[t+1]==ks[t]+bit);bb.append(bit)
   if (b,t) not in factset:continue
   y=ct[b][t];u=positions[y]
   if t>=m['switch'] and b:
    if y not in inverse_vars:

     if y not in onehot:
      flags=[model.new_bool_var(f'at_{y}_{x}') for x in range(n)];model.add_map_domain(positions[y],flags);onehot[y]=flags
     uvar=model.new_int_var(0,n-1,f'inverse_{b}_{y}');model.add(uvar==sum(iv[x]*flag for x,flag in enumerate(onehot[y])));inverse_vars[y]=uvar
    u=inverse_vars[y]
   wrap=model.new_int_var(-2*len(ct[b])//n-2,2,f'wrap_{b}_{t}');con=model.add(u-t-ks[t]==z+n*wrap)
   if assumptions:
    guard=model.new_bool_var(f'fact_{b}_{t}');con.only_enforce_if(guard);model.add_assumption(guard);guards[guard.index]=(b,t)
  counters.append(ks);bits.append(bb)

 # Identical observed prefixes under the common early chart force identical
 # ticks. Guard the derived equality by every premise during core extraction.
 prefix={};bycoord={coord:model.get_bool_var_from_proto_index(idx) for idx,coord in guards.items()}
 for b,row in enumerate(ct):
  for t in range(min(len(bits[b]),m['switch'])):
   if any((b,u) not in factset for u in range(t+1)):break
   key=tuple(row[:t+1])
   if key in prefix:
    c,tt=prefix[key];con=model.add(bits[b][t]==bits[c][tt])
    if assumptions:con.only_enforce_if([bycoord[b,u] for u in range(t+1)]+[bycoord[c,u] for u in range(t+1)])
   else:prefix[key]=(b,t)
 ordered=[bits[b][t] for t in range(max(map(len,bits),default=0)) for b in range(len(bits)) if t<len(bits[b])]
 model.add_decision_strategy(ordered,cp_model.CHOOSE_FIRST,cp_model.SELECT_MIN_VALUE)
 model.add_decision_strategy(list(positions.values()),cp_model.CHOOSE_MIN_DOMAIN_SIZE,cp_model.SELECT_MIN_VALUE)
 return model,positions,bits,counters,guards

def solver(cap):
 s=cp_model.CpSolver();s.parameters.num_search_workers=1;s.parameters.max_time_in_seconds=cap;s.parameters.random_seed=1105;s.parameters.log_search_progress=False;s.parameters.cp_model_probing_level=0;s.parameters.symmetry_level=0;s.parameters.linearization_level=0;s.parameters.search_branching=cp_model.FIXED_SEARCH;return s

def check_schedule(m,ct,schedule,facts=None):
 # Compute exactly the unary domains of a supplied binary tick schedule.
 facts=set((b,t) for b,row in enumerate(ct) for t in range(len(row))) if facts is None else set(map(tuple,facts));domains={ct[b][t]:set(range(m['n'])) for b,t in facts}
 for b,row in enumerate(schedule):
  q=0
  for t,bit in enumerate(row):
   assert bit in [0,1]
   if (b,t) in facts:
    options={x for a,x in enumerate(sites(m,b,t,q)) if int(a in m['R'])==bit};domains[ct[b][t]].intersection_update(options)
   q+=1+bit
 return domains

def invert(m,ct,cap=10,facts=None,core=False,injective=False,hint=None):
 start=time.monotonic();model,pos,bits,counts,guards=build(m,ct,facts,assumptions=core,injective=injective)
 if hint is not None:
  for b,row in enumerate(hint.get('schedule',[])):
   for t,v in enumerate(row):
    if t<len(bits[b]):model.add_hint(bits[b][t],v)
  for y,domain in hint.get('domains',{}).items():
   if int(y) in pos and domain:model.add_hint(pos[int(y)],min(domain))
 s=solver(max(.01,cap-(time.monotonic()-start)));st=s.solve(model);status=s.status_name(st)
 out=dict(status='DEAD' if st==cp_model.INFEASIBLE else 'OPEN' if st in [cp_model.OPTIMAL,cp_model.FEASIBLE] else 'UNRESOLVED',solver_status=status,seconds=time.monotonic()-start,branches=s.num_branches,conflicts=s.num_conflicts,unary_only=not injective)
 if out['status']=='OPEN':
  schedule=[[s.value(z) for z in row] for row in bits];dd=check_schedule(m,ct,schedule,facts);assert all(dd.values());out.update(schedule=schedule,domains={str(y):sorted(v) for y,v in dd.items()})
 elif out['status']=='DEAD' and core:
  out['sufficient_core']=[list(guards[int(v)]) for v in s.sufficient_assumptions_for_infeasibility()]
 return out

def enumerate_schedules(m,ct,cap=300,limit=2**20):
 # Repeated SAT with a blocking clause on the TICK variables only. Physical
 # site choices are existentially projected, so no schedule is double-counted.
 start=time.monotonic();model,pos,bits,counts,guards=build(m,ct);flat=sum(bits,[]);witnesses=[];seen=set();status='UNRESOLVED_TIME';attempts=0
 while time.monotonic()-start<cap and len(seen)<limit:
  s=solver(max(.01,cap-(time.monotonic()-start)));st=s.solve(model);attempts+=1
  if st==cp_model.INFEASIBLE:status='COMPLETE';break
  if st not in [cp_model.OPTIMAL,cp_model.FEASIBLE]:break
  vals=tuple(s.value(v) for v in flat);assert vals not in seen;seen.add(vals);schedule=[];off=0
  for row in bits:schedule.append(list(vals[off:off+len(row)]));off+=len(row)
  assert all(check_schedule(m,ct,schedule).values())
  witnesses.append(schedule);model.add_bool_or([v.Not() if value else v for v,value in zip(flat,vals)])
 if len(seen)==limit:status='ENUMERATION_LIMIT'
 return dict(status=status,count=len(seen),count_exact=status=='COMPLETE',limit=limit,seconds=time.monotonic()-start,schedules=witnesses,projection='unique full per-body binary tick sequences; physical positions existential, no injection/Hall')
