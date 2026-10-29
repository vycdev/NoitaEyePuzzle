#!/usr/bin/env python3
import itertools,json,hashlib,time,sys,pathlib,collections,subprocess,os
R=pathlib.Path(__file__).resolve().parent
G=R/'generated'; G.mkdir(exist_ok=True)
def dump(p,x): p.write_text(json.dumps(x,sort_keys=True,indent=2)+'\n')
def sha(p):
 b=p.read_bytes(); return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def clock(s):
 with (R/'CLOCK.jsonl').open('a') as f:f.write(json.dumps({'stage':s,'utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),'monotonic':time.monotonic()})+'\n')
def cuts(S):
 c=[]
 for j,b in enumerate(S):
  best=0
  for a in S[:j]:
   k=0
   while k<min(len(a),len(b)) and a[k]==b[k]: k+=1
   best=max(best,k)
  c.append(best)
 return c
def passrule(a,b,m,eqnum=1,eqden=4,rep=3):
 n=len(a); return n>=m and sum(x==y for x,y in zip(a,b))*eqden<=n*eqnum and n-len(set(a))>=rep
def valid(a,b):
 d={}; e={}
 for x,y in zip(a,b):
  if (x in d and d[x]!=y) or (y in e and e[y]!=x):return False
  d[x]=y;e[y]=x
 return True
def packet(i,j,x,y,a,b):return [i,j,x,y,len(a),[list(z) for z in sorted(set(zip(a,b)))]]
def detect(S,m=24,eqnum=1,eqden=4,rep=3):
 c=cuts(S); out=[]
 for i in range(len(S)):
  for j in range(i+1,len(S)):
   A=S[i][c[i]:];B=S[j][c[j]:]
   for delta in range(-len(A)+1,len(B)):
    x=max(0,-delta); y=x+delta; end=min(len(A)-x,len(B)-y)
    # enumerate maximal intervals by sliding right endpoint; each start's furthest right
    d={};e={};counts=collections.Counter();right=0
    for l in range(end):
     while right<end:
      a,b=A[x+right],B[y+right]
      if (a in d and d[a]!=b) or (b in e and e[b]!=a):break
      d[a]=b;e[b]=a;counts[a]+=1;right+=1
     # left maximal if prior symbol cannot join this complete window
     if right-l>=m:
      aa=A[x+l:x+right];bb=B[y+l:y+right]
      if (l==0 or not valid(A[x+l-1:x+right],B[y+l-1:y+right])) and passrule(aa,bb,m,eqnum,eqden,rep):
       out.append(packet(i,j,c[i]+x+l,c[j]+y+l,aa,bb))
     if right>l:
      a,b=A[x+l],B[y+l];counts[a]-=1
      if not counts[a]:del d[a];del e[b]
     else:right=l+1
 return sorted(out)
def oracle(S,m=24,eqnum=1,eqden=4,rep=3):
 c=cuts(S); out=[]
 for i in range(len(S)):
  for j in range(i+1,len(S)):
   A=S[i];B=S[j]
   for x in range(c[i],len(A)):
    for y in range(c[j],len(B)):
     for n in range(m,min(len(A)-x,len(B)-y)+1):
      a=A[x:x+n];b=B[y:y+n]
      if not valid(a,b):continue
      if x>c[i] and y>c[j] and valid(A[x-1:x+n],B[y-1:y+n]):continue
      if x+n<len(A) and y+n<len(B) and valid(A[x:x+n+1],B[y:y+n+1]):continue
      if passrule(a,b,m,eqnum,eqden,rep):out.append(packet(i,j,x,y,a,b))
 return sorted(out)
def key(row):return (row['trial'],row['arm'],row['control'])
def export():
 src=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane15/results/lf4_independent_replication_20261029/generated')
 mf=json.loads((R.parent/'lf4_independent_replication_20261029/GENERATED_MANIFEST.json').read_text())
 pins={pathlib.Path(x['path']).name:x for x in mf['files'] if x['path'] in ['results/lf4_independent_replication_20261029/generated/'+q for q in ('main.jsonl','main_closed.jsonl','pilot_closed.jsonl')]}
 for f in pins:
  assert sha(src/f)['sha256']==pins[f]['sha256'] and sha(src/f)['bytes']==pins[f]['bytes']
 seal=json.loads((R.parent/'lf4_independent_replication_20261029/STUDY_SEAL.json').read_text())
 langs={}; raw={}
 for line in (src/'main.jsonl').open():
  x=json.loads(line);langs[x['trial']]=x['language'];raw[x['trial']]=x
 ids=[];counts=collections.Counter()
 for t in seal['main_ids']:
  lang=langs[t]
  if counts[lang]<16:ids.append(t);counts[lang]+=1
 assert counts=={'en':16,'fi':16}
 pilot=[]
 for line in (src/'pilot_closed.jsonl').open():
  x=json.loads(line)['row']
  if x['trial'] not in [t for t,_ in pilot] and sum(langs_==x['language'] for _,langs_ in pilot)<2: pilot.append((x['trial'],x['language']))
 pids=[x[0] for x in pilot]
 for name,sel in [('main',ids),('pilot',pids)]:
  rows=[]
  for line in (src/(name+'_closed.jsonl')).open():
   x=json.loads(line)['row']
   if x['trial'] in sel and x['arm'] in ('K0','LF4'):
    y={k:x[k] for k in ('trial','language','arm','control','S')};
    if x['control']:y['permutation']=x['null_info']['permutation']
    rows.append(y)
  assert len(rows)==len(sel)*4 and len({key(x) for x in rows})==len(rows)
  (G/(name+'_input.jsonl')).write_text(''.join(json.dumps(x,sort_keys=True,separators=(',',':'))+'\n' for x in rows))
 dump(R/'INPUT_PINS.json',{'source_files':{f:sha(src/f) for f in pins},'main_ids':ids,'pilot_ids':pids,'export':{f:sha(G/(f+'_input.jsonl')) for f in ('main','pilot')},'documentation':{str(p):sha(p) for p in [pathlib.Path('notes/CANONICAL_SAVED_CARD_CENSUS_20261029.md'),R.parent/'canonical_saved_card_census_20261029/DEFINITIONS.md',pathlib.Path('notes/LF4_INDEPENDENT_REPLICATION_20261029.md')]+[R.parent/'lf4_independent_replication_20261029'/x for x in ('INPUTS.json','STUDY_SEAL.json','GENERATED_MANIFEST.json','NULL_LAW.md','REPRODUCE.md')]}})
def read(name):return [json.loads(x) for x in (G/(name+'_input.jsonl')).read_text().splitlines()]
def checks():
 seq=[tuple(x) for n in range(6) for x in itertools.product(range(3),repeat=n)]
 n=0
 for a in seq:
  for b in seq:
   assert detect([a,b],2,1,1,0)==oracle([a,b],2,1,1,0);n+=1
 # Full-size artificial carriers with isolated test pair and seven empty bodies.
 cases=[]
 for length in (23,24,25):
  a=list(range(length));a[-3:]=a[:3];b=[x+100 for x in a];cases.append([a,b]+[[] for _ in range(7)])
 a=list(range(24));a[-3:]=a[:3];b=[x+100 for x in a]
 for k in (6,7):
  z=b[:]
  for t in range(k):z[t]=a[t]
  cases.append([a,z]+[[] for _ in range(7)])
 cases.extend([[list(range(25)),[x+100 for x in range(25)]]+[[] for _ in range(7)], [[1,2,3,4]+list(range(30)),[1,2,3,9]+[x+100 for x in range(30)]]+[[] for _ in range(7)]])
 a=[x%12 for x in range(30)];b=[x+40 for x in a];b[-1]=b[-2];cases.append([a,b]+[[] for _ in range(7)])
 for S in cases:
  assert detect(S)==oracle(S)
  assert detect(S[::-1])==oracle(S[::-1])
 dump(R/'ORACLE.json',{'tiny_pairs':n,'artificial_nine_body_cases':len(cases)*2,'discrepancies':0,'tiny_thresholds':[2,1,1,0]})
def result(rows):return [{'trial':x['trial'],'arm':x['arm'],'control':x['control'],'language':x['language'],'spans':detect(x['S'])} for x in rows]
def compare(a,b):
 ka={key(x):x for x in a};kb={key(x):x for x in b}
 if len(ka)!=len(a) or len(kb)!=len(b) or set(ka)!=set(kb):return {'error':'missing_or_duplicate_record'}
 bad=[]
 for k in sorted(ka):
  A=ka[k]['spans'];B=kb[k]['spans'];
  if len({json.dumps(x) for x in A})!=len(A) or len({json.dumps(x) for x in B})!=len(B):bad.append([k,'duplicate_span']);continue
  if A!=B:bad.append([k,'span_or_map_difference'])
 return {'error':None,'differences':bad}
def controls():
 a=list(range(24));a[-3:]=a[:3];b=[x+100 for x in a];S=[a,b]+[[] for _ in range(7)]
 orig=detect(S);assert len(orig)==1
 bad=b[:];bad[-1]=bad[-2];assert not detect([a,bad]+[[] for _ in range(7)])
 x=[{'trial':363000000,'arm':'carrier','control':False,'spans':orig}]
 variants=[[],x+x,[dict(x[0],spans=[])], [dict(x[0],spans=orig+orig)], [dict(x[0],spans=[[0,1,1,0,24,orig[0][5]]])], [dict(x[0],spans=[[0,1,0,0,24,[[999,888]]]])]]
 assert all(compare(x,z).get('error') or compare(x,z).get('differences') for z in variants)
 dump(R/'CONTROLS.json',{'known_carrier':True,'kernel_conflict_loss':True,'comparator_mutations_detected':len(variants),'physical_replay': 'NOT PERFORMED'})
def replay(rows):
 count=0
 for trial in sorted({r['trial'] for r in rows}):
  factory=R.parent/'lf4_independent_replication_20261029/factory.cjs'
  env=os.environ.copy();env.update(EDIT_NAMESPACE='305000000',NOITA_DATA_ROOT='/Users/vycdev/code/NoitaEyePuzzle',UV_THREADPOOL_SIZE='1',OMP_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1',VECLIB_MAXIMUM_THREADS='1',TMPDIR=str(G),XDG_CACHE_HOME=str(G),PYTHONDONTWRITEBYTECODE='1')
  plant=json.loads(subprocess.check_output(['node','--single-threaded','--v8-pool-size=1',str(factory),str(trial)],env=env))
  k=plant['key8']; read=k['read']; A=len(read); nonreader=next(i for i in range(83) if i not in read)
  for row in [r for r in rows if r['trial']==trial and not r['control']]:
   for pt,ct in zip(plant['pt'],row['S']):
    deck=k['deck'][:];prev=None;hist=[];recovered=[]
    for symbol,out in zip(pt,ct):
     bank=[deck[i] for i in read]
     if prev in bank:bank[bank.index(prev)]=deck[nonreader]
     idx=bank.index(out)
     a=idx if row['arm']=='K0' else (sum(hist)-idx)%A
     recovered.append(a)
     assert a==symbol
     deck=[deck[q] for q in k['actions'][a]]
     prev=out;hist=(hist+[a])[-3:]
    assert recovered==pt and len(pt)==len(ct)
   count+=1
 return count
def nullcheck(rows,results):
 indexed={key(x):x for x in rows}; spans={key(x):x['spans'] for x in results}; n=0; witnesses=0
 for orig in (x for x in rows if not x['control']):
  null=indexed[(orig['trial'],orig['arm'],True)]; P=null['permutation']; S=orig['S']; T=null['S'];c=cuts(S)
  assert sorted(P)==list(range(83))
  for a,b in zip(S,T):
   assert collections.Counter(a)==collections.Counter(b) and all(x!=y for x,y in zip(b,b[1:]))
  for j,(a,b) in enumerate(zip(S,T)):
   longest=0
   for h,other in enumerate(S):
    if h==j:continue
    z=0
    while z<min(len(a),len(other)) and a[z]==other[z]:z+=1
    longest=max(longest,z)
   assert a[:min(len(a),longest+1)]==b[:min(len(b),longest+1)]
  for i,j,x,y,l,arrows in spans[key(orig)]:
   for k in range(l):
    assert T[i][x+k]==P[S[i][x+k]] and T[j][y+k]==P[S[j][y+k]]
   assert valid(T[i][x:x+l],T[j][y:y+l]);witnesses+=1
  n+=1
 return {'nulls':n,'protected_witnesses':witnesses}
def report(a,b):
 result=compare(a,b)
 result['records']=len(a)
 result['spans']=sum(len(x['spans']) for x in a)
 return result
def serialized_controls():
 rows=read('pilot');a=[json.loads(x) for x in (G/'pilot_independent.jsonl').read_text().splitlines()]
 # Actual report path after a disk roundtrip into a clean directory.
 d=G/'control_rebuild';d.mkdir(exist_ok=True)
 def run(z):
  (d/'packet.json').write_text(json.dumps(z,sort_keys=True))
  b=json.loads((d/'packet.json').read_text());out=report(a,b)
  (d/'report.json').write_text(json.dumps(out,sort_keys=True));return json.loads((d/'report.json').read_text())
 assert not run(a)['differences']
 import copy
 variants=[]
 variants.append(a[:-1]);variants.append(a+[a[0]])
 idx=next(i for i,x in enumerate(a) if x['spans'])
 for mode in ('missing','duplicate','offset','map'):
  b=copy.deepcopy(a);span=b[idx]['spans'][0]
  if mode=='missing':b[idx]['spans'].pop(0)
  if mode=='duplicate':b[idx]['spans'].append(span)
  if mode=='offset':span[2]+=1
  if mode=='map':span[5][0][1]+=1
  variants.append(b)
 for b in variants:
  r=run(b);assert r.get('error') or r.get('differences')
 dump(R/'SERIALIZED_CONTROLS.json',{'pilot_records':len(a),'mutations_detected':len(variants),'rehash':'mutation serialized afresh; semantic comparison independent of hash','clean_rebuild':True})
def run_pilot_validation():
 rows=read('pilot'); res=[json.loads(x) for x in (G/'pilot_independent.jsonl').read_text().splitlines()]
 t=time.monotonic(); a=nullcheck(rows,res);a['physical_originals']=replay(rows);a['validation_seconds']=time.monotonic()-t
 assert a['physical_originals']==8 and a['nulls']==8
 dump(R/'PILOT_VALIDATION.json',a)
if __name__=='__main__':
 stage=sys.argv[1];clock(stage+'_start')
 if stage=='export':export()
 elif stage=='checks':checks();controls()
 elif stage=='pilot_validation':run_pilot_validation();serialized_controls()
 elif stage in ('pilot','main'):
  t=time.monotonic();rows=read(stage);v=result(rows);(G/(stage+'_independent.jsonl')).write_text(''.join(json.dumps(x,sort_keys=True,separators=(',',':'))+'\n' for x in v));dump(R/(stage.upper()+'_TIMING.json'),{'records':len(v),'seconds':time.monotonic()-t,'spans':sum(len(x['spans']) for x in v)})
 clock(stage+'_checkpoint')
