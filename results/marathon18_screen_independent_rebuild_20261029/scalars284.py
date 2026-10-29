#!/usr/bin/env python3
"""Opening-masked Pearson b and C6, using exact integer numerators."""
from fractions import Fraction

OPEN=(24,24,24,5,9,5,20,20,20)
def measure(bodies):
 hist=[[0]*83 for _ in bodies]
 for a,body in enumerate(bodies):
  for v in body[OPEN[a]:]:hist[a][v]+=1
 n=[sum(h) for h in hist];N=sum(n)
 if not N:return {'b':None,'C6':None}
 pooled=[sum(h[v] for h in hist) for v in range(83)]
 b=Fraction(83*sum(x*x for x in pooled),N)-N
 c6=sum((sum((83*hist[i][v]-n[i])*(83*hist[j][v]-n[j]) for v in range(83)) for i in range(9) for j in range(i+1,9)),0)
 c6=Fraction(2*c6,83*N)
 assert b==Fraction(sum((83*x-N)**2 for x in pooled),83*N)
 return {'b':[b.numerator,b.denominator],'C6':[c6.numerator,c6.denominator]}
if __name__=='__main__':
 assert measure([[] for _ in range(9)])=={'b':None,'C6':None}
 a=measure([[i%83 for i in range(100)] for _ in range(9)])
 assert a['b'] is not None;print('PASS rational Pearson identity and empty denominator')
