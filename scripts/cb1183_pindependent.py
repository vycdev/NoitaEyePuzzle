"""Independent physical re-encrypter: no model/solver/catalogue imports."""
from cb1183_common import *
def replay(name,key,sigma,pt):
 charts=[]
 for body in range(len(pt)):
  if body==0:charts.append(list(range(83)))
  else:
   exponent=2*body+1
   while math.gcd(exponent,82)!=1:exponent+=1
   charts.append([(pow((x+3*body)%83,exponent,83)+body*body)%83 for x in range(83)])
 def reciprocal(x):
  if x==0:return 0
  return next(v for v in range(1,83) if x*v%83==1)
 out=[]
 perms=list(itertools.permutations((0,1,2)))
 for b,row in enumerate(pt):
  dst=[]
  for t,a in enumerate(row):
   k=key[(t if t<49 else t-ALIGN[b])%17];x=pow(a+1,5,83)
   if name=='POLEFIX17':y=(reciprocal((x-k[0])%83)+k[1])%83
   else:
    y=x
    if x<81:
     y=0;z=x
     for d in range(4):y+=perms[k[d]][z%3]*(3**d);z//=3
    y=(y+k[4])%83
   dst.append(sigma[charts[b][y] if t>=49 else y])
  out.append(dst)
 return out
