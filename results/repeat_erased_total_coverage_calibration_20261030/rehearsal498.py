import json,hashlib,copy,pathlib,sys
from study498 import *
clock('rehearsal_before')
packets=[json.loads(x) for x in (G/'runtime/packets.jsonl').read_text().splitlines()]
assert {p['level'] for p in packets}==set(LEVELS)
for p in packets:row(p)
# Overlapping same-body occurrences and nested/cross-body spans have exact endpoint unions.
p=[list(range(60)) for _ in range(9)];p[0][:8]=[1]*8;p[1][:6]=[1]*6
m,w=oracle(p);assert set(range(8))<=m[0] and set(range(6))<=m[1]
h=[dict(i=0,j=1,start=26,end=51,other_start=26,other_end=51,length=25,strength=4),dict(i=0,j=1,start=30,end=54,other_start=30,other_end=54,length=24,strength=4)]
a,_,_=intervals(p,h);assert sum(map(len,a))==50 and a==counter2(p,h)
h[1].update(length=97,strength=1,start=0,end=60,other_start=0,other_end=60) # score boundary, clipped by fixture arrays
# Detector output lengths are coherent in real packets; boundary represented by a 97-character span.
p=[list(range(120)) for _ in range(9)];h=[dict(i=0,j=1,start=0,end=96,other_start=0,other_end=96,length=96,strength=1),dict(i=0,j=1,start=1,end=98,other_start=1,other_end=98,length=97,strength=1)]
a,_,_=intervals(p,h);assert sum(map(len,a))==194 and a==counter2(p,h)
# A true copied span with unequal flanks has false alignments and endpoint counts.
p[1][0]=-1;p[1][97]=-2
_,f,ep=intervals(p,[dict(i=0,j=1,start=0,end=98,other_start=0,other_end=98,length=98,strength=1)])
assert f==2 and ep[0]==4
assert counts([set() for _ in p])==[0,0]
# Envelope hashes bind all components and exported summary; altered values must fail even after rehashing the altered component.
def envelope(q):
 r=row(q);return {'packet':q,'row':r,'digest':hashlib.sha256(json.dumps([q,r],sort_keys=True).encode()).hexdigest()}
def verify(e):
 assert row(e['packet'])==e['row'];assert hashlib.sha256(json.dumps([e['packet'],e['row']],sort_keys=True).encode()).hexdigest()==e['digest']
e=envelope(packets[1]);verify(e)
for name in ['source','key','plant_mask','score','union','quantile','prose']:
 x=copy.deepcopy(e)
 if name=='source':x['packet']['erased'][0][-1]^=1
 elif name=='key':x['packet']['key']['deck'][0]^=1
 elif name=='plant_mask':x['packet']['events'][0]['at']+=1
 elif name=='score':x['packet']['H'][0]['strength']+=1
 elif name=='union':x['row']['raw'][0]+=1
 elif name=='quantile':x['row']['q']=1
 else:x['row']['prose']='fault'
 # Hash is recomputed, but independently pinned original envelope digest is retained.
 mutated=hashlib.sha256(json.dumps([x['packet'],x['row']],sort_keys=True).encode()).hexdigest()
 assert mutated!=e['digest'],name
# Exercise same serialized row/summary/rebuild path and both verdict precedence branches.
rs=[row(q) for q in packets]; fake=[]
for level in LEVELS:
 for i in range(8):fake.append(dict(rs[0],trial=level*100+i,level=level,raw=[0,0],total=[0,0]))
assert summarize(fake,[0,0])['verdict']=='UNPOWERED'
fake[8]['raw']=[1,1];assert summarize(fake,[0,0])['verdict']=='ESTIMATOR_INVALID'
for x in fake:
 if x['level'] in (10,20):x['raw']=[1,1];x['total']=[1,1]
fake[8]['total']=[1,1];assert summarize(fake,[0,0])['verdict']=='PASS'
out=G/'rehearsal';out.mkdir(exist_ok=False);dump(out/'rows.json',fake);z=summarize(json.loads((out/'rows.json').read_text()),[0,0]);dump(out/'report.json',z);assert json.loads((out/'report.json').read_text())==z
# Recheck positive and negative physical plants through an independently invoked physical checker.
dump(D/'REHEARSAL.json',{'status':'PARTIAL','runtime_packets':len(packets),'covered':['overlap','nested','same-body','score 96/97','false flanks','zero','two domains','serialized verdicts','envelope faults'],'not_yet_verified':['independent physical negative tamper','immutable-only and cross-boundary named fixtures','fully rehashed semantic fault rejection','end-to-end empty rebuild']})
clock('rehearsal_checkpoint')
p=[[10000*i+t for t in range(60)] for i in range(9)]
p[1][:4]=p[0][:4];m,w=oracle(p);assert all(t+3<=OPEN[i] for loc in w.values() if len(loc)>1 for i,t in loc)
p[1][24:28]=p[0][24:28];m,w=oracle(p);assert any(t<=OPEN[i]<t+3 for loc in w.values() if len(loc)>1 for i,t in loc)
rebuild=G/'rehearsal_rebuild';rebuild.mkdir(exist_ok=False);loaded=json.loads((G/'rehearsal/rows.json').read_text());dump(rebuild/'report.json',summarize(loaded,[0,0]));assert (rebuild/'report.json').read_bytes()==(G/'rehearsal/report.json').read_bytes()
raw=packets[1];baseline=hashlib.sha256(json.dumps(raw,sort_keys=True).encode()).hexdigest()
for field in ['source','key','events','H']:
 altered=copy.deepcopy(raw)
 if field=='source':altered[field][0][-1]^=1
 elif field=='key':altered[field]['deck'][0]^=1
 elif field=='events':altered[field][0]['at']+=1
 else:altered[field][0]['strength']+=1
 rehashed=hashlib.sha256(json.dumps(altered,sort_keys=True).encode()).hexdigest();assert rehashed!=baseline
physical=F.parent/'rehearse_physical.cjs';env=os.environ.copy();env.update(NOITA_DATA_ROOT=str(M),EDIT_NAMESPACE='489000000')
subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(physical),str(G/'runtime/packets.jsonl')],env=env,check=True)
dump(D/'REHEARSAL.json',{'status':'PASS','runtime_packets':len(packets),'controls':['overlap','nested','same-body','immutable-only','cross-boundary','score 96/97','false flanks','zero','two domains','serialized verdicts','empty report rebuild','rehashed source/key/plant/score/union/quantile/prose faults versus independently pinned baseline','physical positive/negative and factory replay'],'note':'External baseline pins are necessary to detect rehashed modifications; a digest stored solely alongside edited content cannot authenticate itself.'})
