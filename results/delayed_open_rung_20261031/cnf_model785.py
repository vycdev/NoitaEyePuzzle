"""Direct finite CNF: pinned744 emitter and753 source support; delayed physical tableau.

Numeric input letters are NOT restricted-growth constrained: FIFO reader arithmetic
is not invariant under arbitrary alphabet renaming. Class IDs alone canonicalize.
"""
from laws785 import *
import ast
direct=load('direct785',REPO/'results/solver_portfolio_eye_20261031/direct749.py')
def extract(path,classname,function=None):
 src=Path(path).read_text();root=ast.parse(src);node=next(x for x in root.body if isinstance(x,ast.ClassDef) and x.name==classname)
 if function:node=next(x for x in node.body if isinstance(x,ast.FunctionDef) and x.name==function)
 return ast.get_source_segment(src,node)
src=extract(OLD/'generated/code/encoder476.py','Encoding','source');ns={};exec(src,ns);source_support=ns['source']
def compiler(backend):
 from pysat.solvers import Solver
 factory=Solver
 if backend=='kissat404':
  ns={'Solver':Solver};exec(extract(FAIR/'generated/backend/methods753.py','KissatQueries'),ns);Q=ns['KissatQueries'];Q.solve=Q.solve_limited;factory=lambda name='g4':Q()
 code=extract(OLD/'generated/code/sat555.py','CNF')
 code=code.replace('if any(-x in row for x in row):return','seen=set(row)\n        if any(-x in seen for x in row):return')
 code=code.replace('e=q.table;width=len(e.exprs);rows=[list(e.values)[i:i+width] for i in range(0,len(e.values),width)]','e=q.table;width=len(e.exprs);ev=list(e.values);rows=[ev[i:i+width] for i in range(0,len(ev),width)]')
 ns={'Solver':(lambda name='g4':factory(name=backend)),'itertools':itertools};exec(code,ns);return ns['CNF']
class Encoding:
 source=source_support
 def __init__(self,pk,source=True,fixed_key=None,fixed_text=None,two_actions=False):
  self.packet=pk;p=pk['params'];n,a,d=p['n'],p['a'],p['d'];assert p['k']==2;self.model=M=direct.Model();V=M.new_int_var
  self.deck=[V(0,n-1,f'deck{x}') for x in range(n)];M.add_all_different(self.deck)
  if p['law']=='R':self.B=list(range(0,n-1,2))
  else:
   self.B=[V(0,n-1,f'bank{x}') for x in range(a)];M.add_allowed_assignments(self.B,banks(n,a))
  m=len(self.B);self.U=[];self.pairs=[]
  for j in range(a):
   ps=[];previous=list(range(n))
   for side in range(2):
    x=V(0,n-1,f'x{j}_{side}');y=V(0,n-1,f'y{j}_{side}');M.add(x<y);ps.append([x,y])
    if p['law']=='R':
     pool=self.B if side==0 else [x for x in range(n) if x not in self.B];M.add_allowed_assignments([x,y],itertools.combinations(pool,2))
    elif side==0:
     ix=V(0,a-1,f'ix{j}');iy=V(0,a-1,f'iy{j}');M.add_element(ix,self.B,x);M.add_element(iy,self.B,y)
    else:
     for b in self.B:M.add(x!=b);M.add(y!=b)
    vx=V(0,n-1,f'vx{j}_{side}');vy=V(0,n-1,f'vy{j}_{side}');M.add_element(x,previous,vx);M.add_element(y,previous,vy);row=[]
    for s in range(n):
     out=V(0,n-1,f'T{j}_{side}_{s}');bx=M.new_bool_var(f'bx{j}_{side}_{s}');by=M.new_bool_var(f'by{j}_{side}_{s}');M.add(x==s).only_enforce_if(bx);M.add(x!=s).only_enforce_if(bx.Not());M.add(y==s).only_enforce_if(by);M.add(y!=s).only_enforce_if(by.Not());M.add(out==vy).only_enforce_if(bx);M.add(out==vx).only_enforce_if(by);M.add(out==previous[s]).only_enforce_if([bx.Not(),by.Not()]);row.append(out)
    previous=row
   M.add_all_different(flatten(ps));U=[V(0,n-1,f'U{j}_{x}') for x in range(n)]
   for x in range(n):M.add_allowed_assignments([previous[x],U[x]],[[y,(y+1)%n] for y in range(n)])
   self.U.append(U);self.pairs.append(ps)
  self.P=[[V(0,a-1,f'p{b}_{t}') for t in range(len(row))] for b,row in enumerate(pk['ciphertext'])];self.flat=flatten(self.P)
  # No unrestricted global alphabet symmetry is assumed for a numeric reader.
  if fixed_text is not None:
   for x,y in zip(self.flat,flatten(fixed_text)):M.add(x==y)
  if fixed_key:
   if not two_actions:
    for x,y in zip(self.deck,fixed_key['deck']):M.add(x==y)
    if p['law']=='I':
     for x,y in zip(self.B,fixed_key['B']):M.add(x==y)
   for j in range(2 if two_actions else a):
    for x,y in zip(self.U[j],fixed_key['actions'][j]):M.add(x==y)
  for b,ct in enumerate(pk['ciphertext']):
   deck=self.deck;shift=0
   for t,card in enumerate(ct):
    letter=self.P[b][t];idx=V(0,m-1,f'readidx{b}_{t}');M.add_allowed_assignments([shift,letter,idx],[[s,j,(s+j)%m] for s in range(m) for j in range(a)])
    site=V(0,n-1,f'site{b}_{t}');M.add_element(idx,self.B,site);M.add_element(site,deck,card)
    if t==len(ct)-1:continue
    old=self.P[b][t-d] if t>=d else -1
    if d==0:old=letter
    blank=isinstance(old,int) and old==-1;nextdeck=[]
    for x in range(n):
     pos=(x+1)%n if blank else V(0,n-1,f'pull{b}_{t}_{x}')
     if not blank:M.add_element(old,[self.U[j][x] for j in range(a)],pos)
     val=V(0,n-1,f'd{b}_{t+1}_{x}');M.add_element(pos,deck,val);nextdeck.append(val)
    deck=nextdeck
    if d:
     plus=V(0,m-1,f'plus{b}_{t}');M.add_allowed_assignments([shift,letter,plus],[[s,j,(s+j+1)%m] for s in range(m) for j in range(a)])
     if blank:shift=plus
     else:
      nxt=V(0,m-1,f'shift{b}_{t+1}');M.add_allowed_assignments([plus,old,nxt],[[s,j,(s-j-1)%m] for s in range(m) for j in range(a)]);shift=nxt
  if source:self.source()
 def witness(self,v):
  p=self.packet['params'];n=p['n'];B=[v(x) if hasattr(x,'index') else x for x in self.B]
  return dict(n=n,a=p['a'],k=2,d=p['d'],law=p['law'],S=[(x+1)%n for x in range(n)],deck=[v(x) for x in self.deck],B=B,read=[2*j for j in range(p['a'])] if p['law']=='R' else B,actions=[[v(x) for x in row] for row in self.U],pairs=[[[v(x) for x in ps] for ps in row] for row in self.pairs])
