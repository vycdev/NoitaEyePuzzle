"""Exactly-one-perturbation card-path equations on synthetic puzzle plants.

At emission t, with sole crossing after text clock s, let u be the card's
post-crossing site. Then u=reader[a_t]+t-s-1 and
position0[y]=T[a_s][u]+s+1 (mod p). All other crossed rows are fixed.
Oracle flags are supplied only in the oracle arm. The blind arm uses only
prefixes with at most one non-T0 action, which guarantees <=1 crossing.
"""
from tp1305_common import *
from ortools.sat.python import cp_model

def observations(p,key=None):
 n=p['n'];obs=[];dedup=set()
 for b,(text,ct) in enumerate(zip(p['crib'],p['ciphertext'])):
  if key:
   pos=inverse(key['q']);cross=[[] for _ in range(n)];it=[inverse(t) for t in key['T']]
  for t,(a,y) in enumerate(zip(text,ct)):
   path=tuple(text[:t+1]);fresh=path not in dedup;dedup.add(path)
   if key:
    ss=cross[y]
    if fresh and len(ss)==1:obs.append(dict(b=b,t=t,y=y,s=ss[0],kind='one'))
    for g in range(n):
     v=(pos[g]-1)%n;u=it[a][v]
     if u!=v:cross[g].append(t)
     pos[g]=u
   elif fresh:
    nonzero=[s for s,x in enumerate(text[:t]) if x!=0]
    if len(nonzero)<=1:obs.append(dict(b=b,t=t,y=y,s=nonzero[0] if nonzero else None,kind='zero_or_one' if nonzero else 'zero'))
 return obs

def model_for(p,pins,obs):
 n=p['n'];m=cp_model.CpModel();pos=[m.new_int_var(0,n-1,'p'+str(y)) for y in range(n)];m.add_all_different(pos)
 for y,v in pins.items():m.add(pos[int(y)]==v)
 T=[];fixed=set();relations=[]
 for j in range(27):
  row=[m.new_int_var(0,n-1,f'T{j}_{u}') for u in range(n)];T.append(row)
  if not j:
   for u in range(n):m.add(row[u]==u)
  else:
   m.add_all_different(row);inv=[m.new_int_var(0,n-1,f'I{j}_{u}') for u in range(n)];m.add_inverse(row,inv);moving=[]
   for u in range(n):
    z=m.new_bool_var(f'm{j}_{u}');m.add(row[u]!=u).only_enforce_if(z);m.add(row[u]==u).only_enforce_if(z.Not());moving.append(z)
   count=m.new_int_var_from_domain(cp_model.Domain.from_values([0,3,4]),'count'+str(j));m.add(count==sum(moving));four=m.new_bool_var('four'+str(j));m.add(count==4).only_enforce_if(four);m.add(count!=4).only_enforce_if(four.Not())
   for u in range(n):m.add(row[u]==inv[u]).only_enforce_if(four)
  for r in p['readers']:m.add(row[r]!=(p['readers'][j]-1)%n)
 def fix(j,u):
  if (j,u) not in fixed:m.add(T[j][u]==u);fixed.add((j,u))
 for i,o in enumerate(obs):
  b,t,y,s=o['b'],o['t'],o['y'],o['s'];text=p['crib'][b];r=p['readers'][text[t]]
  if s is None:m.add(pos[y]==(r+t)%n);continue
  j=text[s];u=(r+t-s-1)%n
  m.add_modulo_equality(pos[y],T[j][u]+s+1,n)
  if o['kind']=='one':m.add(T[j][u]!=u)
  for k in range(s+1,t):fix(text[k],(r+t-k-1)%n)
  for k in range(s):
   if text[k]==0:continue
   v=m.new_int_var(0,n-1,f'pre{i}_{k}');m.add_modulo_equality(v,pos[y]+n-((k+1)%n),n);m.add_element(v,T[text[k]],v)
  relations.append(dict(y=y,letter=j,row=u,offset=(s+1)%n))
 return m,pos,T,dict(observations=len(obs),identity_rows=len(fixed),crossing_equations=relations)

def derive(tag,mode,cap=300):
 background();start=time.monotonic();clock('paths_'+tag+'_'+mode,solver=True);p=read(G/'inputs'/(tag+'.json'));st=next(r for r in read(R/'STAGE0.json')['rows'] if r['tag']==tag) if mode=='oracle' else None
 pins={int(y):v for y,v in st['oracle_pins'].items()} if mode=='oracle' else {};key=read(G/'answers'/(tag+'.json'))['key'] if mode=='oracle' else None
 # Blind Stage2 replaces the demonstrably noisy maximum-clock heuristic.
 # Its sole constraints are guaranteed zero/one-crossing text prefixes.
 # Thus every alternative-value proof is sound without unknown dirty flags.
 obs=observations(p,key);m,pos,T,meta=model_for(p,pins,obs);assert not m.validate(),m.validate();solver=cp_model.CpSolver();solver.parameters.num_search_workers=1;solver.parameters.random_seed=1305005
 result=dict(tag=tag,mode=mode,base_pins=pins,extra_pins={},pins=pins.copy(),proofs=[],status='BUILD',metadata=meta,observations=obs)
 op=G/'outputs'/(tag+'_paths_'+mode+'.json');result['seconds']=time.monotonic()-start;write(op,result)
 def solve():
  rem=cap-3-(time.monotonic()-start)
  if rem<=0:return cp_model.UNKNOWN
  solver.parameters.max_time_in_seconds=rem;return solver.solve(m)
 status=solve();assert status!=cp_model.INFEASIBLE,'SOUND_PATH_TRUE_WITNESS_REJECTED';result['status']=solver.status_name(status);write(op,result)
 if status in (cp_model.FEASIBLE,cp_model.OPTIMAL):
  candidate=[solver.value(v) for v in pos];mentioned={o['y'] for o in obs}|set(pins)
  for y in range(p['n']):
   # >=2 unmentioned names can be swapped without changing any equation.
   if y not in mentioned and p['n']-len(mentioned)>=2:
    result['proofs'].append(dict(glyph=y,value=candidate[y],status='UNMENTIONED_NAME_SWAP_WITNESS',forced=False));continue
   if y in pins:continue
   if cap-3-(time.monotonic()-start)<=0:break
   v=candidate[y];guard=m.new_bool_var('exclude'+str(y));m.add(pos[y]!=v).only_enforce_if(guard);m.add_assumption(guard);s=solve();m.clear_assumptions()
   forced=s==cp_model.INFEASIBLE
   result['proofs'].append(dict(glyph=y,value=v,status=solver.status_name(s),forced=forced))
   if forced:result['extra_pins'][y]=v;result['pins'][y]=v
   result['seconds']=time.monotonic()-start;write(op,result)
   if s==cp_model.UNKNOWN:break
 result['seconds']=time.monotonic()-start;write(op,result)
 print(tag,mode,result['status'],'extra',len(result['extra_pins']),'seconds',result['seconds'],flush=True)

if __name__=='__main__':derive(sys.argv[1],sys.argv[2],float(sys.argv[3]) if len(sys.argv)>3 else 300)
