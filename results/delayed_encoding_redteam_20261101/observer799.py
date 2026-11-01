"""Literal observer: move card locations, never gather deck values."""
from fractions import Fraction
import itertools, math

def observe(p,bank,read,actions,deck,text,wrong_delay=False,swapped=False):
 n=p['n'];out=[]
 for body in text:
  loc=[deck.index(card) for card in range(n)];history=[];row=[]
  for letter in body:
   d=p['d']-(1 if wrong_delay else 0)
   pending=history[-d:] if d else []
   shift=sum(x+1 for x in pending)
   site=(bank if p['law']=='R' else read)[(letter+shift)%len(bank if p['law']=='R' else read)]
   row.append(loc.index(site))
   old=(history[len(history)-d] if len(history)>=d else -1) if d else letter
   U=tuple((x+1)%n for x in range(n)) if old<0 else actions[old]
   if swapped and old>=0:
    # Original U(x)=S(T(x)); mutant T(S(x)).
    T=[(x-1)%n for x in U];U=tuple(T[(x+1)%n] for x in range(n))
   inverse=[U.index(x) for x in range(n)];loc=[inverse[x] for x in loc];history.append(letter)
  out.append(tuple(row))
 return tuple(out)

def probability(p,text):
 # Independent literal latent-variable sum of the declared two-body source.
 a=p['a'];ls=p['lengths']
 if len(text)!=2 or list(map(len,text))!=ls or any(type(x)!=int or not 0<=x<a for row in text for x in row):return Fraction(0)
 if text[0][0]!=text[1][0] or text[0][1]==text[1][1]:return Fraction(0)
 value=Fraction(1,a*a*(a-1))
 for t in range(2,max(ls)):
  mass=Fraction(0)
  for b in range(a):
   z=Fraction(1,a)
   for row in text:
    if t<len(row):z*=Fraction(22,25) if row[t]==b else Fraction(3,25*(a-1))
   mass+=z
  value*=mass
 return value

def canonical(v):
 m={};return tuple(m.setdefault(x,len(m)) for x in v)

def patterns(length,n):
 def rec(v,m):
  if len(v)==length:yield tuple(v);return
  for x in range(min(m+1,n)):yield from rec(v+[x],max(m,x+1))
 yield from rec([],0)

def legal(p,B,R,actions,deck):
 n,a,k=p['n'],p['a'],p['k']
 if sorted(deck)!=list(range(n)) or len(actions)!=a:return False
 if p['law']=='R':
  if tuple(B)!=tuple(range(0,n-1,2)) or tuple(R)!=tuple(2*j for j in range(a)):return False
  jx=((len(B)//2)*2*k+(n//2))//(2*(n//2))
 else:
  if k%2 or len(R)!=a or len(set(R))!=a or tuple(B)!=tuple(R):return False
  if any((x+1)%n in B for x in B) or sum((R[(j+1)%a]-R[j])%n for j in range(a))!=n:return False
  jx=k//2
 for U in actions:
  if sorted(U)!=list(range(n)):return False
  T=[(x-1)%n for x in U];pairs=[]
  for x,y in enumerate(T):
   if T[y]!=x:return False
   if x!=y and (x in B)!=(y in B):return False
   if x<y:pairs.append((x,y))
  if len(pairs)!=k or sum(x in B for x,y in pairs)!=jx:return False
 return True
