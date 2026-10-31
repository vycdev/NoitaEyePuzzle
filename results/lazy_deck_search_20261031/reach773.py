print('773_REACH_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
import sys;from pathlib import Path;sys.path.insert(0,str(Path(__file__).resolve().parent))
from common773 import *
# A deliberately favorable, representation-based volume upper bound. Count
# shuffle transposition distance exactly; relax reader injectivity in numerator.
def conv(p,q):
 r=[0]*(len(p)+len(q)-1)
 for i,x in enumerate(p):
  for j,y in enumerate(q):r[i+j]+=x*y
 return r
rows=[]
for n,a,m in [(83,27,8),(83,30,8),(83,27,16)]:
 stir=[1]
 for j in range(1,n+1):
  nxt=[0]*(j+1)
  for c,x in enumerate(stir):nxt[c]+=(j-1)*x;nxt[c+1]+=x
  stir=nxt
 sh=[stir[n-d] for d in range(n)]
 reader=[math.comb(a,j)*(n-1)**j for j in range(a+1)]
 u=a*m;q=math.comb(n,2);pair=[math.comb(u,j)*(q-1)**j for j in range(u+1)]
 coeff=conv(conv(sh,reader),pair);den=math.factorial(n)*math.perm(n,a)*q**u;cum=0;needed=None
 for radius,count in enumerate(coeff):
  cum+=count
  if needed is None and cum*2**40>=den:needed=radius
 def upper(r):return min(0.,math.log2(sum(coeff[:r+1]))-math.log2(den))
 rows.append(dict(n=n,a=a,m=m,raw_recipe_bits=math.log2(den),maximum_unit_distance=n-1+a+u,minimum_radius_uniform_recipe_relaxation=needed,log2_volume_fraction_upper_r64=upper(64),mass_target=2.**-40))
save('REACH_ARITHMETIC.json',dict(rows=rows,meaning='In a uniform raw ordered-recipe representation, this deliberately relaxed ball still needs the displayed radius before2^40 independent checks can expect one hit. The numerator relaxes reader injectivity and ignores no-double rejection; site conjugation and duplicate factorizations overcount. The actual TC law is nonuniform, so this is not an actual-prior bound or Eye key-bit claim. The universal necessary scale statement is a basin prior mass of about2^-40 per cheap independent check. Sequential accepted move dose is not this minimum-distance radius. K0 actual law uses8 core pairs per letter; the task N83/A27/m16 arithmetic is shown separately.'))
print(rows,flush=True)
