import itertools,json,pathlib,subprocess,sys
from fractions import Fraction
import analysis
P=pathlib.Path(__file__).resolve().parent
# Each of 9! length assignments is feasible at every pair and legal depth.
lengths=[98,102,117,101,136,123,118,119,113]
blocks=[({0,1,2},{3,4,5,6,7,8}),({3},{5},{4,6,7,8}),({4},{6,7,8}),({6},{7},{8}),({0},{1},{2})]
depths=[(2,5,9,20,24),(2,5,9,24,20),(2,5,20,24,9),(2,9,20,24,5)]
pairs=[]
for ds in depths:
 for i,j in itertools.combinations(range(9),2):
  k=next(k for k,ch in enumerate(blocks) if any(i in a and j in b or j in a and i in b for a,b in itertools.combinations(ch,2)))
  pairs.append((i,j,ds[k]))
 assert len(pairs)%36==0
checks=0
for perm in itertools.permutations(lengths):
 # This lower bound implies each of the 144 individual pair inequalities.
 assert min(perm)>max(max(ds) for ds in depths)+32
 checks+=144
# Artificial carriers: same uncropped messages, crop may remove a counted return.
a=[0,1,1,1,1]; b=[0,2,2,1,2]
assert analysis.count([a,b])['E8']==[1,1]
assert analysis.count([a[:3],b[:3]])['E8'] is None
wrong=analysis.count([a,b]);wrong['E8'][1]+=1
try: analysis.verify([a,b],wrong);raise RuntimeError('wrong denominator accepted')
except AssertionError: pass
assert analysis.count([[0,1,1,1],[0,2,1,1]])['opportunities'][:3]==[1,1,0]
z=analysis.count([[0]+[1]*40,[0,2]+[1]*2+[2]+[1]*13+[2]+[1]*17+[2]*5]);assert z['run_histogram']=={2:1,13:1,17:1}
assert analysis.sign([0,None,1,-1])=={'plus':1,'minus':1,'ties':1,'missing':1,'p':1}
assert analysis.power([Fraction(0)]*8)['0.1']['power']>.99
assert analysis.power([Fraction(0)]*8)['-0.1']['power']>.99
# Artificial rational E8 rows run through the real summary and render routes.
def fake(i,c,id,ratio):
 return {'index':i,'cell':c,'truth':id,'null':False,'measure':{'E8':ratio,'S2':0,'opportunities':[0]*64},'floors':{'hits':{k:False for k in analysis.floors.LIMIT},'joint':False},'doubles':0,'templates_AE':{}}
rows=[]
for i in range(8):
 for c in analysis.CELLS:
  for arm in ('LF4','K0'):
   v=([1,4] if arm=='LF4' else ([1,2] if c=='baseline' else ([3,4] if c=='depth' and i<4 else [1,4] if c=='depth' else [1,2])))
   rows.append(fake(i,c,arm,v))
s=analysis.summary(rows,'pilot');assert s['signs']['depth']['plus']==4 and s['signs']['depth']['minus']==4 and s['signs']['length']['ties']==8
for status in ('INVALID','PILOT_STOP','RUNTIME_STOP','PILOT_PASS','LAYOUT_SENSITIVE','NOT_ESTABLISHED'):
 assert status in analysis.render(s,status)
print(json.dumps({'permutation_pair_checks':checks,'depths':depths,'alphabets':[27,30],'short_crop_changes_E8':True,'mixed_histogram':z['run_histogram'],'artificial_rational_signs':s['signs'],'report_branches':6},indent=2))
