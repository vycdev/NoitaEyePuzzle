#!/Users/vycdev/eyeloop/venv/bin/python
import collections,copy,json,pathlib
from precheck678 import codec
D=pathlib.Path(__file__).resolve().parent
ps=[json.loads(x) for x in (D/'generated/control/packets.jsonl').open()]
chars=0; prefixes=0; actions=0; guards=0; selected=0; odd=collections.Counter()
for p in ps:
 k=p['key']
 for a,b in zip(p['pt'],p['S']):
  out,g,s=codec(k,a); back,_,_=codec(k,b,True); assert out==b and back==a
  chars+=len(a);guards+=g;selected+=s
 if k['kind']=='RAIL':
  n=k['dose'];odd[n]+=1
  for tape,order,action in zip(k['tapes'],k['pair_orders'],k['actions']):
   assert tape==order[:n] and len({v for pair in tape for v in pair})==2*n
   rail=set(k['rail']); assert sum(a in rail for a,b in tape)==(40*n+41)//82
   assert all((a in rail)==(b in rail) for a,b in tape)
   perm=list(range(83))
   for a,b in tape: perm[a],perm[b]=perm[b],perm[a]
   assert [k['S'][i] for i in perm]==action
   actions+=1
for trial in {p['trial'] for p in ps}:
 a=[p for p in ps if p['trial']==trial and p['id']!='K0']
 for x,y in zip(a,a[1:]):
  for u,v in zip(x['key']['tapes'],y['key']['tapes']): assert u==v[:len(u)];prefixes+=1
# Actual codec must detect an altered action and a shifted queue timing.
p=next(x for x in ps if x['id']=='R_5_3');k=copy.deepcopy(p['key']); k['actions'][0]=k['S'][:]
assert any(codec(k,x)[0]!=y for x,y in zip(p['pt'],p['S']))
q=copy.deepcopy(p['key']); q['d']=2
assert any(codec(q,x)[0]!=y for x,y in zip(p['pt'],p['S']))
receipt={'status':'PARTIAL','packets':len(ps),'characters':chars,'action_checks':actions,'adjacent_prefix_checks':prefixes,'rail_arms_per_strength':odd,'guard_events':guards,'selected_guard_events':selected,'altered_action_detected':True,'wrong_delay_detected':True,'not_exercised':['all required queue flush and explicit guard witnesses','actual graph/discovery sensitivity','production consumer faults and serialized bootstrap','runner stop and discrepancy branches']}
(D/'CONTROLS_PARTIAL.json').write_text(json.dumps(receipt,indent=2)+'\n'); print(json.dumps(receipt,indent=2))
