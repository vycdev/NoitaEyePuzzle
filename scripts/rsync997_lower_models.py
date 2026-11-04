"""Complete remaining frozen diagnostic bounds: FC0/1/2 and SY1/2.

Each eight-member bank has a fixed exponent1..8; the FC bank also has a fixed
public clock rate. The finite secret is affine naming(m,b) and saltq0..40.
"""
from rsync997_common import *
TYPES=['FC0','FC1','FC2','SY1','SY2'];KS=[0,1,2,1,2];RATES=[1,2,4,5,7,11,13,17]
IDS=[f'{kind}_POWER{v+1}'for kind in TYPES for v in range(8)];AA=[27,30]*20
DOMAIN=82*41*83
VARIABLES={0:[24,25,26,27,32,33,34,35],1:[24,26,32,34],2:[24,25,32,33]}
def unpack(key):return 1+key//3403,(key//83)%41,key%83
def history(j,h):
 k=KS[j//8];p=41 if j<24 else 83
 return sum((i+1)*pow(a+1,j%8+1,p)for i,a in enumerate(h[-k:]if k else[]))%p

def raw(j,a,h,t,q):
 if j>=24:return(a+history(j,h)+q)%83
 u=(a+history(j,h)+q+(t//2)*RATES[j%8])%41
 flag=(t//2)%2 if KS[j//8]==0 else h[-1]%2
 return(82 if u==40 and flag else 41+u)if t%2 else u

def encode(j,key,pt):
 m,q,b=unpack(key);out=[]
 for row in pt:
  h=[0,0];body=[]
  for t,a in enumerate(row):body.append((m*raw(j,a,h,t,q)+b)%83);h=h[1:]+[a]
  out.append(body)
 return out

def decode(j,key,ct):
 m,q,b=unpack(key);inv=pow(m,-1,83);out=[]
 for row in ct:
  h=[0,0];body=[]
  for t,c in enumerate(row):
   r=inv*(c-b)%83
   if j>=24:a=(r-history(j,h)-q)%83
   else:
    if t%2:
     if r<41:return None
     u=40 if r==82 else r-41
    else:
     if r>40:return None
     u=r
    a=(u-history(j,h)-q-(t//2)*RATES[j%8])%41
   if a>=AA[j]or raw(j,a,h,t,q)!=r:return None
   body.append(a);h=h[1:]+[a]
  out.append(body)
 return out
