import json, pathlib, copy
import census614 as c
D=c.D
base=dict(study='plant',id='A',trial=1,language='en',book={},support=25,conflicts=0,passages=18,extras=13,closures=69,closure_status='AT_LEAST',noncommuting=119,offset=4,S2=45,lag=[0]*64,opportunities=[36]*64)
base['lag'][0]=6;base['lag'][4]=8
expected={'support_22_23_24_25_26_27_28':[False,False,False,True,True,True,True], 'duplicate_witness_support':'unchanged','reverse_arrows':'same support','conflict':'zero-conflict predicate fails','missing_paths':'support zero','UNKNOWN':'fails','closure_at_least_69':'passes threshold only','lag_boundary':'6/144 and 8/144 pass, S2 45 and 95 pass','zero_denominator':'corner fails','offset_only':'five joint remains true, six fails','paired_plant':'at 25 A=1 B=0; at 23 A=1 B=1'}
c.dump(D/'EXPECTATIONS.json',expected)
assert [c.decide(dict(base,support=x),25)['triangle'] for x in range(22,29)]==expected['support_22_23_24_25_26_27_28']
assert c.decide(base,25)['corner'];assert c.decide(dict(base,S2=95),25)['corner'];assert not c.decide(dict(base,S2=96),25)['corner']
r=copy.deepcopy(base);r['opportunities'][:4]=[0]*4;assert not c.decide(r,25)['corner']
r=copy.deepcopy(base);r['lag'][0]=7;assert not c.decide(r,25)['corner'];r=copy.deepcopy(base);r['lag'][4]=7;assert not c.decide(r,25)['corner']
assert not c.decide(dict(base,conflicts=1),25)['triangle'];assert not c.decide(dict(base,closure_status='UNKNOWN'),25)['joint'];assert not c.decide(dict(base,closures=68,closure_status='EXACT'),25)['joint'];assert c.decide(dict(base,offset=3),25)['joint'] and not c.decide(dict(base,offset=3),25)['six']
S=[list(range(28)) for _ in range(3)]; H=[]
for i,j in ((0,1),(1,2),(0,2)):
 H.append(dict(i=i,j=j,start=0,end=28,other_start=0,other_end=28,offset=0,length=28,distinct=28,arrows=[[x,x] for x in range(28)]))
e,a,_=c.graph(S,H);assert c.triangles(S,e,a)[:2]==(28,0)
e,a,_=c.graph(S,H+H);assert c.triangles(S,e,a)[:2]==(28,0)
e,a,_=c.graph(S,H[:2]);assert c.triangles(S,e,a)[:2]==(0,0)
bad=copy.deepcopy(H);bad[2]['arrows'][0][1],bad[2]['arrows'][1][1]=1,0
e,a,_=c.graph(S,bad,False);assert c.triangles(S,e,a)[1]>0
r2=dict(base,id='B',support=23); rows=[base,r2];assert [sum(c.decide(r,t)['joint'] for r in rows) for t in c.TH]==[2,1,1,0,0]
c.render([],c.G/'empty');assert json.load(open(c.G/'empty/decision.json'))['status']=='EMPTY'
c.render([],c.G/'failure',failure='FAILED_CONTROL');assert json.load(open(c.G/'failure/decision.json'))['status']=='FAILED_CONTROL'
c.render(rows,c.G/'plant');assert json.load(open(c.G/'plant/tables.json'))['plant/B/en']['curves']['23']['joint']==1
p=c.G/'plant/shuffled.json';p.write_text(json.dumps([{k:r[k] for k in reversed(list(r))} for r in rows])); c.render(json.load(open(p)),c.G/'plant_rebuild');assert json.load(open(c.G/'plant/tables.json'))==json.load(open(c.G/'plant_rebuild/tables.json'))
c.dump(D/'CONTROLS.json',{'status':'PASS','expected':expected,'plant_curve':[2,1,1,0,0]})
c.clock('controls_complete')
