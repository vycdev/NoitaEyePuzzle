import json,datetime
import numpy as np
from bootstrap696 import draws,q_draws,interval
b=[{'trial':1,'language':'en','book':1400,'R_6_3':{'value':0,'corner':True},'K0':{'value':None,'corner':False}},{'trial':2,'language':'en','book':1400,'R_6_3':{'value':40,'corner':False},'K0':{'value':None,'corner':False}}]
m,g=draws(b,2000);m2,g2=draws(b,2000);assert np.array_equal(m,m2) and g==g2 and np.all(m.sum(axis=1)==2)
q=q_draws(m,b,'en','R_6_3',True,None,'allocation');assert set(q[~np.isnan(q)])=={1.0} and np.isnan(q).sum()>0
assert interval(q)['undefined']==int(np.isnan(q).sum())
q2=q_draws(m,b,'en','K0',True,None,'allocation');assert interval(q2)=={'undefined':2000,'n':0,'band':None}
open('results/r63_english_outlier_leverage_redteam_20261030/BOOTSTRAP_CONTROLS.json','w').write(json.dumps({'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'status':'PARTIAL','draws':2000,'deterministic':True,'undefined':int(np.isnan(q).sum()),'all_undefined':2000,'limitations':'No independent bootstrap rebuild, exact historical index agreement, or full-size timing yet.'},indent=2)+'\n')
print('PASS partial bootstrap')
