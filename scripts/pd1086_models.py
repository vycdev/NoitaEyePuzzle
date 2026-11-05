"""Public parity-port deck recipes, arbitrary initial glyph naming."""
from pd1086_common import *
MENU=[dict(name='TOPDECK',k=4,c=3,b=0,rule='parity'),dict(name='PORT7',k=7,c=3,b=0,rule='parity'),dict(name='PORT10',k=10,c=3,b=0,rule='parity'),dict(name='BANK1',k=4,c=3,b=1,rule='parity'),dict(name='BANK2',k=4,c=3,b=2,rule='parity'),dict(name='BANK6',k=4,c=6,b=0,rule='parity'),dict(name='MOD3',k=4,c=3,b=0,rule='mod3'),dict(name='H27',k=4,c=3,b=0,rule='unknown')]
def recipe(name,n=83,A=27):
 m=next(copy.deepcopy(m)for m in MENU if m['name']==name);m.update(n=n,A=A)
 if n!=83:m['c']=1;m['b']=0;m['k']=3
 C=[(x+1)%n for x in range(n)];tau=list(range(n));tau[1],tau[m['k']]=tau[m['k']],tau[1];actions=[C,[tau[x]for x in C]]
 if m['rule']=='mod3':
  tau2=list(range(n));x,y=(7,10)if n==83 else(2,4);tau2[x],tau2[y]=tau2[y],tau2[x];actions.append([tau2[x]for x in C])
 m['bank']=[(m['c']*a+m['b'])%n for a in range(A)];m['actions']=actions;return m

def classes(m,seed=0):return [random.Random(seed+77+a).randrange(2)for a in range(m['A'])]if m['rule']=='unknown'else[a%(3 if m['rule']=='mod3'else 2)for a in range(m['A'])]
def encode(m,pt,sigma,h=None):
 h=classes(m)if h is None else h;out=[]
 for row in pt:
  D=list(sigma);cy=[]
  for a in row:cy.append(D[m['bank'][a]]);D=[D[x]for x in m['actions'][h[a]]]
  out.append(cy)
 return out

def decode(m,ct,sigma,h):
 out=[]
 for row in ct:
  D=list(sigma);pt=[]
  for y in row:
   lookup={D[x]:a for a,x in enumerate(m['bank'])}
   if y not in lookup:return None
   a=lookup[y];pt.append(a);D=[D[x]for x in m['actions'][h[a]]]
  out.append(pt)
 return out
