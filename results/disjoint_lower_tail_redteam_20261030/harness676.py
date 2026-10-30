import json,copy,collections as C
from rebuild676 import *
from core652 import writers
from floors676 import calculate
from physical676 import verify
clock('consumer_controls_before')
design=json.loads((D/'DESIGN.json').read_text());fixtures=[]
for s,trial,arm in [('598',598100005,'LF4_TC6'),('582',582200000,'K0')]:
 q=next(q for q in load_packets(s) if q['trial']==trial and q['id']==arm);verify(q)
 row=next(r for r in json.loads((OLD/'generated'/('rows_'+s+'.json')).read_text()) if r['trial']==trial and r['id']==arm)
 assert index_graph(q['H'])==pair_graph(q['H'])==row['graphs'] and calculate(q['S'],q['H'])==row['floors'];fixtures.append(row)
low,high=fixtures;assert low['F']<=3 and not low['floors']['J5'] and high['F']>3 and high['floors']['J5']
rows=[]
for s,d in design.items():
 for t in d['trials']:
  for arm in d['arms']:
   r=copy.deepcopy(low if t%2 else high);r.update(study=s,id=arm,trial=t,language='en' if t%9<3 else 'fi',book={'id':d['books'][t%len(d['books'])]});rows.append(r)
assert len(rows)==2176
def unique(rs):return len({(r['study'],r['trial'],r['id']) for r in rs})==len(rs)
assert unique(rows) and not unique(rows+[rows[0]])
t,b=writers(rows,design,G/'consumer_physical',reps=2000)
for s,d in design.items():
 for arm in d['arms']:
  n=len(d['trials']);expected=sum(t%2==1 for t in d['trials']);z=t[s][arm]
  assert z['ALL']['denominator']==n and z['ALL']['F_le3']==expected and z['J5']['denominator']==n-expected and z['J5']['F_le3']==0
  assert sum(v['ALL']['denominator'] for v in z['language'].values())==n
  assert sum(v['ALL']['denominator'] for v in z['book'].values())==n
for x in b['studies'].values():
 for v in x.values():
  assert v['contrasts']['J5']['F_le3']['arm_minus_base']==0
# Known unequal conditional denominators: base has 2 successes in 3 joint rows,
# comparison has 1 success in 1 joint row; difference is 1/3, not 0 or -1/3.
base=[(1,1),(1,1),(1,0),(0,1)];other=[(1,1),(0,1),(0,0),(0,0)]
def rate(a):
 v=[y for j,y in a if j];return sum(v)/len(v) if v else None
assert abs((rate(other)-rate(base))-1/3)<1e-12 and rate([(0,1)]) is None
assert 'COMPLETE' in (G/'consumer_physical/TABLE.md').read_text()
save('CONSUMER_CONTROLS.json',{'status':'PASS','coherent_carriers':{'low':{'study':'598','trial':598100005,'arm':'LF4_TC6','F':low['F']},'high':{'study':'582','trial':582200000,'arm':'K0','F':high['F']}},'shape':len(rows),'all_study_arms':'checked','low_counts_and_joint_denominators':'independently counted','strata':'checked','joint_unequal_denominator_example':'1 - 2/3 = 1/3','duplicate_identity':'caught','zero_denominator':'undefined','bootstrap_draws':2000,'note':'Consumer is copied from 652; independent consumer still required.'});clock('consumer_controls_checkpoint')
