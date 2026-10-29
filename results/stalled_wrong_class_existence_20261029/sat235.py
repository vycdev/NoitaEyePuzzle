#!/usr/bin/env python3
"""One-hot complete-state CNF for the supplied components; sequential cardinalities."""
import itertools,hashlib,json,time
from pathlib import Path
from pysat.formula import CNF,IDPool
from pysat.card import CardEnc,EncType
from pysat.solvers import Solver
from model235 import actions,key_with_pairs,replay,canonical,HERE

class Encoder:
 def __init__(self,k,ct,blocked=(),pin=None):
  self.k=k;self.ct=ct;self.v=IDPool();self.cnf=CNF();self.dom=[actions(k['n'],k['S'],k['read'],a) for a in range(k['a'])];self.select=[];self.letters={};self.state={};self.encode(blocked,pin)
 def var(self,*t):return self.v.id(t)
 def add(self,*l):self.cnf.append(list(l))
 def one(self,ls):self.cnf.extend(CardEnc.equals(lits=ls,bound=1,vpool=self.v,encoding=EncType.seqcounter).clauses)
 def encode(self,blocked,pin):
  n=self.k['n'];A=self.k['a'];R=self.k['read']
  for a,d in enumerate(self.dom):
   sel=[self.var('action',a,z) for z in range(len(d))];self.select.append(sel);self.one(sel)
   for j in range(n):
    uv=[self.var('U',a,j,v) for v in range(n)];self.one(uv)
    for z,(u,_) in enumerate(d):self.add(-sel[z],uv[u[j]])
   if pin is not None:
    match=[i for i,(u,_) in enumerate(d) if list(u)==pin['actions'][a]]
    if len(match)!=1:raise ValueError('invalid pin')
    self.add(sel[match[0]])
  self.state[()]=[[self.var('D',(),j,c) for c in range(n)] for j in range(n)]
  for j in range(n):
   for c in range(n):self.add(self.state[()][j][c] if c==j else -self.state[()][j][c])
  for row in self.ct:
   pre=()
   for c in row:
    nxt=pre+(c,)
    if nxt not in self.state:
     prev=self.state[pre]; L=[self.var('L',nxt,a) for a in range(A)];self.one(L);self.letters[nxt]=L
     for a in range(A):self.add(-L[a],prev[R[a]][c])
     D=[[self.var('D',nxt,j,v) for v in range(n)] for j in range(n)];self.state[nxt]=D
     for j in range(n):
      self.one(D[j]);q=[self.var('q',nxt,j,v) for v in range(n)];self.one(q)
      for a in range(A):
       for v in range(n):self.add(-L[a],-self.var('U',a,j,v),q[v])
      for v in range(n):
       for w in range(n):self.add(-q[v],-prev[v][w],D[j][w])
    pre=nxt
  for b,target in enumerate(blocked):
   positions=[];anchors={}
   for row,truth in zip(self.ct,target):
    assert len(row)==len(truth);pre=()
    for c,t in zip(row,truth):
     pre=pre+(c,);anchors.setdefault(t,pre);positions.append((pre,t))
   diffs=[]
   for p,t in positions:
    for name,q in anchors.items():
     diff=self.var('diff',b,p,name);diffs.append(diff);lp=self.letters[p];lq=self.letters[q]
     for x in range(A):
      for y in range(A):
       if (x==y)!=(t==name):self.add(-lp[x],-lq[y],diff)
       else:self.add(-lp[x],-lq[y],-diff)
   self.cnf.append(list(set(diffs)))
 def decode(self,model):
  tr=set(x for x in model if x>0); pairs=[]
  for a,row in enumerate(self.select):
   ix=[i for i,v in enumerate(row) if v in tr];assert len(ix)==1;pairs.append(self.dom[a][ix[0]][1])
  key=key_with_pairs(self.k,pairs);rows=[]
  for row in self.ct:
   pre=();r=[]
   for c in row:
    pre=pre+(c,);v=[a for a,x in enumerate(self.letters[pre]) if x in tr];assert len(v)==1;r.append(v[0])
   rows.append(r)
  assert replay(key,rows)==self.ct
  return key,rows
 def export(self,path):
  self.cnf.to_file(str(path));return {'variables':self.v.top,'clauses':len(self.cnf.clauses),'bytes':path.stat().st_size,'sha256':hashlib.sha256(path.read_bytes()).hexdigest()}
