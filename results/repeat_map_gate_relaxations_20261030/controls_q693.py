import json
from paired_q693 import check
from analysis693 import ARMS
rows=[]
for t,(x,y) in enumerate(((0,0),(0,1),(1,0),(1,1))):
 for a in ARMS:
  rows.append({'trial':t,'id':a,'language':'en','book':1400,'q':bool(x if a=='K0' else y),'eligible':True,'fail':0,'reasons':[],'source_hash':str(t)})
z=check(rows)
for a in ARMS[1:]:
 x=z['all'][a];assert x['counts']=={'00':1,'01':1,'10':1,'11':1} and x['n']==4 and x['difference']==0
assert all(z['fi'][a]['difference'] is None and z['fi'][a]['difference_interval']['defined']==0 for a in ARMS[1:])
print(json.dumps({'status':'PASS','expected_counts':[1,1,1,1],'empty_scope':'undefined','bootstrap':'independent vector and RNG reconstruction'}))
