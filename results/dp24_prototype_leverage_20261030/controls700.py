"""Pre-consumer checks for the standalone numerical core."""
import json,itertools,math,datetime
from pathlib import Path
from instrument700 import lag,decide,paired
O=Path('results/dp24_prototype_leverage_20261030'); checks={}
# Nine bodies: all share a single opening and diverge; two pairs regain equality at lag 1.
S=[[0,i+1, 80 if i<3 else i, 40+i, 60+i] for i in range(9)]
l=lag(S);assert l['opportunities'][:4]==[36,36,36,0] and l['hits'][:4]==[3,0,0,0] and sum(l['hits'])==3; checks['hand_nine_bodies']={'opportunities':l['opportunities'][:4],'hits':l['hits'][:4]}
v=dict(passages=18,extras=13,closures=69,closure_status='AT_LEAST',noncommuting=119,triangle_agreements=25,triangle_failures=0,max_offsets=0)
z={'bins':[6,8,20,20,0],'denominators':[144]*5,'S2':45}; assert decide(v,z)=={'J5':True,'C5':True}
for k in ['passages','extras','closures','noncommuting','triangle_agreements']:
 q=v.copy();q[k]-=1;assert not decide(q,z)['J5']
for k,x in [('closure_status','UNKNOWN'),('triangle_failures',1)]:
 q=v.copy();q[k]=x;assert not decide(q,z)['J5']
for key,val in [('S2',44),('S2',96)]:
 q=z.copy();q[key]=val;assert not decide(v,q)['C5']
for index,val in [(0,7),(1,7)]:
 q={**z,'bins':z['bins'].copy()};q['bins'][index]=val;assert not decide(v,q)['C5']
for index in (0,1):
 q={**z,'denominators':z['denominators'].copy()};q['denominators'][index]=0;assert not decide(v,q)['C5']
assert decide(v,{**z,'S2':95})['C5'];checks['floor_boundary_and_guards']='PASS'
assert paired([(0,0)]*1024)=={'n':1024,'missing':0,'counts':[1024,0,0,0],'difference':0.,'p':1.}
assert paired([(1,0)]*3+[(0,1)])['counts']==[0,1,3,0]
assert paired([(1,0)]*3+[(0,1)])['p']==5/16
assert paired([])['difference'] is None and paired([(1,None)])['missing']==1
checks['paired_hand_exact']='PASS'
# Complete serialized four-role allocations with explicitly known discordants.
rows=[]
for i in range(1024):
 lang=['en','fi'][i%2]; replica=(i//2)%4
 # Four gains in each stratum, one loss; all deletions retain positive difference.
 local=i//8;dp=int(local<4); k=int(local==4)
 rows.append({'block':i,'language':lang,'replica':replica,'book':i%9,'DICE24':dp,'DP24':dp,'DP24_NULL':0,'K0':k})
a=paired((r['DP24'],r['K0']) for r in rows);assert a['counts']==[984,8,32,0]
for lang,rep in itertools.product(('en','fi'),range(4)):
 b=paired((r['DP24'],r['K0']) for r in rows if (r['language'],r['replica'])!=(lang,rep));assert b['difference']>0
checks['balanced_four_role']={'counts':a['counts'],'all_eight_deletions_positive':True}
# Concentrated gain: 8 gains at en/0, 4 losses distributed elsewhere.
c=[dict(r,DP24=int(r['block'] in (0,8,16,24,32,40,48,56)),K0=int(r['block'] in (1,3,5,7))) for r in rows]
x=paired((r['DP24'],r['K0']) for r in c);y=paired((r['DP24'],r['K0']) for r in c if (r['language'],r['replica'])!=('en',0));assert x['counts']==[1012,4,8,0] and y['difference']<0
checks['concentrated']={'gain_blocks':[0,8,16,24,32,40,48,56],'loss_blocks':[1,3,5,7],'counts':x['counts'],'deletion_counts':y['counts']}
(O/'generated'/'control_allocation.json').write_text(json.dumps({'balanced':rows,'concentrated':c},separators=(',',':'))+'\n')
(O/'BASIC_CONTROLS.json').write_text(json.dumps({'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'checks':checks,'status':'PARTIAL'},indent=2)+'\n')
print(json.dumps(checks))
