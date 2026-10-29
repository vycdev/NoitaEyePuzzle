#!/usr/bin/env python3
"""Independent table-based physical CP encoding for supplied components."""
from ortools.sat.python import cp_model
from model235 import actions, key_with_pairs, replay, canonical
import hashlib

def build(k,ct,blocked=(),pin=None):
 n=k['n']; A=k['a']; model=cp_model.CpModel(); domains=[actions(n,k['S'],k['read'],a) for a in range(A)]; indices=[]; updates=[]
 for a,dom in enumerate(domains):
  z=model.new_int_var(0,len(dom)-1,f'choice_{a}'); indices.append(z)
  u=[model.new_int_var(0,n-1,f'u_{a}_{j}') for j in range(n)]
  model.add_allowed_assignments([z]+u,[[i]+list(x[0]) for i,x in enumerate(dom)]);updates.append(u)
  if pin is not None:
   options=[i for i,(p,_) in enumerate(dom) if list(p)==pin['actions'][a]]
   if len(options)!=1:raise ValueError('illegal pin')
   model.add(z==options[0])
 states={():[model.new_constant(i) for i in range(n)]}; letters={}
 for body in ct:
  p=()
  for c in body:
   q=p+(c,)
   if q not in states:
    label=model.new_int_var(0,A-1,f'l_{len(letters)}');letters[q]=label; old=states[p]
    for a in range(A):
     is_a=model.new_bool_var(f'is_{len(letters)}_{a}');model.add(label==a).only_enforce_if(is_a);model.add(label!=a).only_enforce_if(is_a.Not());model.add(old[k['read'][a]]==c).only_enforce_if(is_a)
    nxt=[]
    for j in range(n):
     site=model.new_int_var(0,n-1,f's_{len(letters)}_{j}');model.add_element(label,[u[j] for u in updates],site)
     card=model.new_int_var(0,n-1,f'd_{len(letters)}_{j}');model.add_element(site,old,card);nxt.append(card)
    model.add_all_different(nxt);states[q]=nxt
   p=q
 texts=[]
 for body in ct:
  p=(); row=[]
  for c in body:p=p+(c,);row.append(letters[p])
  texts.append(row)
 for target in blocked:
  anchors={}; entries=[]
  for row,trow in zip(texts,target):
   if len(row)!=len(trow):raise ValueError('geometry')
   for var,t in zip(row,trow):anchors.setdefault(t,var);entries.append((var,t))
  differences=[]
  for var,t in entries:
   for name,anchor in anchors.items():
    b=model.new_bool_var('diff');model.add(var!=anchor if name==t else var==anchor).only_enforce_if(b);differences.append(b)
  model.add_bool_or(differences)
 return model,domains,indices,texts

def run(k,ct,blocked=(),pin=None,seconds=60):
 m,dom,idx,texts=build(k,ct,blocked,pin); s=cp_model.CpSolver();s.parameters.num_search_workers=1;s.parameters.max_time_in_seconds=seconds;s.parameters.random_seed=275
 status=s.solve(m);result={'status':s.status_name(status),'solver_seconds':s.wall_time,'model_sha256':hashlib.sha256(str(m.proto).encode()).hexdigest(),'domain_sizes':[len(d) for d in dom],'branches':s.num_branches,'conflicts':s.num_conflicts}
 if status in (cp_model.FEASIBLE,cp_model.OPTIMAL):
  pairs=[dom[i][s.value(z)][1] for i,z in enumerate(idx)];key=key_with_pairs(k,pairs);rows=[[s.value(x) for x in row] for row in texts];assert replay(key,rows)==ct and all(canonical(rows)!=canonical(x) for x in blocked);result.update(pairs=key['pairs'],plaintext=rows)
 return result
