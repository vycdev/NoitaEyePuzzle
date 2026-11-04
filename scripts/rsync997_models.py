"""Small complete-key clocked windows and true3-synchronizing puzzle members.

Secret key is affine output naming(m,b) and an additive salt q. Letter order,
initial history000 and the context circuits are public, not freely fitted.
"""
from rsync997_common import *
IDS=['FC_SUM','FC_ALT','FC_END','FC_SQUARE','FC_CUBE','FC_PRODUCT','FC_TRIANGLE','FC_XOR','SY_SUM','SY_ALT','SY_END','SY_SQUARE','SY_CUBE','SY_PRODUCT','SY_TRIANGLE','SY_XOR']
AA=[27,30,27,30,27,30,27,30]*2
DOMAIN=82*41*83
NEAREST=['IM31-PIPE_SUM','IM31-PIPE_ALT','IM31-PIPE_ENDPOINT','764-DIELECTRIC_FIR32','327','IM27-LAT','M71-TD','IM28-LAGXOR']*2
NEW=[False,False,False,True,True,True,True,True]*2

def unpack(key):return 1+key//(41*83),(key//83)%41,key%83
def context(j,h):
 x,y,z=[a+1 for a in h];j%=8
 if j==0:return x+2*y+3*z
 if j==1:return x-2*y+3*z
 if j==2:return z-x+2*y*y
 if j==3:return x*x+2*y*y+3*z*z
 if j==4:return x*x*x+2*y*y*y+3*z*z*z
 if j==5:return x*y+2*y*z+3*x*z
 if j==6:return x*(x+1)//2+3*y*(y+1)//2+5*z*(z+1)//2
 if j==7:return((x*37)^(y*71)^(z*113))+x*z
 raise ValueError(j)
def raw(j,a,h,t,q):
 if j<8:
  u=(a+context(j,h)+q)%41
  if t%2:return 82 if u==40 and(h[0]+h[2])%2 else 41+u
  return u
 return(a+context(j,h)+q)%83

def encode(j,key,pt):
 m,q,b=unpack(key);out=[]
 for row in pt:
  h=[0]*3;body=[]
  for t,a in enumerate(row):body.append((m*raw(j,a,h,t,q)+b)%83);h=h[1:]+[a]
  out.append(body)
 return out

def decode(j,key,ct):
 m,q,b=unpack(key);inv=pow(m,-1,83);out=[]
 for row in ct:
  h=[0]*3;body=[]
  for t,c in enumerate(row):
   r=(inv*(c-b))%83
   if j<8:
    if t%2:
     if r<41:return None
     u=40 if r==82 else r-41
    else:
     if r>40:return None
     u=r
    a=(u-context(j,h)-q)%41
   else:a=(r-context(j,h)-q)%83
   if a>=AA[j]or raw(j,a,h,t,q)!=r:return None
   body.append(a);h=h[1:]+[a]
  out.append(body)
 return out

def facts(ct,src):
 co=collections.Counter(flatten(ct));num=83*sum(v*v for v in co.values())-1027**2
 copies=[pattern(ct[i][s:s+n])==pattern(ct[j][t:t+n])for i,s,j,t,n in src['pairs']]
 forks=[ct[i][:n]==ct[j][:n]and ct[i][n]!=ct[j][n]for i,j,n in TREE]
 mask=[a==b for a,b in zip(ct[0][:49],ct[1][:49])]
 checks=dict(shifted_isomorphs=sum(copies)>=16,opening_forks=all(forks),no_adjacent_doubles=all(a!=b for row in ct for a,b in zip(row,row[1:])),all_83_labels=len(co)==83,flatness=0<=num<=159644,full_E1_W1_mask=mask==MASK)
 return dict(compatible=all(checks.values()),checks=checks,shifted_copies=sum(copies),copy_passes=copies,labels=len(co),doubles=sum(a==b for row in ct for a,b in zip(row,row[1:])),flatness_numerator=num,mask_matches=sum(a==b for a,b in zip(mask,MASK)),histogram=[co[i]for i in range(83)])
