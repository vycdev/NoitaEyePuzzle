"""Conditional fallback: exact truncated swap circuit with parity-first branching."""
from op1099_models import *
from ortools.sat.python import cp_model
CAP=300;LIMIT=65536

def local_solve(m,ct,label,cap=CAP,limit=LIMIT,supplied=None,given_classmap=None,crib=None,first=True):
 clock('call_before',label=label,cap=cap,engine='opening_local_parity_first');tick=time.monotonic();n=m['n'];A=m['A'];K=len(m['actions']);unknown=m['rule']=='unknown'and given_classmap is None;hm=classes(m)if given_classmap is None else given_classmap
 # Persist the same literal public-action input format for independent replay.
 packet=f'{n} {A} {K} {int(unknown)}\n'+' '.join(map(str,m['bank']))+'\n'+' '.join(map(str,hm))+'\n'+'\n'.join(' '.join(map(str,r))for r in m['actions'])+'\n'+str(len(ct))+'\n'+'\n'.join(str(len(r))+' '+' '.join(map(str,r))for r in ct)+'\n'+('0\n'if supplied is None else'1\n'+' '.join(map(str,[supplied.index(g)for g in range(n)]))+'\n');ip=G/f'inputs/call_{label}.txt';op=G/f'outputs/call_{label}.json';ip.write_text(packet);write(G/f'inputs/crib_{label}.json',dict(crib=crib,first=first,recipe=m,supplied=supplied,given_classmap=given_classmap))
 model=cp_model.CpModel();initial=[model.NewIntVar(0,n-1,f'D{x}')for x in range(n)];model.AddAllDifferent(initial)
 if supplied is not None:
  for x,y in enumerate(supplied):model.Add(initial[x]==y)
 H=[model.NewBoolVar(f'h{a}')for a in range(A)]if unknown else None
 parity_vars=[]
 trie=[dict(parent=-1,g=-1,depth=0,ch={})];body_nodes=[]
 for row in ct:
  node=0;path=[]
  for g in row:
   if g not in trie[node]['ch']:
    child=len(trie);trie[node]['ch'][g]=child;trie.append(dict(parent=node,g=g,depth=trie[node]['depth']+1,ch={}))
   node=trie[node]['ch'][g];path.append(node)
  body_nodes.append(path)
 # tau_c = U_c C^-1. E_t = D_t C^-t changes by C^t tau_c C^-t.
 taus=[[U[(x-1)%n]for x in range(n)]for U in m['actions']];changed=sorted({x for tau in taus for x in range(n)if tau[x]!=x});after={0:initial};letters={};event_count=0;event_vars=[]
 for node in range(1,len(trie)):
  info=trie[node];t=info['depth']-1;deck=after[info['parent']];a=model.NewIntVar(0,A-1,f'a{node}');letters[node]=a;model.AddElement(a,[deck[(x+t)%n]for x in m['bank']],info['g'])
  if crib is not None:
   for bi,path in enumerate(body_nodes):
    if t<len(crib[bi]) and path[t]==node:model.Add(a==crib[bi][t])
  if not info['ch']:continue
  if K==2:
   p=model.NewBoolVar(f'p{node}');parity_vars.append(p)
   if unknown:model.AddElement(a,H,p)
   else:model.AddAllowedAssignments([a,p],[(v,hm[v])for v in range(A)])
   cond=[p.Not(),p]
  else:
   cond=[model.NewBoolVar(f'c{node}_{c}')for c in range(K)];model.AddExactlyOne(cond)
   model.AddAllowedAssignments([a,*cond],[(v,*[int(hm[v]==c)for c in range(K)])for v in range(A)])
  new=deck.copy()
  for x in changed:
   site=(x+t)%n;z=model.NewIntVar(0,n-1,f'E{node}_{site}');new[site]=z
   for c,tau in enumerate(taus):model.Add(z==deck[(tau[x]+t)%n]).OnlyEnforceIf(cond[c])
   event_count+=1;event_vars.append(z)
  after[node]=new
 if parity_vars:model.AddDecisionStrategy(parity_vars,cp_model.CHOOSE_FIRST,cp_model.SELECT_MIN_VALUE)
 model.AddDecisionStrategy(initial+list(letters.values())+event_vars+(H if H is not None else []),cp_model.CHOOSE_FIRST,cp_model.SELECT_MIN_VALUE)
 witnesses=[];status='UNRESOLVED_TIME';branches=conflicts=rounds=0;last_status=None
 ordered=[letters[v]for v in range(1,len(trie))]
 while time.monotonic()-tick<cap:
  solver=cp_model.CpSolver();solver.parameters.num_search_workers=1;solver.parameters.search_branching=cp_model.FIXED_SEARCH;solver.parameters.max_time_in_seconds=max(.001,cap-(time.monotonic()-tick));solver.parameters.random_seed=1086000000;solver.parameters.log_search_progress=False;solver.parameters.fill_tightened_domains_in_response=True
  st=solver.Solve(model);rounds+=1;branches+=solver.NumBranches();conflicts+=solver.NumConflicts();last_status=solver.StatusName(st)
  if st==cp_model.INFEASIBLE:status='COMPLETE';break
  if st not in [cp_model.OPTIMAL,cp_model.FEASIBLE]:break
  text=[[solver.Value(letters[v])for v in row]for row in body_nodes];naming=[solver.Value(v)for v in initial];h=[solver.Value(v)for v in H]if unknown else hm.copy();w=dict(naming=naming,classmap=h,text=text)
  assert encode(m,text,naming,h)==ct
  if len(witnesses)>=limit:status='UNRESOLVED_STORAGE';break
  witnesses.append(w)
  if first:status='SAT';break
  model.AddForbiddenAssignments(ordered,[[solver.Value(v)for v in ordered]])
 tight={}
 if rounds:
  for v in solver.ResponseProto().tightened_variables:
   size=sum(v.domain[i+1]-v.domain[i]+1 for i in range(0,len(v.domain),2));kind='initial' if v.name.startswith('D') else 'letters' if v.name.startswith('a') else 'swap';tight.setdefault(kind,collections.Counter())[size]+=1
 out=dict(crib_lengths=None if crib is None else list(map(len,crib)),first_witness=first,tightened_domain_histograms={k:dict(v)for k,v in tight.items()},status=status,nodes=branches,conflicts=conflicts,solve_rounds=rounds,last_cp_status=last_status,action_leaves=len(witnesses),position_matchings=len(witnesses),max_processed_trie_nodes=None,max_singleton_names=None,max_branch_depth=None,trie_nodes=len(trie)-1,observed_glyphs=len(set(sum(ct,[]))),seconds=time.monotonic()-tick,swap_variables=event_count,initial_naming_variables=n,source_variables=len(ordered),witnesses=witnesses,enumeration='First exact SAT witness unless first=False requests full plaintext-class census. COMPLETE with zero witnesses proves EMPTY. Counts from capped or first-witness calls are lower bounds only.')
 write(op,out);call=dict(label=label,recipe=m['name'],n=n,A=A,status=status,classes=len(witnesses),nodes=branches,seconds=out['seconds'],cap_seconds=cap,class_cap=limit,input=pin(ip),output=pin(op),crib=pin(G/f'inputs/crib_{label}.json'),supplied_naming=supplied is not None,engine='opening_local_parity_first',source=pin(Path(__file__)))
 with(G/'calls.jsonl').open('a')as f:f.write(canon(call)+'\n')
 clock('call_after',label=label,status=status,classes=len(witnesses),nodes=branches,engine='opening_local_parity_first');return out,call
