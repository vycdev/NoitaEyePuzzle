import math, pathlib, json, hashlib
from fractions import Fraction
import numpy as np
import rebuild as r

def oracle(n,k):
 # Recursive fair-coin tree coefficients, independent of math.comb.
 row=[1]
 for _ in range(n):row=[1]+[row[i-1]+row[i] for i in range(1,len(row))]+[1]
 return Fraction(sum(row[k:]),2**n)
for n in range(65):
 for k in range(n+1): assert r.tail(n,k)==oracle(n,k) and r.LUT[n,k]==float(oracle(n,k))
a=np.array([[1e-12,-1e-12,1.00001e-12,-1.00001e-12,0.]])
p,pos,neg=r.sign(a); assert (pos[0],neg[0],p[0])==(1,1,.75)
assert r.sign(np.zeros((1,32)))[0][0]==1
p=np.array([[.001,.001,.003],[.003,.001,.002],[.005,.005,.005],[.01/3,.8,.9]])
h=r.holm(p); assert np.allclose(h[:3],[[.003,.003,.003],[.004,.003,.004],[.015,.015,.015]]) and not h[3,0]<.01
for bad in [np.array([[float('nan')]*3]),np.array([[1,2,0]])]:
 try:r.holm(bad);raise AssertionError('accepted invalid')
 except ValueError:pass
for n in [32,64]:
 # Reference 30/15, candidate 45/9 after centering; both differences strictly favorable.
 base=np.tile([30,.5,45,.2,288,864],(32,1)); cases=[base.copy() for _ in range(3)]
 counts,ex=r.run(n,719,128,cases); assert all(c['joint_count']==128 for c in counts)
 for i in range(3): assert np.all(ex[f'early_{i}']>=0) and np.all(ex[f'early_{i}']<=ex[f'ns_{i}'])
assert np.all(r.sign(np.zeros((128,64)))[0]==1)
print('PASS all sign counts through n64, ties, Holm, boundary, invalid inputs, feasible strong controls, self ties')
import compare
mock=[dict(arm=a,n=n,B=10,e8_count=1,s2_count=2,joint_count=1,joint_power=.1,lower95=.02,mean_e8=.1,mean_s2=15.,s2_66_containment=5) for n in [32,64] for a in r.ARMS]
assert compare.compare(mock,mock)==[]
for field in ['joint_count','joint_power','lower95','mean_s2','s2_66_containment']:
 mutated=[dict(x) for x in mock];mutated[0][field]+=1;assert compare.compare(mock,mutated)
try:compare.compare(mock,mock[:-1]);raise AssertionError('accepted missing')
except ValueError:pass
print('PASS comparator match/missing/count/bound/mean/containment corruption')
