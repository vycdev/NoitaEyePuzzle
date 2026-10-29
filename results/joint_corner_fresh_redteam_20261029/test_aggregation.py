import copy,json,os,tempfile
from analyze import cell,features,dist
from validate import route,physical
from core import Engine
from pathlib import Path
with open('results/joint_corner_fresh_redteam_20261029/generated/saved24_analysis.json') as f:base=json.load(f)['rows'][0]
a=list(range(80)); b=[0,82]+[82]*78
z,_=features([a,b]);b[25]=a[25];w,_=features([a,b]);assert z['S2']==0 and w['S2']==1 and w['lag'][23]==1
x=copy.deepcopy(base);x.update(S2=z['S2'],E8=None,onset=False);y=copy.deepcopy(x);y.update(S2=w['S2'],E8=float(w['E8']))
assert cell([x])['S2']['median']==0 and cell([y])['S2']['median']==1
assert dist([None,None],66)['missing']==2 and dist([1,None],1)['missing']==1
# Actual export files for all routes, and real ciphertext corruption rejected.
root=Path('results/joint_corner_fresh_redteam_20261029/generated/route_checks');root.mkdir(exist_ok=True)
for label,checked,err in [('PASS',1,[]),('INCOMPLETE',0,[]),('DISCREPANCY',1,['corruption'])]:
 p=root/(label+'.json');p.write_text(json.dumps({'status':route(1,checked,err)}));assert json.loads(p.read_text())['status']==label
n=83;read=list(range(10));actions=[[(i-10)%83 for i in range(83)] for _ in read];k={'deck':list(range(n)),'read':read,'F':list(range(41)),'N':list(range(41,83)),'actions':actions}
e=Engine('TB3',k['deck'],read,actions,k['F'],k['N'],1);pt=[[0,1,2]];ct=[e.codec(pt[0])[0]]
p={'key':k,'pi':list(range(10)),'trial':1,'mechanism':'TB3','pt':pt,'S':ct,'events':[],'edits':[],'copy_before':0,'copy_tokens':0}
assert physical(p);p['S'][0][1]=83;assert not physical(p)
print('PASS actual aggregate late-return injection; missing strata accounting; three exports; physical corruption rejection')
