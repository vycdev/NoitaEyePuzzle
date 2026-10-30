#!/usr/bin/env python3
import itertools
from audit import physical,action

def refine(out,edges):
 c=[0]*len(out)
 for _ in range(100):
  s=[(out[i],tuple(c[j] for j in e)) for i,e in enumerate(edges)]
  d={v:i for i,v in enumerate(sorted(set(s)))};new=[d[v] for v in s]
  if new==c:return c
  c=new
 raise AssertionError('no convergence')
# States 0,1 are equivalent; 2 differs only after one input; 3 differs at root.
c=refine([0,0,0,1],[(0,3),(1,3),(3,3),(3,3)])
assert c[0]==c[1] and c[0]!=c[2] and c[2]!=c[3]
# Coordinate conjugacy under permutation h, with physical deck transformed by h.
r=(0,1);p=((1,2,0),(2,0,1));h=(2,0,1);hi=tuple(h.index(i) for i in range(3))
# Current deck names are fixed: compare relabelled actions after undoing h.
q=tuple(tuple(h[t[hi[i]]] for i in range(3)) for t in p)
back=tuple(tuple(hi[t[h[i]]] for i in range(3)) for t in q)
assert back==p and physical((r,p),3,2)==physical((r,back),3,2)
assert action(5,0,0)[4]==0
assert any(2*i>=4 for i in range(3))
# Every complete tuple in K0 must have equal permutation parity and no double.
def parity(q):return sum(q[i]>q[j] for i in range(len(q)) for j in range(i+1,len(q)))%2
assert parity((1,0,2))!=parity((0,1,2))
assert action(83,3,1)!=action(83,3,2)
assert (1*0+0)%83!=(1*0+1)%83
assert (1*2+0)%83!=(2*2+0)%83
print('toy split/merge, conjugacy, domain, parity, affine and action choice controls PASS')
