"""Separate serialized recount: no production grader or final-label function."""
import json,hashlib,math
from pathlib import Path
D=Path(__file__).resolve().parent;G=D/'generated';ROOT=D.parents[1]
def read(p):return json.loads(Path(p).read_text())
def pin(p):
 p=Path(p);return dict(path=str(p.relative_to(ROOT)),bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest())
def second_decode(cipher,key):
 n=key['N'];a=key['A'];index={p:i for i,p in enumerate(key['read'])};answers=[]
 for tape in cipher:
  loc=[0]*n
  for site,face in enumerate(key['D']):loc[face]=site
  out=[]
  for t,face in enumerate(tape):
   site=loc[face]
   if site not in index:raise ValueError('outside bank')
   letter=(index[site]-sum(out[max(0,t-3):t])-min(t,3))%a;out.append(letter)
   loc=[(p+n-1)%n for p in loc]
   if t>=3:
    row=list(range(n))
    for x,y in key['swaps'][out[t-3]]:row[x],row[y]=row[y],row[x]
    loc=[row[p]for p in loc]
  answers.append(out)
 return answers
def recount():
 import sys
 sys.path.insert(0,str(ROOT/'results/arc_solver_ladder_20261102'))
 import physical867 as physical
 faults=[]
 for name in ('wrong_action_row','shifted_origin','bank_site_off_by_one','label_pinned_wrong','witness_fails_reencryption','cap_counted_as_success'):
  data=read(G/'faults'/(name+'.json'));p=data['p'];z=data['z'];assert data['result']['label']=='FAILED_CONTROL'
  key=dict(N=p['N'],A=p['A'],D=z['D'],read=p['read'],swaps=p['swaps'],X=sorted(p['read'])[:min(14,p['A'])],Y=[i for i in range(p['N'])if i not in p['read']][:min(13,p['N']-p['A'])])
  if name=='cap_counted_as_success':rejected=z['seconds']>300;reason='over cap'
  elif name=='label_pinned_wrong':rejected=any(v>=0 and z['D'][i]!=v for i,v in enumerate(p['partial_D']));reason='supplied label violation'
  else:
   try:rejected=[physical.encrypt(key,b)for b in z['plaintext']]!=p['cipher'];reason='physical re-encryption mismatch'
   except AssertionError:rejected=True;reason='illegal bank/key'
  assert rejected;faults.append(dict(fault=name,rejected=True,independent_reason=reason))
 tiny=[]
 for j,expected in enumerate((1,0,1,0,372,322,42,6)):
  data=read(G/'tiny'/('tiny'+str(j)+'.json'));p=data['p'];z=data['z']
  found={tuple(d)for d in z['all_D']};assert found=={tuple(d)for d in data['independent_D']}and len(found)==expected==z['witnesses']
  for d in found:
   key=dict(N=p['N'],A=p['A'],D=list(d),read=p['read'],swaps=p['swaps'],X=sorted(p['read'])[:min(14,p['A'])],Y=[i for i in range(p['N'])if i not in p['read']][:min(13,p['N']-p['A'])])
   pt=second_decode(p['cipher'],key);assert [physical.encrypt(key,b)for b in pt]==p['cipher']
  tiny.append(dict(id=p['id'],witnesses=len(found),all_physically_reencrypted=True))
 groups={}
 for name in ('ANCHORS','PILOT','CURVE','REFUTE'):
  path=D/(name+'.json')
  if path.exists():
   r=read(path);groups[name]=r.get('rows',[])
   if name=='REFUTE':groups['REFUTE_POSITIVES']=r.get('positive_rows',[])
 checked=[];sample={};labels=[]
 for name,rows in groups.items():
  for row in rows:
   p=read(G/'inputs'/(row['id']+'.json'));z=read(G/'outputs'/(row['id']+'_'+row['arm']+'.json'));a=read(G/'plants'/(row['plant_id']+'.json'))
   assert pin(G/'inputs'/(row['id']+'.json'))==row['input_pin']
   assert pin(G/'outputs'/(row['id']+'_'+row['arm']+'.json'))==row['output_pin']
   right=sum(z['plaintext'][b][t]==a['pt'][b][t]for b in range(len(z['plaintext']))for t in range(len(z['plaintext'][b])))
   traced=sum(map(len,z['plaintext']));assert right==row['correct']and traced==row['deepest']
   complete=z['status']=='SAT';re=False
   if complete:
    key=dict(N=p['N'],A=p['A'],D=z['D'],read=p['read'],swaps=p['swaps'],X=sorted(p['read'])[:min(14,p['A'])],Y=[i for i in range(p['N'])if i not in p['read']][:min(13,p['N']-p['A'])])
    physical.legal(key);decoded=second_decode(p['cipher'],key);assert decoded==z['plaintext'];assert list(map(len,decoded))==p['expected_lengths']
    assert all(v<0 or z['D'][i]==v for i,v in enumerate(p['partial_D']))
    re=[physical.encrypt(key,b)for b in decoded]==p['cipher'];assert re
    sample.setdefault((row['kind'],row['L']),row['id'])
    labels.append(dict(id=row['id'],D=z['D'],key_hash=hashlib.sha256(json.dumps(key,sort_keys=True).encode()).hexdigest()))
   success=complete and re and right>=math.ceil(.98*sum(p['expected_lengths']))and z['seconds']<=row['cap_seconds']
   assert success==row['pass_case']
   checked.append(dict(id=row['id'],group=name,status=z['status'],correct=right,deepest=traced,success=success,reencrypt=re))
 controls=read(D/'CONTROLS.json')['passed'];pilot=read(D/'PILOT.json')if (D/'PILOT.json').exists()else None;curve=read(D/'CURVE.json')if (D/'CURVE.json').exists()else None
 if not controls:label='FAILED_CONTROL'
 elif pilot is None:label='INCOMPLETE'
 else:
  pp=sum(r['pass_case']for r in pilot['rows'])>=2 or sum(r['deepest']>=2*r['old_deepest']for r in pilot['rows'])>=3;assert pp==pilot['passed']
  if not pp:label='LU2_SAME'
  elif not curve or not curve['complete']:label='INCOMPLETE'
  else:
   counts={(k,l):sum(r['pass_case']for r in curve['rows']if r['kind']==k and r['L']==l)for k in ('GIBBS','PLAIN')for l in (48,64,83)}
   label='LU2_SAME'if any(counts[k,48]<3 for k in ('GIBBS','PLAIN'))else 'LU2_OPEN'if all(counts[k,83]>=3 for k in ('GIBBS','PLAIN'))else 'LU2_MOVED'
 ref=read(D/'REFUTE.json')if (D/'REFUTE.json').exists()else None;refcounts=None
 if ref:
  rr=ref['rows'];pos=ref['positive_rows'];good=all(r['status']=='SAT'and r['reencrypt']for r in pos)
  if not good:assert ref['label']=='FAILED_CONTROL'and not rr
  else:assert sum(r['status']=='UNSAT'for r in rr)==ref['refuted']
  refcounts=dict(positive_sat=sum(r['status']=='SAT'for r in pos),positive_n=len(pos),wrong_n=len(rr),refuted=sum(r['status']=='UNSAT'for r in rr),capped=sum(r['status']=='UNKNOWN'for r in rr),valid=good)
 out=dict(passed=True,label=label,checked=checked,labels=labels,tiny=tiny,faults=faults,representative_witnesses=[dict(kind=k,L=l,id=i)for (k,l),i in sample.items()],refutation=refcounts,method='separate face-location decoder; every SAT key and every tiny key physically re-encrypted; outcomes rebuilt without production grader')
 (D/'RECOUNT.json').write_text(json.dumps(out,indent=2,sort_keys=True)+'\n')
 print(json.dumps(dict(passed=True,label=label,rows=len(checked),keys=len(labels),refutation=refcounts)),flush=True)
if __name__=='__main__':recount()
