"""Independent necessary-condition proof checker, using integer sets and explicit legal axioms."""
import sys
sys.dont_write_bytecode=True

def menu(p,c,A,law):
 rules=[]
 for j,row in enumerate(p):
  seen={}
  for t,a in enumerate(row):
   card=c[j][t];prev=seen.get(card,-1);x=83+a
   if law:opts=[(x,card,t%83)]+[(x,83+A*(1+b)+row[s],(t-s-1)%83) for s in range(t) for b in range(2)]
   else:
    opts=[(x,card,t%83)] if prev<0 else [(x,83+A+row[prev],(t-prev-1)%83)]
    opts.extend((x,83+row[s],(t-s)%83) for s in range(max(0,prev+1),t-1))
   rules.append(opts);seen[card]=t
 return rules

class Checker:
 def __init__(self,A,law):
  self.A=A;self.law=law;self.N=83+(3 if law else 2)*A;self.component=list(range(self.N));self.pos=[0]*self.N
 def viable(self,e,merge=False):
  x,y,d=e;cx,cy=self.component[x],self.component[y];delta=(self.pos[y]+d-self.pos[x])%83
  if cx==cy:return 1 if delta==0 else -1
  # Translate one entire equality component; legal axioms checked from variable identities.
  comp=[cy if c==cx else c for c in self.component];pos=[(v+delta)%83 if c==cx else v for v,c in zip(self.pos,self.component)]
  points=[(comp[i],pos[i]) for i in range(83)]
  if len(set(points))!=83:return -1
  reads=[(comp[83+a],pos[83+a]) for a in range(self.A)]
  plus=[(c,(v+1)%83) for c,v in reads]
  if len(set(reads+plus))!=2*self.A:return -1
  if self.law:
   if any(comp[83+self.A+a]==comp[83+2*self.A+a] and pos[83+self.A+a]==pos[83+2*self.A+a] for a in range(self.A)):return -1
  else:
   dest=[(comp[83+self.A+a],pos[83+self.A+a]) for a in range(self.A)]
   if set(dest)&set(reads):return -1
   if any(z==r for z,r in zip(dest,plus)):return -1
  if merge:self.component,self.pos=comp,pos
  return 0
 def check(self,p,c,trace):
  rules=menu(p,c,self.A,self.law);forced=[]
  for at,i in enumerate(trace):
   assert 0<=i<len(rules)
   options=[];satisfied=False
   for e in rules[i]:
    v=self.viable(e)
    if v==1:satisfied=True;break
    if v==0:options.append(e)
   assert not satisfied,('trace cites satisfied rule',i)
   if not options:
    assert at==len(trace)-1;return dict(verified=True,forced_equalities=len(forced),contradiction_rule=i)
   assert len(options)==1,('unforced equality',i,len(options))
   self.viable(options[0],True);forced.append(options[0])
  raise AssertionError('No contradiction at end of trace')

def true_menu(p,c,key,A,law):
 values=key['phi']+key['read']+(sum(([u for u,v in key['uv']],[v for u,v in key['uv']]),[]) if law else key['dest'])
 for opts in menu(p,c,A,law):assert any((values[x]-values[y]-d)%83==0 for x,y,d in opts)
 return True
