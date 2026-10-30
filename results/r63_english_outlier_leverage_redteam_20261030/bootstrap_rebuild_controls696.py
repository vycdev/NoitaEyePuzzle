import json,datetime,math
import numpy as np
from bootstrap696 import draws,q_draws
from rebuild696 import bootstrap_rebuild
books=[1400,1342,5186,11940,13691,13920,36190,7000,45046]
blocks=[]
for i in range(4096):
 blocks.append({'trial':i,'book':books[i%9],'language':'en' if i%9<3 else 'fi','R_6_3':{'value':32.51 if i%29==0 else 30 if i%4 else 40,'corner':i%7==0},'K0':{'value':None,'corner':False}})
m,_=draws(blocks)
a=q_draws(m,blocks,'all','R_6_3',True,None,'equal');b=bootstrap_rebuild(m,blocks,'all','R_6_3',True,None,'equal')
assert all((math.isnan(x) and y is None) or abs(x-float(y))<1e-12 for x,y in zip(a,b))
open('results/r63_english_outlier_leverage_redteam_20261030/BOOTSTRAP_REBUILD_CONTROLS.json','w').write(json.dumps({'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'status':'PARTIAL','blocks':4096,'draws':len(m),'independent_exact_rational_replay':'PASS','max_error':max(abs(x-float(y)) for x,y in zip(a,b) if y is not None),'limitations':'One synthetic scope and selection only; pilot/main reconstructions have not run.'},indent=2)+'\n');print('PASS bootstrap independent rebuild')
