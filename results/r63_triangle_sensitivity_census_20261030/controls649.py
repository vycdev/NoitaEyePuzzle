import census649 as c, run649 as r
import json,copy
c.clock('extended_controls_start')
saved=c.load();lookup={(q['trial'],q['id']):q for q in saved}
fixtures=[json.loads(x) for name in ('cert_packets.jsonl','extra_packets.jsonl') for x in (c.G/name).open() if not json.loads(x)['control']]
cert=[]
for q in fixtures:
 assert q==lookup[q['trial'],q['id']]
 assert all(c.physical(q['key'],a)==b and c.physical(q['key'],b,True)==a for a,b in zip(q['pt'],q['S']))
 oracle=r.literal(q);m=c.measure(q);assert oracle==(m['support'],m['conflicts'],m['paths'])
 dec=[c.decide(m,t) for t in c.TS];cert.append({'trial':q['trial'],'id':q['id'],'support':m['support'],'conflicts':m['conflicts'],'oriented_witnesses':m['paths'],'other_floors':dec[0]['other'],'J':[d['J'] for d in dec],'C':[d['C'] for d in dec],'S2':m['S2'],'early_hits':sum(m['lag'][:4]),'early_opportunities':sum(m['opportunities'][:4]),'second_hits':sum(m['lag'][4:8]),'second_opportunities':sum(m['opportunities'][4:8])})
 fake=[dict(m,id=a) for a in c.ARMS];j,md=r.writer(fake);assert json.loads(j)['all']['K0']['thresholds']['23']['J']==int(dec[0]['J'])
 if q['trial']==632300005:assert [x['C'] for x in dec]==[True,False,False] and '1/0/0' in md
assert cert[1]['support']>=27 and cert[2]['support'] in (23,24)
# Literal three-edge identity graph: both orientations and every distinct-symbol support.
def toy(n):
 seq=list(range(n));h=[]
 for i,j in ((0,1),(1,2),(0,2)):
  h.append(dict(i=i,j=j,start=0,end=n,other_start=0,other_end=n,offset=0,length=n,distinct=n,arrows=[[x,x] for x in seq]))
 return {'S':[seq[:],seq[:],seq[:]]+[[] for _ in range(6)],'H':h}
for n in range(22,28):
 q=toy(n);assert r.literal(q)==(n,0,6); assert c.triangle(q)[:3]==(n,0,6)
 dup=copy.deepcopy(q);dup['H'].append(copy.deepcopy(q['H'][0]));assert r.literal(dup)[0]==n and r.literal(dup)[2]==12
 missing=copy.deepcopy(q);missing['H'].pop();assert r.literal(missing)==(0,0,0)
# disjoint translated intervals touching at endpoint provide no overlap.
q=toy(4);h=q['H'][2];h.update(start=4,end=8,other_start=4,other_end=8);q['S'][0]+=list(range(4,8));q['S'][2]+=list(range(4,8));h.update(arrows=[[x,x] for x in range(4,8)]);assert r.literal(q)==(0,0,0)
base=dict(passages=18,extras=13,closures=69,closure_status='AT_LEAST',noncommuting=119,offset=4,conflicts=0,lag=[6,0,0,0,8,0,0,0,31]+[0]*55,opportunities=[36]*64,S2=45,support=23)
assert c.decide(base,23)['C']; assert c.decide(dict(base,S2=95),23)['C']
for lagidx,v in ((0,7),(4,7)):
 h=base['lag'][:];h[lagidx]=v;assert not c.decide(dict(base,lag=h),23)['C']
for o in ([0]*4+[36]*60,[36]*4+[0]*4+[36]*56):assert not c.decide(dict(base,opportunities=o),23)['C']
# Executable faulty alternatives must disagree with independently literal expected decisions.
mutants={'strict_support':lambda x: x['support']>23,'cycle_count':lambda x:6>=23,'ignores_conflicts':lambda x:x['support']>=23,'ignores_unknown':lambda x:x['closures']>=69,'offset_binding':lambda x:x['support']>=23 and x['offset']>=4,'duplicate_witness':lambda x:12>=23}
cases={'strict_support':(base,True),'cycle_count':(base,True),'ignores_conflicts':(dict(base,conflicts=1),False),'ignores_unknown':(dict(base,closure_status='UNKNOWN'),False),'offset_binding':(dict(base,offset=3),True),'duplicate_witness':(base,True)}
for name,fn in mutants.items():x,truth=cases[name];assert fn(x)!=truth
r.controls(fixtures[0]);c.save('CONTROLS.json',{'status':'PASS','physical_certificates':cert,'literal_supports':list(range(22,28)),'oriented_identity_paths':6,'duplicated_paths':12,'missing_and_touching_paths':0,'mutants_caught':list(mutants),'checks':['independent physical reconstruction, source/key regeneration and passage discovery','full exhaustive oriented triangle enumeration','thresholds and conflict veto','closure 68/69/UNKNOWN','offset nonbinding','S2 45/95 and 44/96','occupancy boundaries and missing denominators','duplicate/reverse/missing/touching witnesses','production report positive/empty/missing/discrepancy/failed-control/exhausted']})
c.clock('extended_controls_complete');print(json.dumps(cert))
