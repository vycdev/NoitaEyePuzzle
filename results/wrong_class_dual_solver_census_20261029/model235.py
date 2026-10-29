#!/usr/bin/env python3
"""Complete supplied-component physical model, with class-blocking constraints."""
import itertools,json,hashlib,time,datetime,sys
from pathlib import Path
from ortools.sat.python import cp_model

HERE=Path(__file__).resolve().parent
SRC=Path('/Users/vycdev/code/NoitaEyePuzzle-lane2/results/lm_complete_alternatives_v2_20261029')
IDS=[223001000,223001001,223001002,223001003,223000002,223000000]

def canonical(rows):
 d={};return tuple(tuple(d.setdefault(x,len(d)) for x in row) for row in rows)

def actions(n,S,reads,a):
 pairs=list(itertools.combinations(range(n),2)); products={}
 for p in pairs:
  for q in pairs:
   T=list(range(n))
   for i,j in (p,q):T[i],T[j]=T[j],T[i]
   products.setdefault(tuple(S[x] for x in T),(p,q))
 return [(u,ps) for u,ps in sorted(products.items()) if reads[a] not in (u[r] for r in reads)]

def replay(k,rows):
 n=k['n'];read=k['read']; S=k['S']; out=[]
 assert sorted(S)==list(range(n)) and k['deck']==list(range(n)) and len(set(read))==len(read)
 for a,ps in enumerate(k['pairs']):
  assert len(ps)==2
  u=S.copy()
  for i,j in ps:
   assert 0<=i<j<n
   u[i],u[j]=u[j],u[i]
  assert u==k['actions'][a] and read[a] not in [u[r] for r in read]
 for row in rows:
  # Card-to-position representation is independent of the CP deck update.
  pos=list(range(n));ct=[]
  for a in row:
   ct.append(pos.index(read[a])); u=k['actions'][a]; inv=[u.index(i) for i in range(n)];pos=[inv[x] for x in pos]
  out.append(ct)
 return out

def key_with_pairs(k,pairs):
 p=[[sorted(x) for x in row] for row in pairs]; actions=[]
 for row in p:
  u=k['S'].copy()
  for x,y in row:u[x],u[y]=u[y],u[x]
  actions.append(u)
 return {**k,'pairs':p,'actions':actions}

def build(k,ct,blocked=(),pin=None):
 n=k['n']; a=k['a'];reads=k['read']; m=cp_model.CpModel()
 domains=[actions(n,k['S'],reads,i) for i in range(a)]
 if any(not d for d in domains):raise ValueError('empty action domain')
 idx=[];us=[]
 for x,d in enumerate(domains):
  z=m.new_int_var(0,len(d)-1,f'action_{x}');idx.append(z);row=[]
  for j in range(n):
   u=m.new_int_var(0,n-1,f'U_{x}_{j}');m.add_element(z,[v[0][j] for v in d],u);row.append(u)
  us.append(row)
  if pin is not None:
   matches=[i for i,v in enumerate(d) if list(v[0])==pin['actions'][x]]
   if len(matches)!=1:raise ValueError('illegal pinned action')
   m.add(z==matches[0])
 # Each distinct ciphertext prefix has a single state, output and next state.
 nodes={():([m.new_constant(j) for j in range(n)],None)};letters={}
 for row in ct:
  pre=()
  for c in row:
   nxt=pre+(c,)
   if nxt not in nodes:
    deck=nodes[pre][0];x=m.new_int_var(0,a-1,f'letter_{len(letters)}');letters[nxt]=x
    m.add_element(x,[deck[r] for r in reads],c)
    after=[]
    for j in range(n):
     u=m.new_int_var(0,n-1,f'site_{len(letters)}_{j}');m.add_element(x,[us[b][j] for b in range(a)],u)
     y=m.new_int_var(0,n-1,f'deck_{len(letters)}_{j}');m.add_element(u,deck,y);after.append(y)
    m.add_all_different(after);nodes[nxt]=(after,x)
   pre=nxt
 texts=[]
 for row in ct:
  pre=();t=[]
  for c in row:pre=pre+(c,);t.append(letters[pre])
  texts.append(t)
 for target in blocked:
  anchors={}; flat=[]
  for rr,tt in zip(texts,target):
   if len(rr)!=len(tt):raise ValueError('class geometry mismatch')
   for v,t in zip(rr,tt):
    anchors.setdefault(t,v);flat.append((v,t))
  changes=[]
  for v,t in flat:
   for name,anchor in anchors.items():
    b=m.new_bool_var('kernel_diff');m.add(v!=anchor).only_enforce_if(b) if name==t else m.add(v==anchor).only_enforce_if(b)
    changes.append(b)
  m.add_bool_or(changes)
 return m,domains,idx,texts

def solve(k,ct,blocked=(),pin=None,seconds=10):
 m,d,idx,texts=build(k,ct,blocked,pin);s=cp_model.CpSolver();s.parameters.num_search_workers=1;s.parameters.max_time_in_seconds=seconds;s.parameters.random_seed=235
 status=s.solve(m);out={'status':s.status_name(status),'wall_seconds':s.wall_time,'branches':s.num_branches,'conflicts':s.num_conflicts,'nodes':len({tuple(row[:i]) for row in ct for i in range(1,len(row)+1)}),'model_sha256':hashlib.sha256(str(m.proto).encode()).hexdigest()}
 if status in (cp_model.OPTIMAL,cp_model.FEASIBLE):
  pairs=[d[i][s.value(z)][1] for i,z in enumerate(idx)];key=key_with_pairs(k,pairs);rows=[[s.value(x) for x in row] for row in texts]
  assert replay(key,rows)==ct
  assert all(canonical(rows)!=canonical(b) for b in blocked)
  out.update(key=key,plaintext=rows,class_signature=canonical(rows))
 return out,m
