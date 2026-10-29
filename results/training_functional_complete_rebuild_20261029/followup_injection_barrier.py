"""Exhaust the N=3 legal classes, including all-word paired-state injection."""
import itertools as it,json,time
from collections import deque
from primitives import action,alternatives,reverse_dependencies,prefix_dependencies,physical_count,closure
from validators import equivalent

def site_equivalent(d,a,e,b,readers):
 seen={(r,r) for r in readers};q=deque(seen)
 while q:
  x,y=q.popleft()
  if d[x]!=e[y]:return False
  for u,v in zip(a,b):
   z=(u[x],v[y])
   if z not in seen:seen.add(z);q.append(z)
 return True

def main():
 t=time.monotonic();n=3;ps=list(it.permutations(range(n)));pairs=list(it.combinations(range(n),2));fs=list(it.product(pairs,repeat=2));words=[w for k in range(4) for w in it.product(range(2),repeat=k)]
 classes=members=pairchecks=fullclasses=unknown=0
 for s in ps:
  for f0,f1 in it.product(fs,repeat=2):
   actions=(action(s,f0),action(s,f1))
   for readers in it.permutations(range(n),2):
    if any(actions[a][r]==readers[a] for a in range(2) for r in readers):continue
    for w in words:
     I,Q=reverse_dependencies([w],readers,actions);assert (I,Q)==prefix_dependencies([w],readers,actions)
     choices=[list(alternatives(s,f,Q[a],readers[a],readers)[3]) for a,f in enumerate((f0,f1))]
     full=len(closure(readers,choices))==n; fullclasses+=full;unknown+=not full
     for d in ps:
      keys=[(e,u) for e in ps if all(e[x]==d[x] for x in I) for u in it.product(*choices)]
      assert len(keys)==physical_count(n,I,choices) and len(set(keys))==len(keys)
      for (x,u),(y,v) in it.combinations(keys,2):
       eq=site_equivalent(x,u,y,v,readers);assert eq==equivalent(x,u,y,v,readers)
       if full:assert not eq
       pairchecks+=1
      classes+=1;members+=len(keys)
 print(json.dumps({'training_classes_including_all_decks':classes,'physical_members':members,'allword_pairs':pairchecks,'full_closure_training_words':fullclasses,'deficient_closure_training_words':unknown,'seconds':round(time.monotonic()-t,3),'status':'PASS'}))
if __name__=='__main__':main()
