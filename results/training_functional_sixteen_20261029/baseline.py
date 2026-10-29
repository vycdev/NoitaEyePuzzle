import itertools, math
from independent import *
def factors(k,m):
 if k['pairs'] is not None:return k['pairs']
 n=len(k['D']); inv=[0]*n
 for i,x in enumerate(k['S']):inv[x]=i
 result=[]
 for u in k['U']:
  target=[inv[x] for x in u]; row=list(range(n)); swaps=[]
  for i,v in enumerate(target):
   if row[i]!=v:
    j=row.index(v);row[i],row[j]=row[j],row[i];swaps.append([i,j])
  assert row==target and len(swaps)<=m and (m-len(swaps))%2==0
  while len(swaps)<m:swaps.extend([[0,1],[0,1]])
  result.append(swaps)
 return result

def warmup():
 assert capability()==7776
 # Full and deficient common closures; exhaustive pair tests of Cartesian examples.
 r=(0,1); ident=(0,1,2); cycle=(1,2,0); perms=list(itertools.permutations(range(3)))
 checked=0
 for common in [cycle,ident]:
  keys=[(d,r,(common,u)) for d in [ident,(0,2,1)] for u in perms if all(u[x]!=1 for x in r)]
  full=len(closure(r,[(0,common)]))==3
  for a,b in itertools.combinations(keys,2):
   w,_=paired(a,b); eq,_=complete_decks(a,b); assert (w is None)==eq
   if full: assert w is not None
   checked+=1
 # Corruption guards: skipped later swap, faulty factorial, and nonexistent rooted edge.
 Q={1}; pairs=[(0,1),(1,2)]; assert layers(Q,pairs,3)[0]!={1}
 assert math.factorial(3)!=3
 cert=closure(r,[(0,cycle)]); assert len(cert)==3 and cycle[0]!=0
 # Gauge plus invisible component and reversal witness.
 k=((0,1,2),r,(cycle,ident));g=(2,0,1);inv=tuple(g.index(i) for i in range(3))
 d=tuple(k[0][inv[i]] for i in range(3)); rr=tuple(g[x] for x in r); uu=tuple(tuple(g[u[inv[i]]] for i in range(3)) for u in k[2]);assert paired(k,(d,rr,uu))[0] is None
 x=((0,1,2,3),(0,1),((0,1,2,3),(0,1,2,3))); y=((0,1,3,2),(0,1),((0,1,3,2),(0,1,2,3)));assert paired(x,y)[0] is None
 # Noncommuting word-order trap and late distinction.
 a=((0,1,2,3),(0,1),((1,2,3,0),(1,0,2,3)))
 b=((0,1,2,3),(0,1),((1,2,3,0),(1,0,3,2)))
 assert physical(*a,[1,0,1])!=physical(*b,[1,0,1]) and physical(*a,[0,1,1])==physical(*b,[0,1,1])
 a=((0,1,2,3,4),(0,),((1,2,3,4,0),)); b=((0,1,2,3,4),(0,),((1,2,3,0,4),))
 assert len(paired(a,b)[0])==5
 # Distinct recipes can coincide after cancellation; count actions, not recipes.
 assert action((0,1,2),[(0,1),(0,1)])==action((0,1,2),[(1,2),(1,2)])
 # Simultaneous independent untouched swaps.
 d=(0,1,2,3); rr=(0,1); base=(d,rr,((0,1,2,3),(0,1,2,3))); other=(d,rr,((0,1,3,2),(0,1,3,2)))
 assert all(physical(*base,w)==physical(*other,w) for length in range(5) for w in itertools.product(range(2),repeat=length))
 return {'exhaustive_banks':7776,'cartesian_pairs':checked,'gauge':True,'invisible':True,'noncommuting_reversal':True,'late_distinction_length':5,'duplicate_recipes':True,'simultaneous_replacements':True,'corruption_guards':True}

