"""Exact passage-equation puzzle model, conditional on explicit source copies."""
from pc1118_common import *
from functools import lru_cache
from ortools.sat.python import cp_model
defs(ROOT/'scripts/lt1105_model.py',{'member','charts','sites','encode','inverse','census'},globals())

def normalize_hits(hits,ct):
 out=[]
 for h in hits:
  i,j,s,u,n=[int(h[k])for k in ['i','j','s','u','n']]
  assert 0<=i<len(ct)and 0<=j<len(ct)and s>=0 and u>=0 and n>0
  assert s+n<=len(ct[i])and u+n<=len(ct[j]),'RESET_CROSSING_SPAN'
  out.append(dict(i=i,j=j,s=s,u=u,n=n))
 return out

def build_base(m,ct,hits,supplied=None,passage_off=False,crib=None):
 n=m['n'];model=cp_model.CpModel();hits=normalize_hits(hits,ct)
 coords=[(b,t)for b,row in enumerate(ct)for t in range(len(row))];parent={p:p for p in coords}
 def root(p):
  while parent[p]!=p:parent[p]=parent[parent[p]];p=parent[p]
  return p
 def join(a,b):parent[root(a)]=root(b)
 if not passage_off:
  for h in hits:
   for k in range(h['n']):join((h['i'],h['s']+k),(h['j'],h['u']+k))
 prefixes={}
 for b,row in enumerate(ct):
  for t in range(min(len(row),m['switch'])):
   key=tuple(row[:t+1])
   if key in prefixes:join((b,t),prefixes[key])
   else:prefixes[key]=(b,t)
 ys=sorted(set(sum(ct,[])));pos={y:model.new_int_var(0,n-1,f'x{y}')for y in ys};model.add_all_different(list(pos.values()))
 if supplied is not None:
  for y,v in pos.items():model.add(v==supplied.index(y))
 z={};bit={};a={}
 for p in coords:
  r=root(p)
  if r in z:continue
  a[r]=model.new_int_var(0,m['A']-1,f'a{r}');z[r]=model.new_int_var_from_domain(cp_model.Domain.from_values(m['bank']),f'z{r}');bit[r]=model.new_bool_var(f'e{r}')
  model.add_allowed_assignments([a[r],z[r],bit[r]],[(v,x,int(v in m['R']))for v,x in enumerate(m['bank'])])
 aa=[[a[root((b,t))]for t in range(len(row))]for b,row in enumerate(ct)]
 if crib is not None:
  for b,row in enumerate(crib):
   for t,v in enumerate(row):
    if v>=0:model.add(aa[b][t]==v)
 ks=[];invvars={};rawsite={}
 for b,row in enumerate(ct):
  k=[model.new_int_var(0,t,f'k{b}_{t}')for t in range(len(row)+1)];model.add(k[0]==0);ks.append(k)
  p=charts(n,tuple(m['bank']),m['switch'],b);iv=[p.index(x)for x in range(n)]
  for t,y in enumerate(row):
   r=root((b,t));model.add(k[t+1]==k[t]+bit[r]);v=pos[y]
   if b and t>=m['switch']:
    if (b,y)not in invvars:
     u=model.new_int_var(0,n-1,f'inv{b}_{y}');model.add_element(pos[y],iv,u);invvars[b,y]=u
    v=invvars[b,y]
   rawsite[b,t]=v
   wrap=model.new_int_var(-2*len(row)//n-2,2,f'w{b}_{t}');model.add(v-t-k[t]==z[r]+n*wrap)
 offsets=[]
 if not passage_off:
  for j,h in enumerate(hits):
   i,b,s,u=h['i'],h['j'],h['s'],h['u'];d=model.new_int_var(u-2*s,2*u-s,f'delta{j}');model.add(d==u+ks[b][u]-s-ks[i][s]);offsets.append(d)
   md=model.new_int_var(0,n-1,f'moddelta{j}');shift=(2*max(map(len,ct))//n+2)*n;model.add_modulo_equality(md,d+shift,n)
   # Redundant exact transport equations expose constant-offset naming propagation.
   for r in range(h['n']):
    wrap=model.new_bool_var(f'transportwrap{j}_{r}');model.add(rawsite[b,u+r]-rawsite[i,s+r]==md-n*wrap)
   for r in range(1,h['n']+1):model.add(ks[b][u+r]-ks[i][s+r]==ks[b][u]-ks[i][s])
 if offsets:model.add_decision_strategy(offsets,cp_model.CHOOSE_MIN_DOMAIN_SIZE,cp_model.SELECT_MIN_VALUE)
 model.add_decision_strategy(list(pos.values()),cp_model.CHOOSE_MIN_DOMAIN_SIZE,cp_model.SELECT_MIN_VALUE)
 model.add_decision_strategy(list(a.values()),cp_model.CHOOSE_MIN_DOMAIN_SIZE,cp_model.SELECT_MIN_VALUE)
 return model,pos,aa,ks,offsets

def solve_all(m,ct,hits,cap=10,limit=256,supplied=None,passage_off=False,crib=None,enumerate_all=True):
 start=time.monotonic();model,pos,aa,ks,offsets=build_base(m,ct,hits,supplied,passage_off,crib);build_seconds=time.monotonic()-start;witnesses=[];branches=conflicts=0;last='NOT_RUN';status='UNKNOWN_TIME'
 while time.monotonic()-start<cap:
  solver=cp_model.CpSolver();solver.parameters.num_search_workers=1;solver.parameters.max_time_in_seconds=max(.001,cap-(time.monotonic()-start));solver.parameters.random_seed=1115;solver.parameters.search_branching=cp_model.FIXED_SEARCH;solver.parameters.cp_model_probing_level=0;solver.parameters.symmetry_level=0;solver.parameters.linearization_level=0
  st=solver.solve(model);last=solver.status_name(st);branches+=solver.num_branches;conflicts+=solver.num_conflicts
  if st==cp_model.INFEASIBLE:status='COMPLETE';break
  if st not in [cp_model.OPTIMAL,cp_model.FEASIBLE]:break
  xy={y:solver.value(v)for y,v in pos.items()};sig=[None]*m['n']
  for y,x in xy.items():sig[x]=y
  free=iter(sorted(set(range(m['n']))-set(xy)))
  for x in range(m['n']):
   if sig[x]is None:sig[x]=next(free)
  inv=inverse(m,ct,sig);assert inv is not None and encode(m,inv['text'],sig)==ct
  assert inv['text']==[[solver.value(v)for v in row]for row in aa]
  if not passage_off:assert copies_hold(inv['text'],hits)
  witnesses.append(dict(naming=sig,**inv,offsets=[solver.value(d)for d in offsets]))
  if not enumerate_all:status='WITNESS_ONLY';break
  if len(witnesses)>=limit:status='COUNT_CAP';break
  model.add_forbidden_assignments(list(pos.values()),[list(xy.values())])
 return dict(status=status,key_count=len(witnesses),count_exact=status=='COMPLETE',plaintext_classes=len({json.dumps(w['text'])for w in witnesses}),seconds=time.monotonic()-start,build_seconds=build_seconds,branches=branches,conflicts=conflicts,last_cp_status=last,witnesses=witnesses,passages=len(hits),premise='all imposed detector spans are equal-source copies',passage_off=passage_off)

def copies_hold(pt,hits):return all(pt[h['i']][h['s']:h['s']+h['n']]==pt[h['j']][h['u']:h['u']+h['n']]for h in hits)

def core_windows(h,rule):
 n=h['n'];length=max(rule['min_length'],n-2*rule['max_trim'])
 if length>n:return []
 return [(left,length)for left in range(max(0,n-length-rule['max_trim']),min(rule['max_trim'],n-length)+1)]

def core_holds(pt,h,rule):
 return any(sum(pt[h['i']][h['s']+l+k]!=pt[h['j']][h['u']+l+k]for k in range(n))<=rule['breaks']for l,n in core_windows(h,rule))

def floor_count(hits,rule):
 return max(rule.get('floor_absolute',1),math.ceil(rule['floor_fraction']*len(hits)))

def rule_holds(pt,hits,rule):
 return sum(core_holds(pt,h,rule)for h in hits)>=floor_count(hits,rule)

def build_optional(m,ct,hits,rule,supplied=None,crib=None):
 # Full body clock/rank constraints are kept. No coordinate union may depend
 # on an optional premise; source equality is reified at individual sites.
 model,pos,aa,ks,_=build_base(m,ct,[],supplied,True,crib)
 model.proto.ClearField('search_strategy')
 selected=[];variants=[];eqcache={}
 for j,h in enumerate(normalize_hits(hits,ct)):
  on=model.new_bool_var(f'core{j}');selected.append(on);vs=[]
  for left,length in core_windows(h,rule):
   v=model.new_bool_var(f'variant{j}_{left}');vs.append(v);equal=[]
   for k in range(length):
    x,y=aa[h['i']][h['s']+left+k],aa[h['j']][h['u']+left+k]
    key=tuple(sorted((x.index,y.index)))
    if key not in eqcache:
     e=model.new_bool_var('eq'+str(len(eqcache)));model.add(x==y).only_enforce_if(e);model.add(x!=y).only_enforce_if(e.Not());eqcache[key]=e
    equal.append(eqcache[key])
   model.add(sum(equal)>=length-rule['breaks']).only_enforce_if(v)
  model.add(sum(vs)==on);variants+=vs
 model.add(sum(selected)>=floor_count(hits,rule))
 if selected:model.add_decision_strategy(selected,cp_model.CHOOSE_FIRST,cp_model.SELECT_MAX_VALUE)
 if variants:model.add_decision_strategy(variants,cp_model.CHOOSE_FIRST,cp_model.SELECT_MAX_VALUE)
 model.add_decision_strategy(list(pos.values()),cp_model.CHOOSE_MIN_DOMAIN_SIZE,cp_model.SELECT_MIN_VALUE)
 return model,pos,aa,ks,selected

def solve(m,ct,hits,rule,cap=10,limit=256,supplied=None,crib=None,enumerate_all=True):
 start=time.monotonic();model,pos,aa,ks,sel=build_optional(m,ct,hits,rule,supplied,crib);build_seconds=time.monotonic()-start;witnesses=[];branches=conflicts=0;last='NOT_RUN';status='UNKNOWN_TIME'
 while time.monotonic()-start<cap:
  solver=cp_model.CpSolver();solver.parameters.num_search_workers=1;solver.parameters.max_time_in_seconds=max(.001,cap-(time.monotonic()-start));solver.parameters.random_seed=1118;solver.parameters.search_branching=cp_model.FIXED_SEARCH;solver.parameters.cp_model_probing_level=0;solver.parameters.symmetry_level=0;solver.parameters.linearization_level=0
  st=solver.solve(model);last=solver.status_name(st);branches+=solver.num_branches;conflicts+=solver.num_conflicts
  if st==cp_model.INFEASIBLE:status='COMPLETE';break
  if st not in [cp_model.OPTIMAL,cp_model.FEASIBLE]:break
  xy={y:solver.value(v)for y,v in pos.items()};sig=[None]*m['n']
  for y,x in xy.items():sig[x]=y
  free=iter(sorted(set(range(m['n']))-set(xy)))
  for x in range(m['n']):
   if sig[x]is None:sig[x]=next(free)
  inv=inverse(m,ct,sig);assert inv is not None and encode(m,inv['text'],sig)==ct
  assert inv['text']==[[solver.value(v)for v in row]for row in aa]and rule_holds(inv['text'],hits,rule)
  witnesses.append(dict(naming=sig,**inv,satisfied_cores=[j for j,h in enumerate(hits)if core_holds(inv['text'],h,rule)]))
  if not enumerate_all:status='WITNESS_ONLY';break
  if len(witnesses)>=limit:status='COUNT_CAP';break
  model.add_forbidden_assignments(list(pos.values()),[list(xy.values())])
 return dict(status=status,key_count=len(witnesses),count_exact=status=='COMPLETE',plaintext_classes=len({json.dumps(w['text'])for w in witnesses}),seconds=time.monotonic()-start,build_seconds=build_seconds,branches=branches,conflicts=conflicts,last_cp_status=last,witnesses=witnesses,passages=len(hits),required_cores=floor_count(hits,rule),premise='at least floor optional central cores have <=1 differing source rank; all clocks exact')
