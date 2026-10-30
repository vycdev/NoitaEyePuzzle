#!/Users/vycdev/eyeloop/venv/bin/python
"""Supplied-fixture and synthetic-only controls; never creates a new cohort."""
import hashlib,itertools,json,pathlib,sys,time
from source645 import load_books,source
from keys645 import baseline,rail_key
from physical import transform
from discovery645 import fast,slow
from null645 import make
from graph645 import structural,returns,classify
R=pathlib.Path(__file__).parent; source_root=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle/results/action_strength_dose_v2_20261030')
b=(source_root/'generated/physical/packets.jsonl').read_bytes()
assert hashlib.sha256(b).hexdigest()=='62951d327d39a34f13d2ba08189048a2f044c878b887584a5a95e37767afe520'
fixtures=[q for q in map(json.loads,b.splitlines()) if q['id'] in ('K0','R_6_3','R_6_3_NULL')]
books=load_books();audit=[]
for q in fixtures:
 if q['control']:continue
 p=source(q['trial'],books);k=baseline(q['trial'],len(p['alphabet']))
 if q['id']=='R_6_3':k=rail_key(q['trial'],len(p['alphabet']),k['deck'])
 assert p['pt']==q['pt'] and all(k[f]==q['key'][f] for f in ('deck','read','S','actions'))
 for a,c in zip(p['pt'],q['S']):
  assert transform(k,a)[0]==c and transform(k,a,inverse=True)[0]==c
  assert transform(k,c,decode=True)[0]==a and transform(k,c,decode=True,inverse=True)[0]==a
 h=fast(q['S']);expected=sorted(q['H'],key=lambda x:(x['i'],x['j'],x['start'],x['other_start']))
 assert h==expected and slow(q['S'])==h
 row={'trial':q['trial'],'arm':q['id'],'book':p['book'],'language':p['language'],'characters':sum(map(len,q['S'])),'passages':len(h)}
 if q['id']=='R_6_3':
  n=next(x for x in fixtures if x['id']=='R_6_3_NULL' and x['trial']==q['trial'])
  z=make(q['S'],h,q['trial']);assert z['status']=='PASS' and z['S']==n['S']
  assert z['accepted']==n['null_receipt']['accepted'] and z['attempts']==n['null_receipt']['attempts']
  assert make(q['S'],h,q['trial'],proposal_cap=0,residual_cap=0)['status']=='FAIL'
  row.update(null_exact=True,null_accepted=z['accepted'],null_attempts=z['attempts'])
 audit.append(row)
# A literal three-node identity diagram has exactly 25 distinct agreeing
# labels in each directed triangle and no conflicts. Swap two targets on the
# closing edge to create actual conflicts without editing a computed score.
def diagram(n,conflict=False):
 S=[list(range(n)) for _ in range(9)];H=[]
 for i,j in [(0,1),(1,2),(0,2)]:
  m=list(range(n))
  if conflict and (i,j)==(0,2):m[0],m[1]=m[1],m[0]
  H.append(dict(i=i,j=j,start=0,end=n,other_start=0,other_end=n,length=n,offset=0,arrows=[[a,b] for a,b in enumerate(m)]))
 return S,H
for n in (24,25):
 S,H=diagram(n);g=structural(S,H,set());assert g['triangle_agreements']==n and g['triangle_conflicts']==0
S,H=diagram(25,True);assert structural(S,H,set())['triangle_conflicts']>0
# Zero-sized work budget returns UNKNOWN before exploring any closure.
assert structural(S,H,set(),cap=0)['closure_status']=='UNKNOWN'
# Disjoint spans have 48+15+3+1+1=68 closures, including
# canonical two-edge cycles between distinct parallel passages.
def closure_fixture(extra):
 specs=[(4,3,3),(3,3,1),(1,1,2),(1,1,1),(1,1,1)]+([(1,1,1)] if extra else [])
 S=[list(range(25))*len(specs) for _ in range(9)];H=[]
 for index,multiplicities in enumerate(specs):
  start=25*index;end=start+25
  for (i,j),copies in zip(((0,1),(1,2),(0,2)),multiplicities):
   for _ in range(copies):H.append(dict(i=i,j=j,start=start,end=end,other_start=start,other_end=end,length=25,offset=0,arrows=[[a,a] for a in range(25)]))
 return S,H
for extra,n in [(False,68),(True,69)]:
 S,H=closure_fixture(extra);z=structural(S,H,set());assert z['closures']==n
 assert z['closure_status']==('AT_LEAST' if n==69 else 'EXACT')
# Every empty lag stratum retains zero actual opportunities.
r=returns([[0] for _ in range(9)]);assert not any(r['opportunities']) and r['E8'] is None
# Three disjoint 32-lag pairs, with unique first symbols, provide literal
# 44/45/95/96 returns; unrelated pairs diverge at index zero.
for target in (44,45,95,96):
 seq=[];left=target
 for pair in range(3):
  n=min(left,32);left-=n;seq.append([pair,7]+[10]*32);seq.append([pair,8]+[10]*n+[11]*(32-n))
 seq.extend([[20],[21],[22]])
 assert returns(seq)['S2']==target
# Synthetic witness that the reference set affects both exact fields.
S=[[0,1,2,0] for _ in range(9)]
H=[dict(i=0,j=1,start=0,end=3,other_start=0,other_end=3,length=3,offset=0,arrows=[[0,1],[1,0],[2,2]]),dict(i=0,j=1,start=1,end=4,other_start=1,other_end=4,length=3,offset=0,arrows=[[0,0],[1,2],[2,1]])]
without=structural(S,H,set());with_both=structural(S,H,{(0,1,0,0,3),(0,1,1,1,3)})
assert without['extras']==2 and with_both['extras']==0
assert without['noncommuting']>0 and with_both['noncommuting']==0
assert structural(S,H,None)['extras'] is None and structural(S,H,None)['noncommuting'] is None
# Source fixture is from pinned 611 namespace; separate from fresh 645 seeds.
f=json.loads(next(open(source_root/'generated/authenticated_fixture/packets.jsonl')))
assert source(f['trial'],books,namespace=611000000)['pt']==f['pt']
node=json.loads((R/'generated/node_normalized.json').read_text())
for book,row in zip(books,node):
 assert book['book']==row['book'] and len(book['text'])==row['length'] and hashlib.sha256(book['text'].encode()).hexdigest()==row['sha256']
print(json.dumps({'status':'PARTIAL_PASS','fixture_audits':audit,'normalized_books':len(books),'literal_triangle_boundary':[24,25],'literal_S2_boundaries':[44,45,95,96],'triangle_conflict_detected':True,'closure_boundary':[68,69],'closure_zero_budget':'UNKNOWN','empty_lag_opportunities':True,'reference_identity_witness':{'extras_without':without['extras'],'extras_with':with_both['extras'],'nc_without':without['noncommuting'],'nc_with':with_both['noncommuting']},'no_new_cohorts':True,'not_certified':['five reference passage identities under threshold-only input rule','all threshold and wrong-counter controls','complete actual finalizer']},indent=2))
