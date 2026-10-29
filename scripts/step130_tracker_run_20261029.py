import os,sys,json,random,hashlib,time,datetime,subprocess,itertools,collections
from pathlib import Path
from step130_tracker_verify_20261029 import transform
R=Path('results/tiny_tracker_sequenced_rung_20261029'); G=R/'generated'; ROOT=Path('/Users/vycdev/code/NoitaEyePuzzle'); NS=130000000
START='2026-10-29T14:12:59+00:00'
def now():return datetime.datetime.now(datetime.timezone.utc).isoformat()
def clock(stage):
 elapsed=(datetime.datetime.now(datetime.timezone.utc)-datetime.datetime.fromisoformat(START)).total_seconds()
 with (R/'CLOCK.jsonl').open('a') as f:f.write(json.dumps({'stage':stage,'utc':now(),'elapsed_seconds':elapsed})+'\n')
 if elapsed>=9600 and stage not in ('closeout',):raise RuntimeError('research reserve reached')
 return elapsed
def dump(path,x):path.write_text(json.dumps(x,indent=2,sort_keys=True)+'\n')
def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def key(r):return {'n':r.sample(range(7),3),'s':[r.randrange(1,7) for _ in range(3)],'h':r.randrange(7),'L':r.sample(range(7),7)}
def enc(k,seq):
 voices=[[k['n'][i],i,1] for i in range(2)];h=k['h'];prev=None;out=[]
 for t,a in enumerate(seq):
  e=[sum((amp+1)*(3-min((x-p)%7,(p-x)%7)) for p,age,amp in voices) for x in range(7)]
  order=sorted(range(7),key=lambda x:(-e[x],x));raw=[k['L'][(x+h)%7] for x in order];bank=[x for x in raw if x!=prev];y=bank[a];out.append(y);prev=y
  for v in voices:v[1]+=1
  j=max(range(2),key=lambda j:(voices[j][1],-j)) if a==2 else t%2
  voices[j]=[k['n'][a],0,0 if a==2 else 1+a];h=(h+k['s'][a])%7
 return out
def opening(p,r,n):
 for i in range(1,9):p[i][:2]=p[0][:2]
 vals=r.sample(range(3),3)
 for g,val in zip(([0,1,2],[3,4,5],[6,7,8]),vals):
  for i in g:p[i][2]=val
 def fork(group,pos):
  for i in group[1:]:p[i][:pos]=p[group[0]][:pos]
  vals=r.sample(range(3),len(group))
  for i,v in zip(group,vals):p[i][pos]=v
 fork([0,1,2],min(24,n-1));fork([3,4,5],5)
 p[4][:9]=p[3][:9];p[4][9]=(p[3][9]+1+r.randrange(2))%3
 fork([6,7,8],20)
def tree(p,n):
 def distinct(ix,pos):return len({p[i][pos] for i in ix})==len(ix)
 return all(x[:2]==p[0][:2] for x in p) and distinct([0,3,6],2) and all(p[i][2]==p[i//3*3][2] for i in range(9)) and all(p[i][:min(24,n-1)]==p[0][:min(24,n-1)] for i in (1,2)) and distinct([0,1,2],min(24,n-1)) and all(p[i][:5]==p[3][:5] for i in (4,5)) and distinct([3,4,5],5) and p[3][:9]==p[4][:9] and p[3][9]!=p[4][9] and all(p[i][:20]==p[6][:20] for i in (7,8)) and distinct([6,7,8],20)
def balanced(r):
 # Construct the original tree first, then uniformly shuffle each body's residual multiset.
 for attempt in range(1,10001):
  p=[[r.randrange(3) for _ in range(48)] for _ in range(9)];opening(p,r,48)
  fixed=[25,25,25,10,10,6,21,21,21];ok=True
  for i,k in enumerate(fixed):
   c=collections.Counter(p[i][:k]);rem=[]
   if max(c.values(),default=0)>16:ok=False;break
   for a in range(3):rem += [a]*(16-c[a])
   r.shuffle(rem);p[i][k:]=rem
  if ok and tree(p,48):return p,attempt
 raise RuntimeError('balance source unavailable')
def project(path):
 s=path.read_text(encoding='utf-8').lower();out=[];space=False
 for c in s:
  if c.isspace():
   if not space:out.append(2)
   space=True
  elif c.isalpha():out.append(0 if c in 'aeiouyåäö' else 1);space=False
  else:pass
 return out
BOOKS={1400:'results/near_class_replication_20261025/generated/sources/pg1400.txt',1342:'results/near_class_recovery_gate_20261025/generated/sources/pg1342.txt',11940:'results/near_class_replication_20261025/generated/sources/pg11940.txt',13691:'results/near_class_recovery_gate_20261025/generated/sources/pg13691.txt'}
def corpus(r,book,case):
 tokens=project(ROOT/BOOKS[book]); base=(case%100)*22000
 # 20 disjoint 1000-token slots per case; dev uses separate slots via different IDs.
 if base+20000>len(tokens):raise RuntimeError('corpus allocation outside book')
 offsets=[base+i*1000+r.randrange(0,900) for i in range(20)]
 p=[tokens[x:x+48] for x in offsets[:9]];hold=[tokens[x:x+64] for x in offsets[9:18]]
 block1=tokens[offsets[18]:offsets[18]+8];block2=tokens[offsets[19]:offsets[19]+8]
 opening(p,r,48)
 for i in [0,1]:p[i][32:40]=block1
 for i in [3,4,5]:p[i][32:40]=block2
 if not tree(p,48):raise RuntimeError('tree failure')
 return p,hold,{'book':book,'offsets':offsets,'blocks':[block1,block2], 'projection_tokens':len(tokens),'attempts':1}
def source(i,kind,book=None):
 r=random.Random(NS+i)
 if kind=='pilot':
  p=[[r.randrange(3) for _ in range(24)] for _ in range(9)];opening(p,r,24);hold=[[r.randrange(3) for _ in range(64)] for _ in range(9)];meta={'attempts':1}
 elif kind=='balanced':
  p,a=balanced(r);hold=[[r.randrange(3) for _ in range(64)] for _ in range(9)];meta={'attempts':a}
 else:p,hold,meta=corpus(r,book,i)
 return p,hold,meta
def null(r,c,n):
 fixed=[min(24,n-1)]*3+[9,9,5]+[20]*3;out=[];attempts=[]
 for s,k in zip(c,fixed):
  tail=s[k:];found=None
  for z in range(1,10001):
   q=tail[:];r.shuffle(q);x=s[:k]+q
   if all(x[i]!=x[i-1] for i in range(1,n)):found=x;break
  attempts.append(z)
  if found is None:return None,attempts
  out.append(found)
 return out,attempts
def plant(i,kind,book=None):
 p,held,meta=source(i,kind,book);k=key(random.Random(NS+i+100000));c=[enc(k,x) for x in p];nu,attempts=null(random.Random(NS+i+200000),c,len(p[0]));return {'id':i,'kind':kind,'key':k,'pt':p,'ct':c,'held':held,'meta':meta,'null':nu,'null_attempts':attempts}
def solve(p,c,cap):
 inp=str(len(p[0]))+'\n'+' '.join(map(str,sum(p,[])))+'\n'+' '.join(map(str,sum(c,[])))+'\n';t=time.monotonic()
 a=subprocess.run([str(G/'solver'),str(cap)],input=inp,text=True,capture_output=True,check=True).stdout.split();z={'status':a[0],'hypotheses':int(a[1]),'constraints':int(a[2]),'elapsed':time.monotonic()-t}
 if a[0]=='SAT':
  v=list(map(int,a[3:]));z['key']={'n':v[:3],'s':v[3:6],'h':v[6],'L':v[7:]}
 return z
def controls():
 rows=[];events=collections.Counter()
 for i in range(8):
  z=plant(i,'pilot');ok=True
  for p,c in zip(z['pt'],z['ct']):
   f,valid,ev=transform(z['key'],p);d,valid2,_=transform(z['key'],c,True);ok &= valid and valid2 and f==c and d==p and all(a!=b for a,b in zip(c,c[1:]))
   for e in ev:
    for x in ('tie','space','wrap','removal_changes'):events[x]+=int(e[x])
    if e['prev'] is not None:ok &= e['out']!=e['prev']
   ok &= transform(z['key'],p)[0]==f
  rows.append({'id':i,'pass':bool(ok)})
 dev=[]
 for i in range(10,14):
  p,h,m=source(i,'balanced');dev.append({'id':i,'kind':'balanced','pass':tree(p,48) and all(collections.Counter(x)=={0:16,1:16,2:16} for x in p),'attempts':m['attempts']})
 for i,book in enumerate(BOOKS,20):
  p,h,m=source(i,'corpus',book);off=m['offsets'];tok=project(ROOT/BOOKS[book]);good=tree(p,48) and p[0][32:40]==p[1][32:40]==tok[off[18]:off[18]+8] and p[3][32:40]==p[4][32:40]==p[5][32:40]==tok[off[19]:off[19]+8] and all(h[j]==tok[off[9+j]:off[9+j]+64] for j in range(9)) and all(off[j]+(64 if 9<=j<18 else 48 if j<9 else 8)<=off[j+1] for j in range(19))
  dev.append({'id':i,'kind':'corpus','book':book,'pass':good,'meta':m})
 passed=all(x['pass'] for x in rows+dev) and all(events[x]>0 for x in ('tie','space','wrap','removal_changes'))
 result={'utc':now(),'pass':passed,'supplied':rows,'events':dict(events),'source_dev':dev,'protocol_sha256':sha(R/'PROTOCOL.json'),'verifier_sha256':sha('scripts/step130_tracker_verify_20261029.py'),'driver_sha256':sha('scripts/step130_tracker_run_20261029.py'),'solver_sha256':sha('scripts/step130_tiny_tracker_solver_20261029.cpp'),'books':{str(b):sha(ROOT/p) for b,p in BOOKS.items()}}
 dump(R/('CONTROL_PASS.json' if passed else 'CONTROL_FAILURE.json'),result)
 if not passed:raise RuntimeError('prospective controls failed')
def stage(name,spec,cap):
 gate=json.loads((R/'CONTROL_PASS.json').read_text());assert gate['pass'] and gate['driver_sha256']==sha(__file__) and gate['verifier_sha256']==sha('scripts/step130_tracker_verify_20261029.py') and gate['protocol_sha256']==sha(R/'PROTOCOL.json') and gate['solver_sha256']==sha('scripts/step130_tiny_tracker_solver_20261029.cpp')
 plants=[plant(*x) for x in spec];dump(G/(name+'_answers.json'),plants); rows=[]
 for z in plants:
  t=solve(z['pt'],z['ct'],cap);u=solve(z['pt'],z['null'],cap) if z['null'] else {'status':'UNAVAILABLE'}
  rows.append({'id':z['id'],'kind':z['kind'],'book':z['meta'].get('book'),'plant':t,'null':u,'null_attempts':z['null_attempts']})
 dump(R/(name+'_SEALED.json'),rows);(R/(name+'_SEALED.sha256')).write_text(sha(R/(name+'_SEALED.json'))+'\n')
 ev=[]
 for z,w in zip(plants,rows):
  item={'id':z['id'],'kind':z['kind'],'book':z['meta'].get('book'),'null':w['null']['status']}
  if w['plant']['status']=='SAT':
   k=w['plant']['key'];item['training_replay']=all(transform(k,p)[0]==c for p,c in zip(z['pt'],z['ct']));bodies=[]
   for p,h in zip(z['pt'],z['held']):
    cipher=transform(z['key'],p+h)[0];decoded,valid,_=transform(k,cipher,True);pred=decoded[len(p):] if len(decoded)>=len(p) else [];correct=sum(a==b for a,b in zip(pred,h));bodies.append({'correct':correct,'total':64,'valid':valid,'exact':valid and pred==h})
   item['bodies']=bodies;item['correct']=sum(x['correct'] for x in bodies);item['exact']=all(x['exact'] for x in bodies)
   if k!=z['key']:
    for length in range(1,9):
     found=False
     for word in itertools.product(range(3),repeat=length):
      a=transform(k,word)[0];b=transform(z['key'],word)[0]
      if a!=b:item['ambiguity']={'word':word,'witness_cipher':a,'planted_cipher':b,'planted_key':z['key'],'witness_key':k};found=True;break
     if found:break
    if not found:item['ambiguity']='no difference found through length 8'
  ev.append(item)
 dump(R/(name+'_EVALUATION.json'),ev);return rows,ev
if __name__=='__main__':
 clock('controls_start');controls();clock('controls_complete')
 clock('pilot_start');start=time.monotonic();w,e=stage('PILOT',[(i,'pilot',None) for i in range(100,104)],60);duration=time.monotonic()-start;clock('pilot_complete')
 passed=sum(x.get('training_replay',False) for x in e)>=3 and all(x['null']=='UNSAT' for x in e)
 dump(R/'PILOT_GATE.json',{'pass':passed,'duration_seconds':duration,'forecast_main_seconds_upper':1920,'rule':'>=3/4 legal training, 4/4 null UNSAT, controls pass'})
 if passed:
  clock('main_start');spec=[(i,'balanced',None) for i in range(200,204)]+[(i,'corpus',b) for i,b in zip(range(204,208),BOOKS)];stage('MAIN',spec,120);clock('main_complete')
