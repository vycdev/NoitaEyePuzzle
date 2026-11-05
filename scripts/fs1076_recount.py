"""Independent streaming recount; no Eye solver is invoked."""
from fs1076_common import *
import ijson

def packet(path):
 vals=list(map(int,Path(path).read_text().split()));b=vals[0];p=1;rows=[]
 for _ in range(b):n=vals[p];p+=1;rows.append(vals[p:p+n]);p+=n
 assert p==len(vals);return rows

def recount():
 clock('stage6_recount_before');records=[json.loads(x)for x in(G/'calls.jsonl').read_text().splitlines()];unique={};duplicates=[]
 for c in records:
  k=(c['input']['path'],c['output']['path'],c['output']['sha256'])
  if k in unique:duplicates.append(dict(label=c['label'],output_sha256=c['output']['sha256'],reason='Repeated metadata receipt for retained output after interruption, not a solver rerun'))
  unique[k]=c
 rows=[]
 for c in unique.values():
  ip=ROOT/c['input']['path'];op=ROOT/c['output']['path'];assert sha(ip)==c['input']['sha256']and sha(op)==c['output']['sha256'];ct=packet(ip);n=c['n'];a=c['a'];m=c['model'];K=n if m in ['ROTATE7','BEATTY']else n-2 if m=='TWOHOLE'else n-1;counts=dict(classes=0,exact_texts=0,keys=0);sizes=[];corehashes=set();lengths=list(map(len,ct));offsets=[sum(lengths[:i])for i in range(len(ct))];samples=[]
  with op.open('rb')as f:
   prefix=f.read(4096).split(b'"classes":',1)[0];head=json.loads(prefix+b'"classes":[]}')
  if 'status'not in head:head=read(op)
  with op.open('rb')as f:
   for cl in ijson.items(f,'classes.item',use_float=True):
    h=digest(cl['core']);assert h not in corehashes;corehashes.add(h);counts['classes']+=1;assert len(cl['core'])==sum(lengths)and all(cl['core'][o]=='@'for o in offsets);assert cl['core'].count('@')==len(ct)and re.fullmatch('[@a-'+chr(96+a)+']+',cl['core'])
    fronts=set();ck=0
    for v in cl['variants']:
     assert v['first']not in fronts;fronts.add(v['first']);assert len(v['first'])==len(ct)and all(0<=ord(x)-97<a for x in v['first']);s=v['representative'];u,vv,q=s['key'];assert 0<=u<K and 0<=vv<K and 0<=q<n and sorted(s['inverse'])==list(range(n));assert v['key_count']>0;ck+=v['key_count'];counts['exact_texts']+=1
     if len(samples)<3:samples.append(dict(core_sha256=h,representative=s))
    assert ck==cl['class_size'];assert cl['canonical']==cl['variants'][0]['representative'];counts['keys']+=ck;sizes.append(ck)
  assert counts['classes']==c['classes']and counts['exact_texts']==c['exact_texts']and counts['keys']==c['keys'],c['label']
  if head['status']=='COMPLETE':assert head['clock_visits']==K*K,(c['label'],head['clock_visits'],K*K)
  elif head['status']=='STRUCTURE_REJECTED':
   good=list(map(len,ct))==L and all(lcp(ct[i],ct[j])==k for i,j,k in TREE)and[x==y for x,y in zip(ct[0][:49],ct[1][:49])]==MASK;assert not good and counts['classes']==0
  assert counts['classes']<=c['limit'];rows.append(dict(label=c['label'],model=m,status=head['status'],**counts,raw_key_multiplier=math.factorial(n-len(set(sum(ct,[])))),input=c['input'],output=c['output'],class_size_range=[min(sizes),max(sizes)]if sizes else[],output_complete=head['status']in ['COMPLETE','STRUCTURE_REJECTED']))
  print('RECOUNT',c['label'],head['status'],counts['classes'],flush=True)
 seals=[]
 for base in [R,R/'numeric',R/'finnish']:
  for phase in ['PILOT','GATE']:
   p=base/f'{phase}_OUTPUT1076.json'
   if not p.exists():continue
   rel=str(p.relative_to(ROOT));pushed(p);log=subprocess.check_output(['git','log','--format=%H','--',rel],cwd=ROOT,text=True).splitlines();assert log;seals.append(dict(path=rel,sha256=sha(p),seal_commit=log[0],pushed=True,complete_cohort=read(p)['complete_cohort']))
 for p in R.glob('EYE*SEAL1076.json'):pushed(p);seals.append(dict(path=str(p.relative_to(ROOT)),sha256=sha(p),pushed=True))
 manifest=[]
 for p in sorted(G.rglob('*')):
  if p.is_file():manifest.append(pin(p))
 write(R/'GENERATED_MANIFEST1076.json',dict(files=manifest,regeneration='Use scripts/fs1076_regenerate.py --output generated/fs1076/replay-new to regenerate fresh synthetic input/answer/null packets from frozen1076seeds. Rebuild enum and selector with fs1076_solver.py and fs1076_selector.py from frozen public book pins. Do not rerun any Eye census. Full solver call argv/input/binary hashes are in calls.jsonl and compact output seals.',dependencies='Owner Python3.12 venv: numpy and ijson3.6.0;Appleclang C++17;one numerical worker/one library thread. Public Gutenberg source URLs and raw/normalized hashes in SOURCES1076.'))
 enum=read(R/'ENUM1076.json');eye=[]
 for p in [R/'EYE1076.json',R/'numeric/EYE1076.json',R/'finnish/EYE1076.json']:
  if p.exists():eye+=read(p)['models']
 write(R/'RECOUNT1076.json',dict(status='PASS',calls=len(rows),metadata_receipts=len(records),duplicate_receipts=duplicates,rows=rows,seals=seals,engineering_complete=enum['complete'],engineering_counts=[dict(model=z['model'],case=z['case'],classes=z['classes'],status=z['call']['status'])for z in enum['rows']],eye_parent_calls=sum('_parent'in x['label']for x in rows),eye_classes=sum(x['classes']for x in eye),all_class_multiplicities_and_unique_cores_checked=True,all_retained_call_pins_verified=True,caps_never_count_as_complete=True,manifest=pin(R/'GENERATED_MANIFEST1076.json'),no_eye_solver_rerun=True))
 clock('stage6_recount_complete',calls=len(rows));checkpoint('independent class, multiplicity, input/output and pushed-seal recount')
if __name__=='__main__':recount()
