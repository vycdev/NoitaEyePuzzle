"""Independent step188 primitives, specified before producer code consultation."""
from itertools import combinations, permutations, product
from collections import deque
from math import factorial

def compose(f,g): return tuple(f[g[x]] for x in range(len(f)))
def swap(n,p):
 a=list(range(n)); x,y=p; a[x],a[y]=a[y],a[x]; return tuple(a)
def action(S, pairs):
 u=tuple(S)
 for pair in pairs: u=compose(u,swap(len(S),pair))
 return u

def dependencies(read, actions, bodies):
 n=len(actions[0]); Q=[set() for _ in actions]; I=set()
 for body in bodies:
  prefix=tuple(range(n))
  for t,a in enumerate(body):
   I.add(prefix[read[a]])
   suffix=tuple(range(n))
   for i in range(t-1,-1,-1):
    b=body[i]; Q[b].add(suffix[read[a]])
    suffix=compose(actions[b],suffix)
   prefix=compose(prefix,actions[a])
 return Q,I

def layers(Q, pairs, n):
 result=[]
 for j in range(len(pairs)):
  suffix=tuple(range(n))
  for p in pairs[j+1:]: suffix=compose(suffix,swap(n,p))
  result.append({suffix[q] for q in Q})
 return result

def choices(S,pairs,Q,reader,bank):
 n=len(S); ls=layers(Q,pairs,n); free=[j for j,p in enumerate(pairs) if not set(p)&ls[j]]
 if not free:return None,[],[tuple(action(S,pairs))]
 j=min(free,key=lambda k:(len(ls[k]),k)); options=[];seen=set()
 for p in combinations(sorted(set(range(n))-ls[j]),2):
  pp=list(pairs);pp[j]=p; u=action(S,pp)
  if reader in (u[r] for r in bank) or u in seen:continue
  seen.add(u);options.append((p,u))
 return j,free,options

def closure(read,acts):
 paths={r:(a,()) for a,r in enumerate(read)}; todo=deque(paths)
 while todo:
  q=todo.popleft()
  for a,u in acts:
   x=u[q]
   if x not in paths:
    root,w=paths[q]; paths[x]=(root,w+(a,));todo.append(x)
 return paths

def physical(deck,read,actions,word):
 # scatter card labels along inverse action, not a pull update
 positions=[0]*len(deck)
 for site,label in enumerate(deck): positions[label]=site
 out=[]
 for a in word:
  out.append(positions.index(read[a]))
  inverse=[0]*len(deck)
  for site,dest in enumerate(actions[a]): inverse[dest]=site
  positions=[inverse[p] for p in positions]
 return tuple(out)

def paired(k,l):
 d,r,u=k; e,s,v=l
 seen=set(); layers_=[((r[a],s[a]),(a,)) for a in range(len(r))]
 while layers_:
  nxt=[]
  for (x,y),word in layers_:
   if (x,y) in seen:continue
   seen.add((x,y))
   if d[x]!=e[y]:return word,len(seen)
   for a in range(len(r)):nxt.append(((u[a][x],v[a][y]),(a,)+word))
  layers_=nxt
 return None,len(seen)

def complete_decks(k,l):
 d,r,u=k;e,s,v=l; seen={(tuple(d),tuple(e))};todo=deque(seen);equal=True
 while todo:
  x,y=todo.popleft()
  if any(x[r[a]]!=y[s[a]] for a in range(len(r))):equal=False
  for a in range(len(r)):
   z=(tuple(x[i] for i in u[a]),tuple(y[i] for i in v[a]))
   if z not in seen:seen.add(z);todo.append(z)
 return equal,len(seen)

def capability():
 n=3; ps=list(permutations(range(n)));r=(0,1);checked=0
 for us in product(ps,repeat=2):
  for vs in product(ps,repeat=2):
   for d in ps:
    k=(tuple(range(n)),r,us);l=(d,r,vs)
    w,_=paired(k,l); eq,_=complete_decks(k,l)
    assert (w is None)==eq
    if w is not None:assert physical(*k,w)!=physical(*l,w)
    checked+=1
 return checked
if __name__=='__main__': print('exhaustive paired bank checks',capability())
