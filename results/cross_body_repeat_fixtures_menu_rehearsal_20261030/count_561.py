import math, itertools, json
from collections import Counter
from functools import lru_cache

def norm(x): return json.dumps(json.loads(json.dumps(x)),sort_keys=True)
def eq(a,b):
 if norm(a)!=norm(b): raise AssertionError((a,b))

def count(counts,left=None,right=None):
 # State consists of remaining counts of ordinary interchangeable labels, the
 # previous ordinary label's remaining count, and the distinguished right label.
 counts={k:v for k,v in counts.items() if v}
 rr=counts.pop(right,0) if right is not None else 0
 prev=counts.pop(left,0) if left is not None and left != right else 0
 last_right=left is not None and left==right
 initial=tuple(sorted(counts.values()))
 @lru_cache(None)
 def f(others,prev,rr,last_right):
  if not others and not prev and not rr: return int(not last_right)
  total=0
  # Each distinct label at a given count is a separate possible next symbol.
  for k,m in Counter(others).items():
   arr=list(others);arr.remove(k)
   if prev: arr.append(prev)
   total+=m*f(tuple(sorted(arr)),k-1,rr,False)
  if rr and not last_right:
   arr=list(others)
   if prev: arr.append(prev)
   total+=f(tuple(sorted(arr)),0,rr-1,True)
  return total
 return f(initial,prev,rr,last_right)

def multi(c):
 v=math.factorial(sum(c.values()))
 for n in c.values(): v//=math.factorial(n)
 return v

def controls():
 cases=0
 # Enumerate each distinct word exactly once; boundary options include absent labels.
 for n in range(11):
  words=list(itertools.product(range(4),repeat=n))
  tally=Counter()
  for w in words:
   if any(a==b for a,b in zip(w,w[1:])): continue
   c=tuple(w.count(i) for i in range(4))
   for left in (None,0,4):
    for right in (None,0,1,4):
     if (w and (w[0]==left or w[-1]==right)) or (not w and left is not None and left==right): continue
     tally[(c,left,right)]+=1
  for c in itertools.product(range(n+1),repeat=4):
   if sum(c)!=n: continue
   for left in (None,0,4):
    for right in (None,0,1,4):
     got=count(dict(enumerate(c)),left,right); expected=tally[(c,left,right)]
     eq(expected,got);cases+=1
  print('brute total',n,'checks',cases,flush=True)
 for a in range(20):
  for b in range(20):
   if a+b==0: expected=1
   elif a==b: expected=2
   elif abs(a-b)==1: expected=1
   else: expected=0
   eq(expected,count({0:a,1:b}))
 print('two label closed form checks 400 PASS',flush=True)
 return cases
if __name__=='__main__':
 c=controls();d=count({0:37,1:36},2);den=multi({0:37,1:36});eq(1,d);eq(873065282167813104916,den)
 print(json.dumps({'brute_checks':c,'two_label_checks':400,'541':[d,den]},sort_keys=True))
