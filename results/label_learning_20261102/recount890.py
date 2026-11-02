"""Independent recount: serialized outputs and separate face-location decoder only."""
import json,hashlib,math,sys,csv
from pathlib import Path
D=Path(__file__).resolve().parent;G=D/'generated';ROOT=D.parents[1]
def read(p):return json.loads(Path(p).read_text())
def pin(p):
 p=Path(p);return dict(path=str(p.relative_to(ROOT)),bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest())
def decode(cipher,key):
 n=key['N'];a=key['A'];index={p:i for i,p in enumerate(key['read'])};answers=[]
 for tape in cipher:
  loc=[0]*n
  for site,face in enumerate(key['D']):loc[face]=site
  out=[]
  for t,face in enumerate(tape):
   site=loc[face]
   if site not in index:raise ValueError('outside bank')
   letter=(index[site]-sum(out[max(0,t-3):t])-min(t,3))%a;out.append(letter);loc=[(p+n-1)%n for p in loc]
   if t>=3:
    row=list(range(n))
    for x,y in key['swaps'][out[t-3]]:row[x],row[y]=row[y],row[x]
    loc=[row[p]for p in loc]
  answers.append(out)
 return answers
def key(p,z):return dict(N=p['N'],A=p['A'],D=z['D'],read=p['read'],swaps=p['swaps'],X=sorted(p['read'])[:min(14,p['A'])],Y=[i for i in range(p['N'])if i not in p['read']][:min(13,p['N']-p['A'])])
def main():
 sys.path.insert(0,str(ROOT/'results/arc_solver_ladder_20261102'));import physical867 as physical
 controls=read(D/'CONTROLS.json');tiny=[];faults=[];groups={}
 for arm in controls['surviving']:
  for j,expected in enumerate([1,0,1,0,372,322,42,6]):
   data=read(G/'tiny'/('tiny'+str(j)+'_'+arm+'.json'));p=data['p'];z=data['z'];oracle=read(G/'tiny'/('tiny'+str(j)+'_independent.json'));found={tuple(d)for d in z['all_D']}
   assert found=={tuple(d)for d in oracle['independent_D']}and len(found)==z['witnesses']==expected
   for d in found:
    k=key(p,dict(D=list(d)));pt=decode(p['cipher'],k);assert [physical.encrypt(k,b)for b in pt]==p['cipher']
   tiny.append(dict(arm=arm,id=p['id'],witnesses=len(found),all_reencrypted=True))
  for name in ['wrong_action_row','shifted_origin','bank_site_off_by_one','label_pinned_wrong','witness_fails_reencryption','cap_counted_as_success']:
   data=read(G/'faults'/(name+'_'+arm+'.json'));p=data['p'];z=data['z'];assert data['result']['label']=='FAILED_CONTROL'
   if name=='cap_counted_as_success':rejected=z['seconds']>300
   elif name=='label_pinned_wrong':rejected=any(v>=0 and z['D'][i]!=v for i,v in enumerate(p['partial_D']))
   else:
    try:rejected=[physical.encrypt(key(p,z),b)for b in z['plaintext']]!=p['cipher']
    except AssertionError:rejected=True
   assert rejected;faults.append(dict(arm=arm,fault=name,rejected=True))
  groups['ANCHORS_'+arm]=read(D/('ANCHORS_'+arm+'.json'))['rows']
 for name in ['PILOT','CURVE']:
  if (D/(name+'.json')).exists():groups[name]=read(D/(name+'.json'))['rows']
 if (D/'REFUTE.json').exists():
  ref=read(D/'REFUTE.json');groups['REFUTE']=ref['rows'];groups['REFUTE_POSITIVES']=ref['positive_rows']
 checked=[];labels=[];representatives={};rebuilt={}
 for group,rows in groups.items():
  rebuilt[group]=[]
  for r in rows:
   pp=G/'inputs'/(r['id']+'.json');zp=G/'outputs'/(r['id']+'_'+r['arm']+'.json');p=read(pp);z=read(zp);a=read(G/'plants'/(r['plant_id']+'.json'))
   assert pin(pp)==r['input_pin']and pin(zp)==r['output_pin'];right=sum(x==y for b,c in zip(z['plaintext'],a['pt'])for x,y in zip(b,c));deep=sum(map(len,z['plaintext']));assert right==r['correct']and deep==r['deepest']
   complete=z['status']=='SAT';re=False
   if complete:
    k=key(p,z);physical.legal(k);assert sorted(k['D'])==list(range(p['N']));assert all(v<0 or z['D'][i]==v for i,v in enumerate(p['partial_D']));pt=decode(p['cipher'],k);assert pt==z['plaintext']and list(map(len,pt))==p['expected_lengths'];re=[physical.encrypt(k,b)for b in pt]==p['cipher'];assert re
    representatives.setdefault((r['kind'],r['L']),dict(id=r['id'],arm=r['arm'],group=group));labels.append(dict(id=r['id'],arm=r['arm'],D=z['D']))
   passed=complete and re and right>=math.ceil(.98*sum(p['expected_lengths']))and z['seconds']<=r['cap_seconds'];assert passed==r['pass_case'];new=dict(id=r['id'],arm=r['arm'],group=group,status=z['status'],correct=right,deepest=deep,passed=passed,reencrypt=re,seconds=z['seconds'],kind=r['kind'],L=r['L']);checked.append(new);rebuilt[group].append(new)
 pilot=read(D/'PILOT.json')if(D/'PILOT.json').exists()else None;curve=read(D/'CURVE.json')if(D/'CURVE.json').exists()else None;pilotcounts={};passedpilot=False;chosen=None
 if pilot:
  for arm in controls['surviving']:
   rr=[r for r in rebuilt['PILOT']if r['arm']==arm];g=sum(r['passed']for r in rr if r['kind']=='GIBBS');p=sum(r['passed']for r in rr if r['kind']=='PLAIN');passed=g>=3 or p>=2
   pilotcounts[arm]=dict(gibbs_solves=g,plain_solves=p,solves=g+p,seconds=sum(r['seconds']for r in rr),passed=passed);assert pilotcounts[arm]==pilot['arms'][arm]
  passedpilot=any(r['passed']for r in pilotcounts.values());assert passedpilot==pilot['passed'];chosen=min(controls['surviving'],key=lambda arm:(-pilotcounts[arm]['solves'],pilotcounts[arm]['seconds']))if passedpilot else None;assert chosen==pilot['selected_arm']
 counts={k:{str(l):sum(r['passed']for r in rebuilt.get('CURVE',[])if r['kind']==k and r['L']==l)for l in [48,64,83]}for k in ['GIBBS','PLAIN']}
 if not controls['passed']:label='FAILED_CONTROL'
 elif pilot is None:label='INCOMPLETE'
 elif not passedpilot:label='LC_SAME'
 elif curve is None or not curve['complete']:label='INCOMPLETE'
 elif all(counts[k]['83']>=3 for k in counts):label='LC_OPEN'
 elif all(counts[k]['64']>=3 for k in counts):label='LC_MOVED'
 else:label='LC_SAME'
 if curve:assert label==curve['label']
 refcounts=None
 if(D/'REFUTE.json').exists():
  ref=read(D/'REFUTE.json');positive=sum(r['status']=='SAT'and r['reencrypt']for r in rebuilt['REFUTE_POSITIVES']);rr=rebuilt['REFUTE'];refuted=sum(r['status']=='UNSAT'for r in rr)
  if positive<4:assert ref['label']=='FAILED_CONTROL'and not rr
  else:assert refuted==ref['refuted']
  refcounts=dict(positive_sat=positive,wrong_n=len(rr),refuted=refuted,capped=sum(r['status']=='UNKNOWN'for r in rr),L=ref['L'],supplied_labels=ref['labels_supplied'])
 out=dict(passed=True,label=label,pilot_counts=pilotcounts,selected_arm=chosen,curve_counts={k:{str(l):counts[k][str(l)]if any(r['kind']==k and r['L']==l for r in rebuilt.get('CURVE',[]))else None for l in [48,64,83]}for k in counts},checked=checked,labels=labels,tiny=tiny,faults=faults,representatives=[dict(kind=k,L=l,**v)for(k,l),v in representatives.items()],refutation=refcounts,method='separate face-location decode and physical re-encryption of every serialized SAT and every tiny witness; no production grader/label imports')
 (D/'RECOUNT.json').write_text(json.dumps(out,sort_keys=True,indent=2)+'\n');print(json.dumps(dict(passed=True,label=label,rows=len(checked),keys=len(labels),pilot_counts=pilotcounts,curve_counts=counts,refutation=refcounts)),flush=True)
if __name__=='__main__':main()
