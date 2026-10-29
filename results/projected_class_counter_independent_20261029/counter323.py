import os
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS'): os.environ[k]='1'
import itertools as it, random, json, time, hashlib, signal, sys, datetime, math
from pathlib import Path
from pysat.formula import IDPool
from pysat.card import CardEnc
from pysat.solvers import Cadical195
R=Path(__file__).resolve().parent; G=R/'generated'; G.mkdir(exist_ok=True)
START=1793310404 # replaced by UTC runtime timestamp below
START=datetime.datetime.fromisoformat('2026-10-29T21:46:44+00:00').timestamp()
def checkpoint(s):
 now=time.time(); row={'stage':s,'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'elapsed_s':round(now-START,3)}
 with (R/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(row)+'\n')
 if now-START>=10800:raise TimeoutError('awake deadline')
 print(row,flush=True)
def dump(p,x):p.write_text(json.dumps(x,sort_keys=True,indent=2)+'\n')
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def bank(n,a,i):
 r=[2*x for x in range(a)]; out=[]
 for c in [()] + [z for t in it.combinations(range(n),3) for z in (t,(t[0],t[2],t[1]))]:
  m=list(range(n))
  for j,x in enumerate(c):m[x]=c[(j+1)%3]
  if all((m[x]+1)%n!=r[i] for x in r):out.append(tuple(m))
 return out
def plant(n,a,seed):
 rng=random.Random(seed);deck=rng.sample(range(n),n); acts=[rng.choice(bank(n,a,i)) for i in range(a)]; pre=[i%a for i in range(8)]; shared=[rng.randrange(a) for _ in range(8)]
 words=[(pre+shared)[:k]+[rng.randrange(a) for _ in range(length-k)] for length,k in ((40,16),(48,16),(56,8))]
 return {'n':n,'a':a,'words':words}, {'deck':deck,'actions':acts}
def encode(p,k,mode,mut=None,early=False):
 n=p['n']; a=p['a']; readers=[2*i for i in range(a)]; fallback=next(x for x in range(n) if x not in readers); out=[];pos=[k['deck'].index(c) for c in range(n)]; h=[]; last=None
 for body,word in enumerate(p['words']):
  if mut!='reset':pos=[k['deck'].index(c) for c in range(n)];h=[];last=None
  row=[]
  for tick,x in enumerate(word):
   t=k['actions'][x]; inv=[t.index(i) for i in range(n)]
   if mut=='updatefirst':pos=[inv[(v-1)%n] for v in pos]
   r=readers[x if mode=='K0' else (sum(h)-x)%a]; site=fallback if last is not None and pos[last]==r and mut!='guard' else r
   c=pos.index(site);row.append(c);last=c
   if early and c!=p['cipher'][body][tick]:return None
   if mut!='updatefirst':pos=[inv[(v-1)%n] for v in pos]
   h=(h+[x])[-3:]
  out.append(row)
 return out
def sig(p,k):
 observed=sorted(set(it.chain.from_iterable(p['cipher'])));return tuple(k['deck'].index(c) for c in observed)+tuple(tuple(t) for t in k['actions'])
def valid(p,k,mode):
 n=p['n'];a=p['a']
 try:return sorted(k['deck'])==list(range(n)) and len(k['actions'])==a and all(tuple(t) in bank(n,a,i) for i,t in enumerate(k['actions'])) and encode(p,k,mode)==p['cipher']
 except (ValueError,KeyError,IndexError,TypeError):return False
class Alarm(Exception):pass
def alarm(signum,frame):raise Alarm()
signal.signal(signal.SIGALRM,alarm)
def count(p,mode,first=300,extra=30,cap=16,whole=420):
 start=time.monotonic();n=p['n'];a=p['a'];rs=[2*i for i in range(a)]; fallback=next(x for x in range(n) if x not in rs); obs=sorted(set(it.chain.from_iterable(p['cipher']))); pool=IDPool(); clauses=[]
 def v(*z):return pool.id(z)
 def one(l):clauses.extend(CardEnc.equals(l,1,vpool=pool).clauses)
 options=[bank(n,a,i) for i in range(a)]; choice=[]; mapping=[]
 for i,opts in enumerate(options):
  cs=[v('choice',i,j) for j in range(len(opts))];choice.append(cs);one(cs); mp=[[v('move',i,x,y) for y in range(n)] for x in range(n)];mapping.append(mp)
  for x in range(n):one(mp[x])
  for j,t in enumerate(opts):
   for old in range(n):clauses.append([-cs[j],mp[old][t.index((old-1)%n)]])
 initial=[[v('initial',c,x) for x in range(n)] for c in range(n)]
 for row in initial:one(row)
 for x in range(n):one([initial[c][x] for c in range(n)])
 for b,(word,ct) in enumerate(zip(p['words'],p['cipher'])):
  states={}
  for c in set(ct):
   stop=min(len(ct)-1,max(i for i,z in enumerate(ct) if z==c)+1); seq=[initial[c]]
   for tick in range(stop):
    nex=[v('loc',b,c,tick+1,x) for x in range(n)];one(nex)
    for x in range(n):
     for y in range(n):clauses.append([-seq[-1][x],-mapping[word[tick]][x][y],nex[y]])
    seq.append(nex)
   states[c]=seq
  h=[]
  for tick,(x,c) in enumerate(zip(word,ct)):
   r=rs[x if mode=='K0' else (sum(h)-x)%a];cur=states[c][tick]
   if tick==0:clauses.append([cur[r]])
   else:
    prev=states[ct[tick-1]][tick];clauses.extend([[-prev[r],cur[fallback]],[prev[r],cur[r]]])
   h=(h+[x])[-3:]
 build=time.monotonic()-start; solver=Cadical195(bootstrap_with=clauses); witnesses=[]; times=[]; status=''
 try:
  while len(witnesses)<cap:
   remaining=whole-(time.monotonic()-start)
   if remaining<=0:status='WHOLE_TIMEOUT';break
   t=time.monotonic()
   try:
    signal.setitimer(signal.ITIMER_REAL,min(remaining, first if not witnesses else extra)); sat=solver.solve();signal.setitimer(signal.ITIMER_REAL,0)
   except Alarm:
    signal.setitimer(signal.ITIMER_REAL,0);status='FIRST_TIMEOUT' if not witnesses else 'QUERY_TIMEOUT';break
   times.append(time.monotonic()-t)
   if not sat:status='EXHAUSTED';break
   model=set(x for x in solver.get_model() if x>0); positions=[next(x for x in range(n) if initial[c][x] in model) for c in range(n)]; deck=[positions.index(x) for x in range(n)]; inds=[next(j for j,z in enumerate(cs) if z in model) for cs in choice];key={'deck':deck,'actions':[options[i][j] for i,j in enumerate(inds)]};witnesses.append(key)
   solver.add_clause([-initial[c][positions[c]] for c in obs]+[-choice[i][j] for i,j in enumerate(inds)])
  if not status:status='CLASS_CAP'
 finally:solver.delete()
 return {'status':status,'lower_bound':len(witnesses),'witnesses':witnesses,'build_s':build,'query_s':times,'whole_s':time.monotonic()-start,'variables':pool.top,'clauses':len(clauses)}
def hashed_set(s):return hashlib.sha256(json.dumps(sorted(s),separators=(',',':')).encode()).hexdigest()
def final(p,mode,result):
 w=result['witnesses'];s=[sig(p,k) for k in w]
 if len(s)!=len(set(s)) or any(not valid(p,k,mode) for k in w):raise ValueError('bad or duplicate witness')
 if len(w)!=result['lower_bound']:raise ValueError('missing witness')
 if result['status'] not in ('EXHAUSTED','CLASS_CAP','FIRST_TIMEOUT','QUERY_TIMEOUT','WHOLE_TIMEOUT'):raise ValueError('status')
 return {'status':result['status'],'classes':len(w),'exact':result['status']=='EXHAUSTED','orbit':math.factorial(p['n']-len(set(it.chain.from_iterable(p['cipher'])))),'signatures_sha256':hashed_set(s),'whole_s':result['whole_s']}
def tiny():
 checkpoint('before tiny'); records=[]; patterns=[[[0]],[[0],[1]],[[0,1,0]],[[1,1,1],[1,1]]]
 for n in (4,5,6):
  opts=[bank(n,2,i) for i in range(2)]; keys=[{'deck':d,'actions':aa} for d in it.permutations(range(n)) for aa in it.product(*opts)]
  fixtures=[]
  for variant in (0,1):
   rng=random.Random(318010000+10*n+variant); k={'deck':rng.sample(range(n),n),'actions':[rng.choice(opts[i]) for i in range(2)]};words=([[0]] if variant==0 else [[0],[1]]) if n==4 else [[rng.randrange(2) for _ in range(18)],[rng.randrange(2) for _ in range(14)]];fixtures.append((k,words))
  for mode in ('K0','LF4'):
   jobs=[('fixture'+str(i),w,encode({'n':n,'a':2,'words':w},k,mode)) for i,(k,w) in enumerate(fixtures)]
   if n==4:
    for i,w in enumerate(patterns):
     b={'n':n,'a':2,'words':w}; fibers={}
     for k in keys:
      c=tuple(map(tuple,encode(b,k,mode)));fibers.setdefault(c,[]).append(k)
     for c in it.product(range(n),repeat=sum(map(len,w))):
      split=[];off=0
      for row in w:split.append(list(c[off:off+len(row)]));off+=len(row)
      jobs.append(('all'+str(i),w,split))
   for name,w,c in jobs:
    p={'n':n,'a':2,'words':w,'cipher':c}; raw=[k for k in keys if encode(p,k,mode,early=True)==c];truth={sig(p,k) for k in raw};result=count(p,mode,20,20,2001,120); got={sig(p,k) for k in result['witnesses']};assert result['status']=='EXHAUSTED' and truth==got,(n,mode,name,c,len(truth),len(got),result['status']);assert len(raw)==len(truth)*math.factorial(n-len(set(it.chain.from_iterable(c))));records.append({'n':n,'mode':mode,'name':name,'cipher':c,'raw':len(raw),'classes':len(truth),'sha256':hashed_set(truth)})
  checkpoint('tiny N'+str(n))
 dump(R/'TINY.json',records)
def runpair(n,a,seed,prefix):
 base,key=plant(n,a,seed); dump(G/(prefix+'_plant.json'),{'base':base,'key':key});rows=[]
 for mode in ('K0','LF4'):
  checkpoint('before '+prefix+' '+mode);p={**base,'cipher':encode(base,key,mode)};path=G/(prefix+'_'+mode+'_packet.json');dump(path,p);p=json.loads(path.read_text());r=count(p,mode);op=G/(prefix+'_'+mode+'_output.json');dump(op,r);rows.append({'seed':seed,'mode':mode,'packet':path.name,'output':op.name,'sha256':digest(op),'elapsed':r['whole_s']});checkpoint('after '+prefix+' '+mode)
 return rows
def audit(rows):
 out=[]
 for row in rows:
  p=json.loads((G/row['packet']).read_text());f=G/row['output'];assert digest(f)==row['sha256'];r=json.loads(f.read_text());out.append({**row,**final(p,row['mode'],r)})
 return out
def main():
 tiny(); import controls323; checkpoint('before rehearsal'); rows=[]
 for seed in (323000000,323000001):rows+=runpair(8,3,seed,'rehearsal_'+str(seed))
 dump(R/'REHEARSAL_SEAL.json',rows);aud=audit(rows);assert all(x['classes'] for x in aud);dump(R/'REHEARSAL.json',aud);import audit323; audit323.run();checkpoint('rehearsal complete')
 rows=[]
 for seed in (323010000,323010001):rows+=runpair(12,4,seed,'pilot_'+str(seed))
 dump(R/'PILOT_SEAL.json',rows);aud=audit(rows);dump(R/'PILOT.json',aud);assert all(any(x['mode']==mode and x['classes'] for x in aud) for mode in ('K0','LF4'));forecast=8*max(x['whole_s'] for x in aud)*2+900;remaining=10800-(time.time()-START);dump(R/'FORECAST.json',{'forecast_s':forecast,'remaining_s':remaining});assert forecast<remaining;checkpoint('pilot complete')
 dump(R/'MAIN_FREEZE.json',{'code_sha256':digest(Path(__file__)),'pilot_sha256':digest(R/'PILOT.json'),'control_sha256':digest(R/'CONTROLS.json'),'seeds':list(range(323100000,323100004)),'limits':[300,30,16,420]});checkpoint('main frozen');rows=[]
 for seed in range(323100000,323100004):rows+=runpair(16,5,seed,'main_'+str(seed))
 dump(R/'MAIN_SEAL.json',rows);checkpoint('main sealed');aud=audit(rows);dump(R/'MAIN.json',aud);checkpoint('main audited')
if __name__=='__main__':main()
