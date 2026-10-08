"""Finite synthetic equivalence check for cumulative-count identities."""
import importlib.util, random
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
solver_path=ROOT/'results/fixed_insertion_exact_v2/solver.py'
spec=importlib.util.spec_from_file_location('fixed_solver',solver_path)
solver=importlib.util.module_from_spec(spec);spec.loader.exec_module(solver)

def encrypt(deck,k,key,text):
 d=list(deck);out=[]
 for ch in text:
  c=d[key[ch]];out.append(c);d.pop(key[ch]);d.insert(k,c)
 return out

def run():
 rng=random.Random(44037);checks=[];count_first=count_repeat=0
 for n in range(3,8):
  for k in sorted({0,n-1,n//2}):
   for rep in range(3):
    deck=list(range(n));rng.shuffle(deck)
    ranks=rng.sample(range(n),min(4,n));alphabet='ABCD'[:len(ranks)];key=dict(zip(alphabet,ranks))
    texts=['A'+''.join(rng.choice(alphabet) for _ in range(23)) for _ in range(3)]
    cbs=[encrypt(deck,k,key,t) for t in texts]
    pivot=cbs[0][0];assert all(cb[0]==pivot for cb in cbs)
    after=list(deck);z=after.pop(key['A']);after.insert(k,z);assert z==pivot
    labels, _=solver.exprs(cbs[0],n)
    side={lab:int(after.index(lab)<k) for lab in labels}
    left=after[:k];right_outer=list(reversed(after[k+1:]))
    for cb in cbs:
     _,forms=solver.exprs(cb,n);d=list(deck);seen={}
     # Repeated affine rank equality, checked against literal initial-deck replay.
     for t,c in enumerate(cb):
      rank=d.index(c);f=forms[t]
      if f is not None:
       a,co=f;pred=a+sum(v*side[x] for x,v in co.items())
       assert pred==rank,(n,k,rep,t,pred,rank)
       count_repeat+=1
      d.pop(rank);d.insert(k,c);seen[c]=t
     # First-occurrence cumulative subset count after shared first pivot.
     d=after[:];emitted={pivot}
     for t,c in enumerate(cb[1:],1):
      if c not in emitted:
       if c in left:
        seq=left;u=set(left)-emitted
        q=sum(x in u for x in seq[:seq.index(c)])
        pred=q
       else:
        seq=right_outer;u=set(right_outer)-emitted
        q=sum(x in u for x in seq[:seq.index(c)])
        pred=n-1-q
       rank=d.index(c);assert pred==rank,(n,k,rep,t,pred,rank)
       count_first+=1
      rank=d.index(c);d.pop(rank);d.insert(k,c);emitted.add(c)
    checks.append({'N':n,'k':k,'replicate':rep,'bodies':len(cbs)})
 return {'status':'PASS','configurations':len(checks),'first_event_equalities':count_first,
         'affine_repeat_equalities':count_repeat,'cases':checks}
if __name__=='__main__':
 import json
 print(json.dumps(run(),indent=2))
