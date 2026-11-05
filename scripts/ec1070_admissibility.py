"""Independent vector census of1058 universal no-double key restrictions."""
from ec1070_common import *
import numpy as np

def main():
 clock('stage1_independent_admissibility')
 records=[];bank=np.array([83*a//27 for a in range(27)]);inbank=np.zeros(83,dtype=bool);inbank[bank]=True
 powers=np.array([pow(2,e,83)for e in range(82)]);inverse=np.array([pow(int(m),-1,83)for m in powers])
 for name in NA:
  k,u,v=np.indices((82,82,82),dtype=np.int64).reshape(3,-1);k+=1;initial=len(k)
  for a in range(27):
   for b in range(27):
    if len(k)==0:break
    if name in NA[:5]:
     if name=='AQ82':e=u*(a+1)+v*b*b;h=u*b+v*b*b
     elif name=='AT82':e=u*(a+1)+v*b*(b+1)//2;h=u*b*(b+1)//2+v*(b%3)
     elif name=='ABIT82':e=u if b%2==0 else v;h=(v if b%2==0 else u)*b
     elif name=='AQ41':e=2*(u*(a+1)+v*b*b);h=u*b+v*b*b
     else:e=41*((a+b+u)%2);h=u*b*(b+1)//2+v*(b%3)
     t=k*(1+(a+h)%82)%83
     # An independent inverse-position test replaces forward image sets.
     pre=(inverse[e%82]*(bank[a]-t))%83;keep=~inbank[pre]
    else:
     blocks=7 if name=='S3C7C41'else 13;n=6*blocks;tail=83-n;shift=(k*(a+1)+u*b)%blocks
     target=int(bank[a]);r=(v*(a+1)+u*b*b)%3;s=(a+b+v)%2;active=(a+b+u)%blocks
     if target>=n:
      pre=n+(target-n-k*(a+1)-v*b)%tail;keep=~inbank[pre]
     else:
      target_block,site=divmod(target,6);ii,jj=divmod(site,2);block=(target_block-shift)%blocks
      acting=np.ones(len(k),dtype=bool)if name=='S3C7C41'else block==active
      ss=np.where(acting,s,0);rr=np.where(acting,r,0);j=(jj-ss)%2;i=(ii-np.where(j==0,rr,-rr))%3
      pre=6*block+2*i+j;keep=~inbank[pre]
    k,u,v=k[keep],u[keep],v[keep]
   if len(k)==0:break
  cores=[int((((kk-1)*82+uu)*82+vv)*83)for kk,uu,vv in zip(k,u,v)]
  records.append(dict(machine=name,core_tuples_examined=initial,q_independent=True,admissible_core_keys=cores,admissible_core_count=len(cores),admissible_keys=83*len(cores),method='Vectorized inverse-site collision predicate, independent of native forward-image enumeration. Full551368core Cartesian domain; every83reset q has identical admissibility.'))
  print(name,len(cores)*83,flush=True)
 write(R/'INDEPENDENT_ADMISSIBILITY1070.json',dict(machines=records,source=pin(Path(__file__))))
 clock('stage1_independent_admissibility_complete')
if __name__=='__main__':main()
