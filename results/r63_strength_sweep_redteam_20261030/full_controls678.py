import copy,json,pathlib,time
from precheck678 import codec
from instrument678 import measure,decisions,graph,lag_arrays
from discovery678 import discover
from runner678 import validate_groups,process,write_status
D=pathlib.Path(__file__).resolve().parent; G=D/'generated'; started=time.monotonic()
p=[json.loads(x) for x in (G/'control/packets.jsonl').open()];r=[json.loads(x) for x in (G/'control/rows651.jsonl').open()]
validate_groups(p)
def reject(fn):
 try:fn()
 except (ValueError,TimeoutError):return
 raise AssertionError('mutation accepted')
q=copy.deepcopy(p);q[1]['key']['tapes'][0][0]=q[1]['key']['pair_orders'][0][1];reject(lambda:validate_groups(q))
q=copy.deepcopy(p);q[1]['key']['d']=2;reject(lambda:validate_groups(q))
q=copy.deepcopy(p);q[0],q[1]=q[1],q[0];reject(lambda:validate_groups(q))
q=copy.deepcopy(r);q[0]['lag_counts'][3]+=1
_,a=process(p,q,time.time()+1000);assert any(x['field']=='lag_counts' for x in a['differences'])
q=copy.deepcopy(r);q[0]['opportunities'][4]+=1
_,a=process(p,q,time.time()+1000);assert any(x['field']=='opportunities' for x in a['differences'])
reject(lambda:process(p,r,time.time()-1))
for status in ('FAILED_CONTROL','UNPOWERED_RUNTIME','DISCREPANCY'):
 out=G/'control/status'/status;obj=write_status(out,status);assert obj['summary'] is None and status in (out/'table.md').read_text()
# Literal guard and delay queue: a fixed deck with identity shuffle and one swapping action.
identity=list(range(83));swap=identity.copy();swap[2],swap[4]=swap[4],swap[2]
k={'deck':identity,'read':[0,2],'kind':'K0','d':3,'guard':True,'spare':1,'S':identity,'actions':[swap,identity]}
assert codec(k,[0,0])[0]==[0,1] and codec(k,[0,0])[1:]==(1,1)
assert codec(k,[0])[0]==[0] and codec(k,[0])[0]==[0]
k['guard']=False
assert codec(k,[0,1,1,1,1])[0]==[0,2,2,2,4]
# Authenticated 632 originals and independent nine-body rediscovery/sensitivity.
packets=[json.loads(x) for x in (G/'physical632/packets.jsonl').open()]; originals=[x for x in packets if not x['control']];chars=0
for x in originals:
 for pt,S in zip(x['pt'],x['S']):
  assert codec(x['key'],pt)[0]==S and codec(x['key'],S,True)[0]==pt;chars+=len(pt)
x=next(x for x in originals if x['id']=='K0' and x['trial']==632000000);ref=json.loads((D.parents[1]/'results/r63_fine_strength_sweep_20261030/SENSITIVITY_EXPECTED.json').read_text());z=measure(x)
assert all(z[k]==v for k,v in ref.items());assert discover(x['S'])==x['H']
fixtures=json.loads((G/'discovery_fixtures.json').read_text())
for f in fixtures:
 h=discover(f['S']);assert h==f['H'];z=graph(f['S'],h);assert z['triangle_agreements']==f['n'] and not z['triangle_failures']
# Corrupt a complete triangle map with a bijective swap to preserve composability.
f=fixtures[1];h=copy.deepcopy(f['H']);h[0]['arrows'][0][1],h[0]['arrows'][1][1]=h[0]['arrows'][1][1],h[0]['arrows'][0][1]
z=graph(f['S'],h);assert z['triangle_failures']>0
assert graph(f['S'],f['H'],0)['closure_status']=='UNKNOWN'
# Integer boundary, including exact equality and a one-unit violation.
s={'passages':18,'extras':13,'closures':69,'noncommuting':119,'triangle_agreements':25,'triangle_failures':0,'closure_status':'AT_LEAST'}
h=[0]*64;o=[36]*64;h[0]=6;h[4]=8;h[8]=40
assert decisions(s,h,o,0)[2];h[0]=7;assert not decisions(s,h,o,0)[2];h[0]=6;h[4]=7;assert not decisions(s,h,o,0)[2]
receipt={'status':'PASS','seconds':time.monotonic()-started,'physical632_packets':len(originals),'characters':chars,'nine_body_discovery':1,'support_discovery_fixtures':2,'faults':['pair prefix','commit delay','arm order','lag hit','opportunity','runtime stop','failed control','discrepancy','guard substitution','queue flush','reset','C5 boundary','graph conflict','UNKNOWN']}
(D/'FULL_CONTROLS.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt,indent=2))
