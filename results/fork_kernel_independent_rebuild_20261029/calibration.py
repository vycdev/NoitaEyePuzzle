import json,itertools,collections
import numpy as np
from pathlib import Path
from full import groups
from rebuild import clocks,features,prob
R=Path(__file__).resolve().parent;G=R/'generated';b=np.array(json.load(open(G/'fit.json'))['coefficients']);z=collections.defaultdict(lambda:[0,0,0.])
for q in groups():
 for i,j in itertools.combinations(range(9),2):
  h=clocks(q['pt'][i],q['pt'][j]);p=prob(features(h),b)
  for r,v in zip(h,p):
   lag,a,jpre,jcur,g,t=r;bucket=str(jpre) if jpre<=4 else ('5-8' if jpre<=8 else '9+');k=(q['split'],a,bucket);v0=z[k];v0[0]+=1;v0[1]+=q['ct'][i][t]==q['ct'][j][t];v0[2]+=float(v)
out=[{'split':k[0],'agree':k[1],'j_pre_bucket':k[2],'n':v[0],'observed_rate':v[1]/v[0],'predicted_rate':v[2]/v[0]} for k,v in sorted(z.items())];(G/'calibration.json').write_text(json.dumps(out,indent=2)+'\n');print('calibration rows',len(out))
