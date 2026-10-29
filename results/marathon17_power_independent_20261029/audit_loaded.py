import math,json,pathlib,sys
from fractions import Fraction
import numpy as np
from scipy.stats import beta
D=pathlib.Path(__file__).parent

def scalar(d):
 if any(not math.isfinite(float(v)) for v in d):raise ValueError('invalid')
 pos=sum(int(v>1e-12) for v in d);neg=sum(int(v< -1e-12) for v in d);n=pos+neg
 return Fraction(sum(math.comb(n,k) for k in range(pos,n+1)),2**n)
def scalar_holm(p):
 order=sorted(range(3),key=lambda i:(p[i],i)); out=[None]*3; h=Fraction(0)
 for rank,i in enumerate(order):h=max(h,p[i]*(3-rank));out[i]=min(Fraction(1),h)
 return out

def audit(path,n,count):
 x=dict(np.load(path/f'n{n}.npz')); rows=json.loads((path/f'n{n}.json').read_text()); B=len(x['p_e']); assert B==rows[0]['B']; totals=[[0,0,0] for _ in range(3)]; sums=[[0.,0.] for _ in range(3)]; contains=[0]*3
 for j in range(B):
  pe=scalar_holm([scalar(x[f'de_{i}'][j]) for i in range(3)]);ps=scalar_holm([scalar(x[f'ds_{i}'][j]) for i in range(3)])
  if j<count:
   assert np.allclose(x['p_e'][j],list(map(float,pe)),rtol=0,atol=1e-15) and np.allclose(x['p_s'][j],list(map(float,ps)),rtol=0,atol=1e-15)
  for i in range(3):
   de=x[f'de_{i}'][j];ds=x[f'ds_{i}'][j];me=sum(map(float,de))/n;ms=sum(map(float,ds))/n
   ed=pe[i]<Fraction(1,100) and me>0;sd=ps[i]<Fraction(1,100) and ms>0
   totals[i][0]+=ed;totals[i][1]+=sd;totals[i][2]+=ed and sd;sums[i][0]+=me;sums[i][1]+=ms
   ns=sorted(x[f'ns_{i}'][j]);contains[i]+=ns[math.ceil(.025*n)-1]<=66<=ns[math.ceil(.975*n)-1]
 for i,row in enumerate(rows):
  assert totals[i]==[row['e8_count'],row['s2_count'],row['joint_count']];assert abs(sums[i][0]/B-row['mean_e8'])<1e-12 and abs(sums[i][1]/B-row['mean_s2'])<1e-12;assert contains[i]==row['s2_66_containment']
  assert abs((float(beta.ppf(.05,totals[i][2],B-totals[i][2]+1)) if totals[i][2] else 0)-row['lower95'])<1e-14
 return {'n':n,'all_verdicts':B*3,'scalar_p_exact_checked':count*3*2,'status':'PASS'}
if __name__=='__main__':
 path=D/'generated'/sys.argv[1]; print(json.dumps([audit(path,n,int(sys.argv[2])) for n in (32,64)],indent=2))
