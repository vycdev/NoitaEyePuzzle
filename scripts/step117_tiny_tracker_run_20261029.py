import random,json,time,datetime,hashlib,subprocess,os,sys
from pathlib import Path
R=Path('results/tiny_tracker_solver_20261029'); G=R/'generated'; NS=117000000

def clock(stage):
 now=datetime.datetime.now(datetime.timezone.utc); elapsed=now.timestamp()-datetime.datetime.fromisoformat('2026-10-29T13:52:17+00:00').timestamp()
 with (R/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(dict(stage=stage,utc=now.isoformat(),charged_seconds=elapsed))+'\n')
 if elapsed>=10800:raise RuntimeError('hard cap')
 return elapsed

def key(r):return {'n':r.sample(range(7),3),'s':[r.randrange(1,7) for _ in range(3)],'h':r.randrange(7),'L':r.sample(range(7),7)}
def enc(k,seq,decode=False):
 voices=[[k['n'][i],i,1] for i in range(2)]; h=k['h']; prev=None;out=[]
 for t,a in enumerate(seq):
  energy=[sum((amp+1)*(3-min((x-p)%7,(p-x)%7)) for p,age,amp in voices) for x in range(7)]
  order=sorted(range(7),key=lambda x:(-energy[x],x)); bank=[k['L'][(x+h)%7] for x in order];bank=[x for x in bank if x!=prev]
  if decode:a=bank.index(a);out.append(a)
  else:out.append(bank[a])
  prev=bank[a]
  for v in voices:v[1]+=1
  j=max(range(2),key=lambda j:(voices[j][1],-j)) if a==2 else t%2
  voices[j]=[k['n'][a],0,0 if a==2 else 1+a];h=(h+k['s'][a])%7
 return out

def source(r,n,repeated):
 motifs=[[0,1,2],[1,0,2],[0,0,1,2],[1,1,0,2],[0,1,0,2]]
 def draw(m):
  if not repeated:return [r.randrange(3) for _ in range(m)]
  a=[]
  while len(a)<m:a.extend(r.choice(motifs))
  return a[:m]
 p=[draw(n) for _ in range(9)]
 # common trunk and exactly three forks at position 2
 for i in range(1,9):p[i][:2]=p[0][:2]
 vals=r.sample(range(3),3)
 for g,val in zip(([0,1,2],[3,4,5],[6,7,8]),vals):
  for i in g:p[i][2]=val
 def fork(group,pos):
  for i in group[1:]:p[i][:pos]=p[group[0]][:pos]
  vals=r.sample(range(3),len(group))
  for i,v in zip(group,vals):p[i][pos]=v
 fork([0,1,2],min(24,n-1));fork([3,4,5],5)
 # restore first pair shared until 9, then diverge
 p[4][:9]=p[3][:9];p[4][9]=(p[3][9]+1+r.randrange(2))%3
 fork([6,7,8],20)
 return p,[draw(64) for _ in range(9)]
def null(r,c,n):
 fixed=[min(24,n-1)]*3+[9,9,5]+[20]*3; out=[];attempts=[]
 for s,k in zip(c,fixed):
  tail=s[k:];found=None
  for z in range(1,10001):
   q=tail[:];r.shuffle(q);x=s[:k]+q
   if all(x[i]!=x[i-1] for i in range(1,n)):found=x;break
  attempts.append(z)
  if found is None:return None,attempts
  out.append(found)
 return out,attempts

def plant(i,n,rep):
 r=random.Random(NS+i);k=key(r);p,held=source(r,n,rep);c=[enc(k,x) for x in p];nu,attempts=null(r,c,n)
 return {'id':i,'key':k,'pt':p,'ct':c,'held':held,'null':nu,'null_attempts':attempts}
def solve(p,c,cap):
 text=str(len(p[0]))+'\n'+' '.join(map(str,sum(p,[])))+'\n'+' '.join(map(str,sum(c,[])))+'\n'
 t=time.monotonic();out=subprocess.run([str(G/'solver'),str(cap)],input=text,text=True,capture_output=True,check=True).stdout.split();elapsed=time.monotonic()-t
 z={'status':out[0],'hypotheses':int(out[1]),'constraints':int(out[2]),'elapsed':elapsed}
 if out[0]=='SAT':
  a=list(map(int,out[3:]));z['key']={'n':a[:3],'s':a[3:6],'h':a[6],'L':a[7:]}
 return z

def supplied():
 rows=[]
 for i in range(8):
  z=plant(i,24,False);k=z['key']; ok=True;ex=0
  for a,c in zip(z['pt'],z['ct']):
   ok &= enc(k,c,True)==a
   ex+=sum(x==y for x,y in zip(c,c[1:]))
  rows.append({'id':i,'roundtrip':bool(ok),'doubles':ex})
 return rows

def stage(name,ids,n,cap):
 plants=[plant(i,n,i>=204) for i in ids]
 # Save synthetic answer and heldout before solving, never pass these to learner.
 (G/(name+'_answers.json')).write_text(json.dumps(plants))
 rows=[]
 for z in plants:
  t=solve(z['pt'],z['ct'],cap);u=solve(z['pt'],z['null'],cap) if z['null'] else {'status':'UNAVAILABLE'}
  rows.append({'id':z['id'],'plant':t,'null':u,'null_attempts':z['null_attempts']})
 raw=json.dumps(rows,sort_keys=True,indent=2)+'\n';(R/(name+'_SEALED.json')).write_text(raw)
 (R/(name+'_SEALED.sha256')).write_text(hashlib.sha256(raw.encode()).hexdigest()+'\n')
 # Evaluation only after all results have been sealed.
 ev=[]
 for z,w in zip(plants,rows):
  a=w['plant']; item={'id':z['id'],'status':a['status'],'null':w['null']['status']}
  if a['status']=='SAT':
   k=a['key'];item['training_replay']=all(enc(k,p)==c for p,c in zip(z['pt'],z['ct']));item['true_key']=k==z['key']
   comparisons=[(enc(k,p+h)[len(p):],enc(z['key'],p+h)[len(p):]) for p,h in zip(z['pt'],z['held'])]
   item['held_correct']=sum(sum(x==y for x,y in zip(a,b)) for a,b in comparisons);item['held_total']=576;item['held_full']=item['held_correct']==576
  ev.append(item)
 (R/(name+'_EVALUATION.json')).write_text(json.dumps(ev,indent=2)+'\n')
 return rows,ev

clock('supplied_start');sup=supplied();(R/'SUPPLIED.json').write_text(json.dumps(sup,indent=2)+'\n');clock('supplied_complete')
if not all(x['roundtrip'] and x['doubles']==0 for x in sup):sys.exit('IMPLEMENTATION FAILURE')
if clock('pilot_start')>1800:sys.exit('PILOT TIME CAP')
w,e=stage('PILOT',range(100,104),24,60);clock('pilot_complete')
passed=sum(x.get('training_replay',False) for x in e)>=3 and all(x['null']=='UNSAT' for x in e)
(R/'PILOT_GATE.json').write_text(json.dumps({'pass':passed,'rule':'3/4 replays, 4/4 null UNSAT, supplied checks pass'},indent=2)+'\n')
if passed and clock('main_start')<10800:stage('MAIN',range(200,208),48,120);clock('main_complete')
