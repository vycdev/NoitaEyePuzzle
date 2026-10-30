"""Additional pre-pilot direct equality/span and real consumer controls."""
import collections,itertools,json
import census648 as C
from slow648 import discover
from gates648 import fixture,gates
# All short equality-pattern pairs, independently check function vs partition relation.
examined=0
for n in range(7):
 for a in itertools.product(range(3),repeat=n):
  for b in itertools.product(range(2),repeat=n):
   f={};g={};valid=True
   for x,y in zip(a,b):
    if (x in f and f[x]!=y) or (y in g and g[y]!=x):valid=False;break
    f[x]=y;g[y]=x
   partition=all((a[i]==a[j])==(b[i]==b[j]) for i in range(n) for j in range(n))
   assert valid==partition;examined+=1
# A hand-constructed full span, with 21 labels and four repeated positions.
a=list(range(21))+[0,1,2,3];b=[x+30 for x in a]
h=discover([a,b]);v=[x for x in h if x['offset']==0 and x['start']==0]
assert len(v)==1 and v[0]['length']==25 and v[0]['strength']==4 and v[0]['distinct']==21 and v[0]['literal_equalities']==0
assert gates(fixture(early_hits=3,early_opp=72,late_hits=4,late_opp=72))['R']
assert not gates(fixture(early_hits=4,early_opp=72,late_hits=4,late_opp=72))['R']
# Literal 512-block plants retain J/R marginals and differ in C intersection.
p=json.loads((C.G/'plant0.json').read_text());q=json.loads((C.G/'plant1.json').read_text());a=C.writer(p,C.G/'preflight_plant0')['summary'];b=C.writer(q,C.G/'preflight_plant1')['summary']
for arm in C.ARMS:
 x=a['strata']['all:'+arm];y=b['strata']['all:'+arm]
 assert [x['counts'][k] for k in ('J5','R')]==[y['counts'][k] for k in ('J5','R')]==[256,256]
 assert [x['counts']['C5'],y['counts']['C5']]==[128,0]
 assert x['J5_failure_overlap']=={'B':128,'A':0,'D':0} and y['J5_failure_overlap']=={'B':256,'A':0,'D':0}
 assert all(v==0 for v in x['J5_failure_pairs'].values()) and all(v==0 for v in y['J5_failure_pairs'].values())
 assert x['patterns']['overall']==y['patterns']['overall'] and len(x['patterns']['within_J5'])==8
 assert x['C5_given_J5']['denominator']==y['C5_given_J5']['denominator']==256
 assert x['C5_given_R']['denominator']==y['C5_given_R']['denominator']==256
# Actual corner/noncorner role exchange through the final consumer.
trials=json.loads((C.ROOT/'CONTROLS.json').read_text())['actual_corner_noncorner']['trials'];rows=[C.measure(p) for p in C.load_selected() if p['trial'] in trials]
forward=C.writer(rows,C.G/'physical_forward')['summary']['pairs']['all:R_6_3_NULL']['transitions_00_01_10_11']
for r in rows:
 if r['id']=='R_6_3':r['id']='R_6_3_NULL'
 elif r['id']=='R_6_3_NULL':r['id']='R_6_3'
reverse=C.writer(rows,C.G/'physical_reverse')['summary']['pairs']['all:R_6_3_NULL']['transitions_00_01_10_11']
for k in ('J5','R','C5'):assert forward[k]==[reverse[k][0],reverse[k][2],reverse[k][1],reverse[k][3]]
(C.ROOT/'PREFLIGHT.json').write_text(json.dumps({'short_equality_patterns':examined,'hand_full_span':'PASS','scaled_denominators':'PASS','512_block_plant':'PASS','physical_role_reversal_J_R_C':'PASS','trials':trials},indent=2)+'\n');print('PASS',examined)
