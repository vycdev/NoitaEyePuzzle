from fractions import Fraction as F
from itertools import product
from estimator import fit,predict,grid
from selector import graph,bfs,hits

def optimum(y):
 n=len(y);best=None
 for mask in range(1<<(n-1)):
  chunks=[];a=0
  for k in range(n-1):
   if mask>>k&1:chunks.append(y[a:k+1]);a=k+1
  chunks.append(y[a:]); means=[sum(c,F())/len(c) for c in chunks]
  if any(a>b for a,b in zip(means,means[1:])):continue
  loss=sum((v-m)**2 for c,m in zip(chunks,means) for v in c)
  best=loss if best is None else min(best,loss)
 return best
cases=0
for n in range(1,6):
 for v in product(range(3),repeat=n):
  y=list(map(F,v));curve=fit(enumerate(y));loss=sum((y[i]-curve[i][1])**2 for i in range(n))
  assert loss==optimum(y);cases+=1
assert fit([(1,F(0)),(1,F(1)),(2,F(0))])==[(1,F(1,3)),(2,F(1,3))]
assert predict([(0,F(0)),(10,F(1,2))],5)==F(1,4)
assert grid(F(1,20))==0
assert abs(F(7,100))<=F(7,100) and not abs(F(701,10000))<=F(7,100)
assert graph([4,4,4],[(0,1,0,0,4),(1,2,0,0,4),(0,2,0,0,4)])==(12,4,8)
assert bfs([4,4,4],[(0,1,0,0,4),(1,2,0,0,4),(0,2,0,0,4)])==(12,4,8)
assert graph([2,2],[])==(0,0,0)
a=list(range(8))*5;b=[x+20 for x in a];assert (0,1,0,0,40) in hits([a,b])
print('PASS',cases,'brute partition optima; graph triangle; empty; boundary; selector')
from branches import export,discrepancy
from pathlib import Path
p=Path(__file__).parent/'generated'/'branch_rehearsal.json'
assert export([{'uid':'a'}],{'a'},p)['status']=='COMPLETE'
assert export([] ,{'a'},p)['missing']==['a']
assert export([{'uid':'a'},{'uid':'a'}],{'a'},p)['duplicates']==1
assert discrepancy(p,'synthetic fault')['status']=='DISCREPANCY'
p.unlink()
print('PASS complete/missing/duplicate/discrepancy exporters')
from audit import returns,no_leak
assert returns([[0,1,2],[0,3,4]])==[0]*64
try:no_leak([{'split':'train','source_trial':1},{'split':'test','source_trial':1}])
except AssertionError:pass
else:raise AssertionError('source leakage')
# Production graph rank and fitting on known repeated exemplar with an overlap cycle.
x0=graph([4,4,4],[])[2];x1=graph([4,4,4],[(0,1,0,0,4)])[2];x2=graph([4,4,4],[(0,1,0,0,4),(1,2,0,0,4),(0,2,0,0,4)])[2]
assert (x0,x1,x2)==(0,4,8)
curve=fit([(x0,F(0)),(x1,F(1,10)),(x2,F(2,10))]);assert predict(curve,6)==F(3,20)
assert hits([list(range(20)),list(range(40,60))])==[]
print('PASS zero return, source leakage, known graph increments and predictions, short copy')
