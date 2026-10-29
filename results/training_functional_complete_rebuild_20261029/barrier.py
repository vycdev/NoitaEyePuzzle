import itertools as it, json, time
from primitives import *

def enc(deck,actions,readers,w):
    d=deck; out=[]
    for a in w:
        out.append(d[readers[a]])
        d=tuple(d[actions[a][i]] for i in range(len(d)))
    return tuple(out)

def run():
    t=time.monotonic(); n=3
    perms=list(it.permutations(range(n))); swaps=list(it.combinations(range(n),2)); recipes=list(it.product(swaps,repeat=2))
    words=[w for k in range(4) for w in it.product(range(2),repeat=k)]
    cases=members=0
    for s in perms:
      for f0,f1 in it.product(recipes,repeat=2):
       acts=[action(s,f0),action(s,f1)]
       for readers in it.permutations(range(n),2):
        if any(acts[a][r]==readers[a] for a in range(2) for r in readers): continue
        for w in words:
         I,Q=reverse_dependencies([w],readers,acts)
         assert (I,Q)==prefix_dependencies([w],readers,acts)
         choices=[]
         for a,f in enumerate((f0,f1)):
          layers,free,sel,found=alternatives(s,f,Q[a],readers[a],readers); choices.append(found)
          brute={acts[a]}
          if sel is not None:
           for pair in swaps:
            if not set(pair).isdisjoint(layers[sel]): continue
            ff=list(f); ff[sel]=pair; u=action(s,ff)
            if all(u[r]!=readers[a] for r in readers): brute.add(u)
          
          if set(found)!=brute: raise AssertionError((s,f,readers,w,Q[a],layers,sel,found,brute))
         count=0
         for d in perms:
          for replacement in it.product(*choices):
           for d2 in perms:
            if any(d[x]!=d2[x] for x in I): continue
            assert enc(d,acts,readers,w)==enc(d2,replacement,readers,w)
            count+=1
         assert count==len(perms)*physical_count(n,I,choices)
         cases+=1; members+=count
    # Nonidentity common shuffle makes a queried deck swap observable.
    s=(1,2,0); fs=[((0,1),(1,2)),((0,2),(1,2))]; acts=[action(s,f) for f in fs]
    readers=(0,1); w=(0,1,0); I,Q=reverse_dependencies([w],readers,acts)
    found=False
    for x in I:
     for y in set(range(3))-{x}:
      d=tuple(range(3)); e=list(d); e[x],e[y]=e[y],e[x]
      found |= enc(d,acts,readers,w)!=enc(tuple(e),acts,readers,w)
    assert found
    print(json.dumps({'cases':cases,'simultaneous_deck_members':members,'seconds':round(time.monotonic()-t,3),'status':'PARTIAL', 'remaining':'N=4 and real validator/finalizer exercises, paired-state all-word oracle'},indent=2))
if __name__=='__main__': run()
