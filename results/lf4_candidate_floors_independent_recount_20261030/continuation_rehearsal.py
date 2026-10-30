"""Full serialized fixture exercises corrected production routes before continuation freeze."""
import copy,json,pathlib,tempfile
import continuation_consumer as C
import continuation_report as R
import continuation_pipeline as P
import rehearse454 as prior

def fails(f):
 try:f()
 except (AssertionError,ValueError,KeyError,IndexError):return
 raise AssertionError('failure went undetected')
def edge(i,j,n,S):
 a,b=S[i][:n],S[j][:n];pairs=set(zip(a,b));assert len({x for x,y in pairs})==len({y for x,y in pairs})==len(pairs)
 return dict(i=i,j=j,start=0,end=n,other_start=0,other_end=n,offset=0,length=n,arrows=[list(x) for x in sorted(pairs)])
def q_fixture(trial,a,control):
 p=[[i%25 for i in range(40)] for _ in range(9)];p[3][30]=7;S=copy.deepcopy(p);n=83;acts=[list(range(n)) for _ in range(25)];key={'deck':list(range(n)),'read':list(range(25)),'S':list(range(n)),'actions':acts,'tapes':[[] for _ in range(25)],'id':'K0'}
 length=24 if trial==7 else 25;H=[edge(0,1,length,S),edge(1,2,length,S),edge(0,2,length,S)]
 q={'id':a+('_NULL' if control else ''),'trial':trial,'language':'en' if trial%2==0 else 'fi','control':control,'S':S,'H':H}
 if not control:q.update(pt=p,key=key)
 return q

def run():
 assert prior.run()['status']=='PASS'
 S=[list(range(25)) for _ in range(9)];H=[edge(i,j,25,S) for i,j in [(0,1),(1,2),(0,2),(3,4),(4,5),(3,5)]];mm=C.second_maps(S,H);mm[-1]={i:(i+1)%25 for i in range(25)};z=C.structure(S,H,override=mm);assert z['triangle_agreements']==25 and z['triangle_failures']>0 and not z['hits']['triangle_agreements']
 rows=[q_fixture(t,a,c) for t in range(8) for a in C.ARMS for c in (False,True)];trials=list(range(8));draws=[trials,list(reversed(trials)),[0,0,1,1,2,2,3,3]]
 with tempfile.TemporaryDirectory(dir=C.ROOT/'generated') as tmp:
  d=pathlib.Path(tmp);r=d/'rebuild';r.mkdir();C.dump(d/'selected.json',rows);out=[C.measure(q) for q in json.loads((d/'selected.json').read_text())];C.dump(d/'metrics_256.json',out);P.write_report(d,out,trials,draws)
  ag=json.loads((d/'aggregate.json').read_text());assert ag['TC5']['all']['six']['triangle_agreements']==7
  tc7=[dict(x,id='TC7') for x in out if x['id']=='TC5'];baseline=R.candidate(out,tc7);b=copy.deepcopy(out);next(x for x in b if x['id']=='TC5')['E8']=None;assert not R.candidate(b,tc7)['gates']['TC5']['E8'];missing_dir=d/'missing';missing_dir.mkdir();P.write_report(missing_dir,b,trials,draws);assert json.loads((missing_dir/'aggregate.json').read_text())['TC5']['all']['E8_missing']==1
  other={(x['id'],x['trial']):copy.deepcopy(x) for x in out};assert not R.compare_with(out,other);other[out[0]['id'],out[0]['trial']]['S2']+=1;assert R.compare_with(out,other)
  for bad in (out[:-1],out+[out[0]]):fails(lambda:R.check(bad,trials))
  bad=copy.deepcopy(out);bad[0]['control']=True;fails(lambda:R.check(bad,trials))
  bad=copy.deepcopy(rows[0]);bad['H'][0]['arrows'][0][1]=82;fails(lambda:C.measure(bad))
  bad=copy.deepcopy(rows[0]);bad['S'][0][0]=82;fails(lambda:C.measure(bad))
  for name in ('selected.json','metrics_256.json','aggregate.json','paired_bootstrap.json','numerical.md'):
   before=C.digest(d/name);x=(d/name).read_bytes();(r/name).write_bytes(x+b' ');assert C.digest(r/name)!=before
  C.dump(r/'selected.json',rows);o2=[C.measure(q) for q in json.loads((r/'selected.json').read_text())];C.dump(r/'metrics_256.json',o2);P.write_report(r,o2,trials,draws)
  for name in ('selected.json','metrics_256.json','aggregate.json','paired_bootstrap.json','numerical.md'):assert C.digest(d/name)==C.digest(r/name)
  # Correct comparator and candidate calculations also survive a clean rebuild.
  assert R.compare_with(out,{(x['id'],x['trial']):x for x in o2})==[];assert baseline==R.candidate(o2,[dict(x,id='TC7') for x in o2 if x['id']=='TC5'])
 return {'status':'PASS','groups':8,'records':64,'tests':['prior 24/25, 68/69, offset, tape, guard, noncommutation, caps and selector checks','two independent H reducers','simultaneous supported and conflicting triangles veto','full physical/count/schema/graph to actual report; seven of eight triangle hits','missing E8 veto','score comparator and score fault','sealed ciphertext/H/score/report mutation faults','whole-group resample and numerical report','clean serialized production route and comparator rebuild'],'limits':'synthetic fixture exercises production functions; post-exposure continuation is not blind'}
if __name__=='__main__':print(json.dumps(run(),indent=2))
