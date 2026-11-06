"""Passage-first exact candidate enumeration, without a language beam.

This deliberately separates bare passage/opening equations from whole-cipher
legality. A detector hit is a conditional copy hypothesis, never a copy proof.
"""
from m92_1120_solver import *
from ortools.sat.python import cp_model
_LP=None
def score_text(pt,A=27):
 global _LP
 if _LP is None:_LP=np.memmap(G/'selector27.bin',dtype='<f8',mode='r')
 offsets=[0]+[sum(A**k for k in range(1,n)) for n in range(1,6)]
 total=0.
 for row in pt:
  for t in range(len(row)):
   k=min(5,t+1);ix=0
   for a in row[t-k+1:t+1]:ix=A*ix+a
   total+=float(_LP[offsets[k]+ix])
 return total
def invert(model,ct,label,hits=None,n=83,A=27,switch=49,trim=0,cap=30,limit=2**20,score=False):
 if hits is None:
  assert n==83 and list(map(len,ct))==L
  hits=[]
 start=time.monotonic();m=cp_model.CpModel();labels=list(range(n))
 x={g:m.new_int_var(0,n-1,f'x{g}') for g in labels};m.add_all_different(list(x.values()))
 q=m.new_int_var(0,n-1,'q');cache={}
 def z(b,t,g):
  if t<switch:return x[g]
  if (b,g) not in cache:
   inv=[0]*n
   for a,v in enumerate(chart(model,b,n)):inv[v]=a
   var=m.new_int_var(0,n-1,f'z{b}_{g}');m.add_element(x[g],inv,var);cache[b,g]=var
  return cache[b,g]
 table=[(s,(s+d)%n) for s in range(n) for d in steps(model,n,A)]
 for b,row in enumerate(ct):
  if row:m.add_allowed_assignments([q,z(b,0,row[0])],table)
  for t in range(1,len(row)):
   u=z(b,t-1,row[t-1]);v=z(b,t,row[t]);m.add_allowed_assignments([u,v],table)
 equations=0
 for hi,h in enumerate(hits):
  delta=m.new_int_var(0,n-1,f'd{hi}')
  for k in range(trim,h['n']-trim):
   u=z(h['i'],h['s']+k,ct[h['i']][h['s']+k]);v=z(h['j'],h['u']+k,ct[h['j']][h['u']+k])
   m.add_modulo_equality(delta,v-u+n,n);equations+=1
 class Collect(cp_model.CpSolverSolutionCallback):
  def __init__(self):
   super().__init__();self.raw=0;self.legal=0;self.saved=[];self.best=None;self.best_order=None;self.capped=False
  def on_solution_callback(self):
   if self.raw>=limit:self.capped=True;self.stop_search();return
   self.raw+=1;sigma=[-1]*n
   for g,v in x.items():sigma[self.value(v)]=g
   unused=iter(sorted(set(range(n))-set(labels)))
   for i in range(n):
    if sigma[i]<0:sigma[i]=next(unused)
   reset=self.value(q);pt=decode(model,reset,ct,sigma,n,A,switch)
   if pt is None:return
   assert encode(model,reset,pt,sigma,n,A,switch)==ct
   self.legal+=1;w=dict(key=reset,naming=sigma,text=pt)
   if n<=8 or len(self.saved)<8:self.saved.append(w)
   val=score_text(pt,A) if score else 0.
   order=(-val,sum(pt,[]),reset,sigma)
   if self.best_order is None or order<self.best_order:self.best_order=order;self.best=dict(w,log_likelihood=val)
 solver=cp_model.CpSolver();solver.parameters.num_search_workers=1;solver.parameters.enumerate_all_solutions=True
 solver.parameters.max_time_in_seconds=cap;solver.parameters.random_seed=1117000000
 collector=Collect();st=solver.solve(m,collector)
 complete=st in [cp_model.OPTIMAL,cp_model.INFEASIBLE] and not collector.capped
 obj=dict(status='COMPLETE' if complete else 'UNRESOLVED_KEYS' if collector.capped else 'UNRESOLVED_TIME',cp_status=solver.status_name(st),raw_equation_keys=collector.raw,accepted_keys=collector.legal,selected=collector.best if complete else None,witnesses=collector.saved,seconds=time.monotonic()-start,equations=equations,hits=len(hits),trim=trim,cap=cap,key_cap=limit,scope='All observed-naming/reset solutions of the passage and common-reset first-output equations; every candidate is then decrypted and physically checked. Unobserved naming completions canonical. Only a COMPLETE legal set may be language-selected. Full detector hits have no automatic plaintext-copy implication.')
 write(G/f'outputs/{label}.json',obj)
 print('ISOINV',label,obj['status'],collector.raw,collector.legal,round(obj['seconds'],3),flush=True)
 return obj
def physical_literal(model,q,pt,sigma,n=83,A=27,switch=49):
 # Separate array-of-ring-cards simulation, with no production encode/decode.
 out=[];D=list(steps(model,n,A));charts=[list(chart(model,b,n)) for b in range(len(pt))]
 for b,row in enumerate(pt):
  coordinate=q;body=[]
  for t,a in enumerate(row):
   for _ in range(D[a]):coordinate=(coordinate+1)%n
   source=coordinate if t<switch else charts[b][coordinate]
   body.append(sigma[source])
  out.append(body)
 return out
def literal_decode(model,q,ct,sigma,n=83,A=27,switch=49):
 out=[];D=list(steps(model,n,A))
 for b,row in enumerate(ct):
  state=q;plain=[];ph=list(chart(model,b,n))
  for t,g in enumerate(row):
   options=[]
   for a,d in enumerate(D):
    target=(state+d)%n;position=target if t<switch else ph[target]
    if sigma[position]==g:options.append((a,target))
   if len(options)!=1:return None
   a,state=options[0];plain.append(a)
  out.append(plain)
 return out
def eq_literal(model,ct,hits,sigma,n=83,switch=49,trim=0):
 # Independently build each full glyph-to-register dictionary at each side.
 for h in hits:
  deltas=[]
  for k in range(trim,h['n']-trim):
   pair=[]
   for b,t in [(h['i'],h['s']+k),(h['j'],h['u']+k)]:
    lookup={sigma[(s if t<switch else chart(model,b,n)[s])]:s for s in range(n)}
    pair.append(lookup[ct[b][t]])
   deltas.append((pair[1]-pair[0])%n)
  if len(set(deltas))>1:return False
 return True
def brute(model,ct,hits,n,A,switch,trim):
 found={};seen=set();labels=list(range(n))
 for sigma in itertools.permutations(range(n)):
  embedding=tuple(sigma.index(g) for g in labels)
  if embedding in seen:continue
  seen.add(embedding)
  if not eq_literal(model,ct,hits,sigma,n,switch,trim):continue
  for q in range(n):
   pt=literal_decode(model,q,ct,sigma,n,A,switch)
   if pt is not None:found[embedding,q]=pt
 return found
def keyset(obj,ct):
 n=len(obj['witnesses'][0]['naming']) if obj['witnesses'] else max(sum(ct,[]))+1
 labels=list(range(n))
 return {(tuple(w['naming'].index(g) for g in labels),w['key']):w['text'] for w in obj['witnesses']}
