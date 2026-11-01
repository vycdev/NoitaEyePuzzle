"""Independent explicit multiplexer CNF; no historical encoder imports."""
import itertools
from spec799 import banks,options
class Formula:
 def __init__(self):self.clauses=[];self.top=0
 def var(self):self.top+=1;return self.top
 def clause(self,*v):self.clauses.append(list(v))
 def one(self,vs):
  self.clause(*vs)
  for a,b in itertools.combinations(vs,2):self.clause(-a,-b)
 def row(self,n):
  v=[self.var() for _ in range(n)];self.one(v);return v

def emit(p,cipher,mutant=None):
 f=Formula();n,a,d=p['n'],p['a'],p['d'];bs=banks(p)
 if mutant=='missing_bank_uniqueness' and p['law']=='I':
  bs=[(b,b) for b in itertools.product(range(n),repeat=a)]
 if not bs:f.clause();return f,[]
 bank=f.row(len(bs));deck=[f.row(n) for _ in range(n)]
 for card in range(n):f.one([deck[s][card] for s in range(n)])
 act=[]
 for j in range(a):
  tuples=[(b,U) for b,(B,R) in enumerate(bs) for U in options(p,B)]
  z=f.row(len(tuples));act.append((z,tuples))
  for v,(b,U) in zip(z,tuples):f.clause(-v,bank[b])
 P=[[f.row(a) for _ in body] for body in cipher]
 # Positive support: shared first input, distinct second; every tail has nonzero mass.
 if mutant!='relaxed_support':
  for j in range(a):
   f.clause(-P[0][0][j],P[1][0][j]);f.clause(-P[1][0][j],P[0][0][j]);f.clause(-P[0][1][j],-P[1][1][j])
 for h,body in enumerate(cipher):
  state=deck
  for t,c in enumerate(body):
   dd=d-1 if mutant=='wrong_delay' else d
   window=list(range(max(0,t-dd),t))
   for past in itertools.product(range(a),repeat=len(window)):
    guard=[P[h][s][x] for s,x in zip(window,past)];shift=sum(x+1 for x in past)
    for b,(B,R) in enumerate(bs):
     rail=B if p['law']=='R' else R
     for j in range(a):f.clause(*[-v for v in guard],-bank[b],-P[h][t][j],state[rail[(j+shift)%len(rail)]][c])
   if t==len(body)-1:continue
   nxt=[f.row(n) for _ in range(n)]
   if t<dd:
    for s in range(n):
     for card in range(n):f.clause(-state[(s+1)%n][card],nxt[s][card])
   else:
    for j,(zs,us) in enumerate(act):
     for z,(_,U) in zip(zs,us):
      if mutant=='swapped':
       T=[(x-1)%n for x in U];U=tuple(T[(x+1)%n] for x in range(n))
      for s in range(n):
       for card in range(n):f.clause(-P[h][t-dd][j],-z,-state[U[s]][card],nxt[s][card])
   state=nxt
 f.keyvars=(bank,bs,deck,act)
 return f,P

def project(p,cipher,mutant=None,solver='g3',key=None):
 from pysat.solvers import Solver
 f,P=emit(p,cipher,mutant);found=set()
 if key is not None:
  B,R,Us,D=key;bank,bs,deck,act=f.keyvars
  f.clause(bank[bs.index((tuple(B),tuple(R)))])
  for site,card in enumerate(D):f.clause(deck[site][card])
  for U,(zs,tuples) in zip(Us,act):
   for z,(b,V) in zip(zs,tuples):
    if tuple(U)==V and bs[b]==(tuple(B),tuple(R)):f.clause(z);break
   else:raise ValueError('illegal pinned action')
 with Solver(name=solver,bootstrap_with=f.clauses) as s:
  while s.solve():
   model=set(s.get_model());text=tuple(tuple(next(j for j,v in enumerate(row) if v in model) for row in body) for body in P)
   found.add(text);s.add_clause([-row[j] for body,t in zip(P,text) for row,j in zip(body,t)])
 return found
