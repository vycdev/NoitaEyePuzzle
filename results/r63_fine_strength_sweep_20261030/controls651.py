import json, pathlib, hashlib, sys, datetime
D=pathlib.Path(__file__).resolve().parent; G=D/'generated'; O=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle/results/action_strength_dose_v2_20261030');sys.path.insert(0,str(G/'closure/reused611'))
from second599 import verify
from reducers651 import measure, structure
manifest=json.loads((D.parents[1]/'results/action_strength_dose_v2_20261030/GENERATED_MANIFEST.json').read_text())['files']
def authenticated(name):
 p=O/'generated/physical'/name;b=p.read_bytes();q=next(x for x in manifest if x['path'].endswith('/physical/'+name));assert len(b)==q['bytes'] and hashlib.sha256(b).hexdigest()==q['sha256'];return [json.loads(x) for x in b.splitlines()]
packets=authenticated('packets.jsonl'); scores=authenticated('scores.jsonl'); originals=[p for p in packets if not p['control']];assert len(originals)==68
chars=sum(verify(p) for p in originals)
p=next(x for x in originals if x['id']=='K0' and x['trial']==632000000); reference=next(x for x in scores if x['id']==p['id'] and x['trial']==p['trial'])
keys=['passages','extras','closures','closure_status','noncommuting','triangle_agreements','triangle_failures','hits','joint','S2','E8','doubles','lag_counts','opportunities']
expect={k:reference[k] for k in keys};(D/'SENSITIVITY_EXPECTED.json').write_text(json.dumps(expect,indent=2,sort_keys=True)+'\n')
actual=measure(p);assert all(actual[k]==expect[k] for k in keys),(actual,expect)
def edge(i,j,n,wrong=False):
 return dict(i=i,j=j,start=0,end=n,other_start=0,other_end=n,offset=0,length=n,arrows=[[a,1-a if wrong and a in (0,1) else a] for a in range(n)])
S=[list(range(30)) for _ in range(9)]
for n in (24,25):
 h=[edge(i,j,n) for i,j in ((0,1),(1,2),(0,2))];v=structure(S,h);assert v['triangle_agreements']==n and v['hits']['triangle_agreements']==(n==25)
h=[edge(0,1,25),edge(1,2,25),edge(0,2,25,True)];v=structure(S,h);assert v['triangle_failures']>0 and not v['hits']['triangle_agreements']
v=structure(S,[edge(i,j,25) for i,j in ((0,1),(1,2),(0,2))],cap=0);assert v['closure_status']=='UNKNOWN' and not v['hits']['closures']
(D/'PARTIAL_CONTROLS.json').write_text(json.dumps(dict(status='PARTIAL',physical_originals=len(originals),physical_characters=chars,sensitivity='matches authenticated saved 632 raw counters',triangle='24/25/conflict graph injected; canonical discovery not exercised by these abstract fixtures',closure_unknown='cap=0',utc=datetime.datetime.now(datetime.timezone.utc).isoformat()),indent=2)+'\n')
print('partial controls',len(originals),chars)
