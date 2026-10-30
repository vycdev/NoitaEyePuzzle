from calibrate424 import *
import copy
clock('additional controls start')
# Abstract inconsistent maps intentionally do not represent a legal detector output.
S=[list(range(30)) for _ in range(6)]; H=[]
for a,b in [(0,1),(0,2),(1,2),(3,4),(3,5),(4,5)]:
 f=list(range(30))
 if (a,b)==(3,5):f[0],f[1]=f[1],f[0]
 H.append(dict(i=a,j=b,start=0,end=30,other_start=0,other_end=30,offset=0,length=30,arrows=[[i,x] for i,x in enumerate(f)]))
z=C.structure_count(S,H);assert z['triangle_agreements']==30 and z['triangle_failures']>0 and not z['hits']['triangle_agreements']
# End-to-end serializer, aggregate, CP intervals, planning and deterministic prose on carriers.
def carrier(k):
 s={**F,'triangle_failures':0,'closure_status':'EXACT'}
 return [dict(s,trial=424000000+i,language='en' if i%2==0 else 'fi',book={'id':str(i%9)},hits=hits(s) if i<k else {**hits(s),'extras':False},joint=i<k,E8=.4,S2=60) for i in range(64)]
d=G/'abstract_controls';d.mkdir(exist_ok=False)
for n in (50,64):
 rows=carrier(n);(d/f'{n}.jsonl').write_text(''.join(json.dumps(x,sort_keys=True)+'\n' for x in rows))
 rebuilt=[json.loads(l) for l in (d/f'{n}.jsonl').read_text().splitlines()];a=summary(rows);b=summary(rebuilt);assert a==b
 prose=lambda x:f"Joint {x['overall']['joint']['passes']}/{x['overall']['joint']['n']}; CP {x['overall']['joint']['cp95']}; planning {x['planning']['point_0_le1_ge2']}"
 assert prose(a)==prose(b);(d/f'{n}.txt').write_text(prose(a)+'\n')
assert summary(carrier(64))['overall']['joint']['passes']-summary(carrier(50))['overall']['joint']['passes']==14
write(O/'EXTRA_CONTROLS.json',{'status':'PASS','abstract_triangle_qualifying_and_conflicting':{'best':z['triangle_agreements'],'global_conflicts':z['triangle_failures'],'triangle_floor':z['hits']['triangle_agreements']},'serialized_cohorts':[50,64], 'timing':'performed after pilot; not a pre-pilot control'})
clock('additional controls complete')
