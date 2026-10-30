#!/usr/bin/env python3
"""Independent row-elimination encoding; physical law/generator copied from step 473."""
import itertools
from pysat.card import CardEnc, EncType
from pysat.solvers import Solver
from science473 import actions
class Encoding:
 def __init__(self, p, variant=False, supplied=None):
  self.p=p; n=p['n']; self.n=n; self.cnf=[]; self.top=0; self.rows=0; self.observations=0
  def var(): self.top+=1; return self.top
  def one(row):
   c=CardEnc.equals(lits=row,bound=1,top_id=self.top,encoding=EncType.seqcounter); self.top=c.nv; self.cnf.extend(c.clauses)
  self.deck=[[var() for _ in range(n)] for _ in range(n)]
  for row in self.deck: one(row)
  for x in range(n): one([self.deck[c][x] for c in range(n)])
  self.acts=[actions(n,r,p['reads']) for r in p['reads']]; self.choice=[]; maps=[]
  for opts in self.acts:
   ch=[var() for _ in opts]; self.choice.append(ch); one(ch)
   m=[[var() for _ in range(n)] for _ in range(n)]; maps.append(m)
   for row in m:
    self.rows+=1
    if not variant: one(row)
   for lit,t in zip(ch,opts):
    for dest in range(n): self.cnnf_add([-lit,m[dest][(t[dest]+1)%n]])
  for word,cipher in zip(p['words'],p['cipher']):
   last={c:max(i for i,v in enumerate(cipher) if v==c) for c in set(cipher)}
   state={c:self.deck[c] for c in last}
   for j,a in enumerate(word):
    c=cipher[j]; reader=p['reads'][a]; self.observations+=1
    self.cnf.append([state[c][reader]])
    if variant:
     for x in range(n):
      if x!=reader: self.cnf.append([-state[c][x]])
    for c in list(state):
     if j>=last[c]: del state[c]; continue
     prev=state[c]; new=[var() for _ in range(n)]; self.rows+=1
     if not variant: one(new)
     for dest in range(n):
      for old in range(n): self.cnf.append([-maps[a][dest][old],-prev[old],new[dest]])
     state[c]=new
  if supplied is not None:
   deck,ts=supplied
   for x,c in enumerate(deck): self.cnf.append([self.deck[c][x]])
   for a,t in enumerate(ts): self.cnf.append([self.choice[a][self.acts[a].index(tuple(t))]])
 def cnnf_add(self,clause): self.cnf.append(clause)
 def key(self,model):
  pos=set(v for v in model if v>0); deck=[None]*self.n
  for c,row in enumerate(self.deck):
   x=next(i for i,v in enumerate(row) if v in pos); deck[x]=c
  ts=tuple(self.acts[a][next(i for i,v in enumerate(row) if v in pos)] for a,row in enumerate(self.choice))
  return tuple(deck),ts
 def enumerate(self):
  out=[]
  with Solver(name='cadical195',bootstrap_with=self.cnf) as s:
   while s.solve():
    k=self.key(s.get_model()); out.append(k); d,ts=k
    s.add_clause([-self.deck[c][x] for x,c in enumerate(d)]+[-self.choice[a][self.acts[a].index(t)] for a,t in enumerate(ts)])
  return out
