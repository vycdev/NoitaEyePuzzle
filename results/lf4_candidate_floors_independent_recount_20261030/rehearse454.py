import copy,json,pathlib,sys,tempfile
from recount import *
from report454 import aggregate,check,compare_with,candidate

def h(i,j,start,other,n,S):
 a,b=S[i][start:start+n],S[j][other:other+n];f=dict(zip(a,b));assert len(set(f.values()))==len(f)
 return dict(i=i,j=j,start=start,end=start+n,other_start=other,other_end=other+n,offset=other-start,length=n,arrows=[list(x) for x in sorted(f.items())])
def reject(fn):
 try:fn()
 except (AssertionError,ValueError,KeyError,IndexError):return
 raise AssertionError('fault escaped')
def artificial():
 # Identity actions with a working previous-face exclusion; ordered swaps cancel.
 n=6;read=[0,1];tapes=[[[0,1],[0,1]],[[2,3],[2,3]]];key=dict(deck=list(range(n)),read=read,S=list(range(n)),tapes=tapes,actions=[list(range(n)),list(range(n))],id='K0')
 pt=[[0,0,1,1,0,0,1,1]*5 for _ in range(9)];S=[]
 for p in pt:
  last=None;c=[]
  for a in p:
   deck=list(range(n))
   if last is not None and last in read:deck[last],deck[2]=deck[2],deck[last]
   last=deck[read[a]];c.append(last)
  S.append(c)
 return dict(id='K0',trial=1,language='en',control=False,S=S,H=[],pt=pt,key=key)
def run():
 q=artificial();assert physical(q)>0;assert measure(q)['doubles']==0
 bad=copy.deepcopy(q);bad['S'][0][1]=bad['S'][0][0];reject(lambda:measure(bad))
 bad=copy.deepcopy(q);bad['key']['tapes'][0].pop();reject(lambda:physical(bad))
 S=[list(range(80)) for _ in range(9)]
 for size in (24,25):
  H=[h(0,1,0,0,size,S),h(1,2,0,0,size,S),h(0,2,0,0,size,S)]
  z=structure(S,H);assert z['triangle_agreements']==size and z['hits']['triangle_agreements']==(size==25)
 for num,groups in [(68,[(0,12),(1,2),(2,2)]),(69,[(0,12),(1,3)])]:
  H=[]
  for offset,n in groups:
   H += [h(0,1,0,offset,60,S) for _ in range(n)]
  z=structure(S,H);assert z['closures']==num and z['hits']['closures']==(num==69) and z['closure_status']==('AT_LEAST' if num==69 else 'EXACT')
 # Distinct signed raw offsets are counted without absolute normalization.
 H=[h(0,1,10,10+d,30,S) for d in (-2,-1,1,2)];assert structure(S,H)['max_offsets']==4
 bad=copy.deepcopy(H);bad[0]['arrows'][0][1]=77;reject(lambda:structure(S,bad))
 # Each injected edge is bijective, but the global union is inconsistent.
 H=[h(0,1,0,0,25,S),h(1,2,0,0,25,S),h(0,2,0,0,25,S)]
 mm=maps(S,H); mm[2]={i:(i+1)%25 for i in range(25)}
 conflict=structure(S,H,override=mm);assert conflict['triangle_failures']>0 and not conflict['hits']['triangle_agreements']
 S2=[list(range(30)) for _ in range(9)];S2[1][:3]=[1,0,2];S2[2][:3]=[0,2,1]
 H2=[h(0,1,0,0,3,S2),h(0,2,0,0,3,S2)];assert structure(S2,H2)['noncommuting']>0
 # Serialize a complete eight-group fixture through selector/schema, measure and report.
 rows=[]
 for trial in range(8):
  for arm in ARMS:
   for ctrl in (False,True):
    r=copy.deepcopy(q);r.update(id=arm+('_NULL' if ctrl else ''),trial=trial,language='en' if trial%2==0 else 'fi',control=ctrl)
    if ctrl:r.pop('pt');r.pop('key')
    rows.append(r)
 with tempfile.TemporaryDirectory(dir=ROOT/'generated') as d:
  p=pathlib.Path(d);dump(p/'selected.json',rows);v=[measure(x) for x in json.loads((p/'selected.json').read_text())];dump(p/'metrics.json',v);v=json.loads((p/'metrics.json').read_text());z=aggregate(v,list(range(8)));dump(p/'report.json',z)
  assert z['TC5']['all']['six']['passages']==0
  tc7=[dict(r,id='TC7') for r in v if r['id']=='TC5']; gates=candidate(v,tc7)['gates'];assert not gates['TC5']['joint_floors'] and not gates['TC5']['S2_band']
  # Capped closure is UNKNOWN and cannot pass even if count is large.
  zz=structure(S,[h(0,1,0,0,25,S)]*13,cap=0);assert zz['closure_status']=='UNKNOWN' and not zz['hits']['closures']
  bad=copy.deepcopy(v);bad[0]['hits']['passages']=True
  assert aggregate(bad,list(range(8)))['K0']['all']['six']['passages']==1
  for defect in (v[:-1],v+[v[0]]):reject(lambda:check(defect,list(range(8))))
  bad=copy.deepcopy(v);bad[0]['control']=True;reject(lambda:check(bad,list(range(8))))
  baseline={(r['id'],r['trial']):copy.deepcopy(r) for r in v};assert not compare_with(v,baseline)
  altered=copy.deepcopy(baseline);altered[v[0]['id'],v[0]['trial']]['S2']+=1;assert compare_with(v,altered)
  # Rebuild every fixture product from the serialized source in empty storage.
  p2=p/'rebuild';p2.mkdir();dump(p2/'selected.json',rows)
  v2=[measure(x) for x in json.loads((p2/'selected.json').read_text())];dump(p2/'metrics.json',v2);dump(p2/'report.json',aggregate(v2,list(range(8))))
  for name in ('selected.json','metrics.json','report.json'):assert digest(p/name)==digest(p2/name)
  for name in ('selected.json','metrics.json','report.json'):
   seal=digest(p/name);ob=json.loads((p/name).read_text())
   if name=='selected.json':ob[0]['S'][0][0]=(ob[0]['S'][0][0]+1)%6
   elif name=='metrics.json':ob[0]['S2']+=1
   else:ob['K0']['all']['joint']+=1
   dump(p2/'tampered.json',ob);assert digest(p2/'tampered.json')!=seal
  altered=copy.deepcopy(rows);altered[0]['H']=[h(0,1,0,0,3,altered[0]['S'])];altered[0]['H'][0]['arrows'][0][1]=5
  reject(lambda:measure(altered[0]))
 return {'status':'PASS' ,'tests':['physical guard and inverse, ordered swap cancellation and shortened tape','24/25 triangles','68/69 closure certificate','four signed offsets','invalid serialized map','eight groups serialized measurement/report and defect detection','missing duplicate wrong-control score faults','globally conflicting bijective edge maps veto','noncommuting maps','sealed ciphertext/H/score/report mutations','empty directory selected/measure/report rebuild'], 'limits':['rehashed tampering is rejected against the pre-existing frozen digest, not an attacker-controlled replacement seal']}
if __name__=='__main__':print(json.dumps(run(),indent=2))
