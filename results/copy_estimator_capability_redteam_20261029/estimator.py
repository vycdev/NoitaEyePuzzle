from fractions import Fraction as F
from collections import defaultdict

def fit(rows):
 pool=defaultdict(list)
 for x,y in rows:pool[x].append(F(y))
 if not pool:raise ValueError('empty training')
 blocks=[]
 for x,ys in sorted(pool.items()):
  blocks.append([[x],sum(ys,F()),len(ys)])
  while len(blocks)>1 and blocks[-2][1]/blocks[-2][2]>blocks[-1][1]/blocks[-1][2]:
   b=blocks.pop();a=blocks.pop();blocks.append([a[0]+b[0],a[1]+b[1],a[2]+b[2]])
 return [(x,s/n) for xs,s,n in blocks for x in xs]

def predict(curve,x):
 if x<=curve[0][0]:return curve[0][1]
 if x>=curve[-1][0]:return curve[-1][1]
 for (a,u),(b,v) in zip(curve,curve[1:]):
  if a<=x<=b:return u+(v-u)*F(x-a,b-a)
 raise AssertionError

def grid(y):return min(range(6),key=lambda k:(abs(y-F(k,10)),k))
